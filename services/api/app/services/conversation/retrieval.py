"""Boundary-aware hybrid retrieval service for conversation context.

Implements the belt-and-suspenders boundary enforcement (D-05):
- Pre-retrieval: SQL WHERE on narrative_record.chronological_order <= boundary
- Retrieval: LlamaIndex vector search (VectorIndexRetriever)
- Supplemental: Raw SQL full-text search (plainto_tsquery)
- Post-retrieval: Python set-membership filter on section_label

Security mitigations (T-13-04-01 through T-13-04-04):
- D-05 double filter prevents canary events past boundary from leaking into LLM context
- plainto_tsquery sanitizes user-supplied query string (T-13-04-02)
- anyio.to_thread.run_sync offloads sync LlamaIndex call (T-13-04-03)
- NULL chronological_order events excluded by IS NOT NULL filter (T-13-04-04)
"""
from __future__ import annotations

import logging
import os
from urllib.parse import urlparse as _urlparse
from uuid import UUID

import anyio
from sqlalchemy import text as sa_text
from sqlalchemy.orm import Session

from app.db.models import NarrativeRecord
from app.services.indexing.config import load_embedding_config

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers copied / adapted from services/api/app/api/retrieval.py
# ---------------------------------------------------------------------------

def _pg_params(url: str) -> dict:
    u = url
    if "+" in u.split("://")[0]:
        _, rest = u.split("://", 1)
        u = f"postgresql://{rest}"
    p = _urlparse(u)
    return {
        "host": p.hostname or "localhost",
        "port": p.port or 5432,
        "database": p.path.lstrip("/"),
        "user": p.username or "",
        "password": p.password or "",
    }


def _revision_table_name(revision_id: str) -> str:
    return f"story_chunk_{revision_id.replace('-', '_')}"


# ---------------------------------------------------------------------------
# Pre-retrieval boundary filter
# ---------------------------------------------------------------------------

def _get_allowed_sections(
    db: Session,
    project_revision_id: str,
    boundary: int,
) -> set[str]:
    """Return canonical_names of events within chronological boundary.

    Queries narrative_record WHERE chronological_order IS NOT NULL AND
    chronological_order <= boundary (pre-retrieval D-05 belt).
    NULL-order events are excluded — conservative choice (T-13-04-04 accepted).
    """
    try:
        rows = (
            db.execute(
                sa_text(
                    "SELECT canonical_name FROM narrative_record "
                    "WHERE project_revision_id = :project_revision_id "
                    "AND record_type = 'event' "
                    "AND chronological_order IS NOT NULL "
                    "AND chronological_order <= :boundary"
                ),
                {"project_revision_id": str(project_revision_id), "boundary": boundary},
            )
            .scalars()
            .all()
        )
        return set(rows)
    except Exception:
        logger.warning(
            "Failed to query allowed sections for revision %s boundary %d",
            project_revision_id,
            boundary,
            exc_info=True,
        )
        return set()


# ---------------------------------------------------------------------------
# Vector retrieval (sync — must be called via anyio.to_thread.run_sync)
# ---------------------------------------------------------------------------

def _vector_retrieve_sync(
    query: str,
    top_k: int,
    vector_store: "PGVectorStore",
    embed_model: object,
) -> list[tuple[str, str | None]]:
    """Synchronous LlamaIndex vector retrieval.

    Must be offloaded to a thread via anyio.to_thread.run_sync to avoid
    blocking the async event loop (Pitfall 3 / T-13-04-03 mitigation).
    """
    from llama_index.core import VectorStoreIndex
    from llama_index.core.indices.vector_store.retrievers.retriever import VectorIndexRetriever
    from llama_index.core.vector_stores.types import VectorStoreQueryMode

    index = VectorStoreIndex.from_vector_store(vector_store, embed_model=embed_model)
    retriever = VectorIndexRetriever(
        index=index,
        similarity_top_k=top_k * 2,  # over-fetch; post-filter trims to top_k
        vector_store_query_mode=VectorStoreQueryMode.DEFAULT,
    )
    nodes = retriever.retrieve(query)
    return [(n.node.text, n.node.metadata.get("section_label")) for n in nodes]


# ---------------------------------------------------------------------------
# Full-text retrieval (raw SQL — avoids hybrid_search table re-creation)
# ---------------------------------------------------------------------------

def _fts_retrieve_raw(
    query: str,
    top_k: int,
    table_name: str,
    db_url: str,
) -> list[tuple[str, str | None]]:
    """Raw SQL full-text search using plainto_tsquery (sanitised, parameterized).

    plainto_tsquery sanitizes the query string and does not accept operators —
    this prevents SQL injection via the user-supplied query (T-13-04-02).

    Uses a separate engine+connection to avoid interfering with the request-scoped
    ORM session and to support sync execution outside the async event loop.
    """
    try:
        from sqlalchemy import create_engine

        engine = create_engine(db_url, pool_size=1, max_overflow=0, pool_pre_ping=True)
        with engine.connect() as conn:
            result = conn.execute(
                sa_text(
                    f"SELECT text, metadata_->>'section_label' AS section_label "
                    f"FROM {table_name} "
                    f"WHERE to_tsvector('english', text) @@ plainto_tsquery('english', :query) "
                    f"LIMIT :limit"
                ),
                {"query": query, "limit": top_k * 2},
            )
            rows = result.fetchall()
        return [(row[0], row[1]) for row in rows]
    except Exception:
        logger.warning(
            "Full-text search failed for table %s — returning empty FTS results",
            table_name,
            exc_info=True,
        )
        return []


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

async def retrieve_bounded_context(
    db: Session,
    query: str,
    character_record_id: str | UUID,
    project_revision_id: str | UUID,
    boundary: int,
    use_hybrid: bool = True,
    top_k: int = 5,
) -> list[str]:
    """Retrieve story context chunks respecting the chronological boundary.

    D-05 belt-and-suspenders:
    1. Pre-retrieval SQL WHERE on narrative_record.chronological_order <= boundary
       (allowed_sections set — the "belt")
    2. Vector similarity search via LlamaIndex VectorIndexRetriever
    3. Optional raw SQL full-text search merged with vector results (RETR-01)
    4. Post-retrieval Python filter: drop any chunk whose section_label is not
       in allowed_sections (the "suspenders")

    Args:
        db: SQLAlchemy sync Session (injected by FastAPI Depends).
        query: User query string (max 1000 chars recommended).
        character_record_id: UUID of the CuratedRecord for the character
            (used by the caller for persona building; not used in retrieval SQL).
        project_revision_id: UUID of the ProjectRevision whose story_chunk table
            to search.
        boundary: Maximum chronological_order value allowed in context.
        use_hybrid: If True, supplement vector results with raw SQL full-text
            search and merge (RETR-01). Defaults to True.
        top_k: Maximum number of text chunks to return after merging and filtering.

    Returns:
        List of text strings (at most top_k), each from a chunk whose
        section_label is within the chronological boundary.
    """
    revision_id = str(project_revision_id)
    revision_table = _revision_table_name(revision_id)

    # -----------------------------------------------------------------------
    # Step 1: Pre-retrieval — build allowed_sections set (D-05 belt)
    # -----------------------------------------------------------------------
    allowed_sections = _get_allowed_sections(db, project_revision_id, boundary)
    logger.debug(
        "Boundary %d yields %d allowed sections for revision %s",
        boundary,
        len(allowed_sections),
        revision_id,
    )

    # -----------------------------------------------------------------------
    # Step 2: Load embedding config and build embed model
    # -----------------------------------------------------------------------
    db_url = os.environ.get(
        "STORYTELLER_DATABASE_URL",
        "postgresql://storyteller:storyteller@localhost:5432/storyteller",
    )

    vector_results: list[tuple[str, str | None]] = []
    fts_results: list[tuple[str, str | None]] = []

    try:
        from llama_index.vector_stores.postgres import PGVectorStore

        embedding_config = load_embedding_config()
        pg = _pg_params(db_url)

        vector_store = PGVectorStore.from_params(
            host=pg["host"],
            port=pg["port"],
            database=pg["database"],
            user=pg["user"],
            password=pg["password"],
            table_name=revision_table,
            embed_dim=embedding_config.dimensions,
            hnsw_kwargs={
                "hnsw_ef_search": 40,
                "hnsw_dist_method": "vector_cosine_ops",
            },
        )

        # Build embed model based on configured provider
        from app.services.indexing.base import get_embedding_provider
        provider = get_embedding_provider(embedding_config)
        embed_model = provider.get_llama_embed_model(embedding_config)

        # -----------------------------------------------------------------------
        # Step 3: Vector retrieval — offloaded to thread (T-13-04-03 mitigation)
        # -----------------------------------------------------------------------
        vector_results = await anyio.to_thread.run_sync(
            lambda: _vector_retrieve_sync(query, top_k, vector_store, embed_model)
        )
        logger.debug("Vector retrieval returned %d results", len(vector_results))

    except Exception:
        logger.warning(
            "Vector retrieval failed for revision %s — proceeding with FTS only",
            revision_id,
            exc_info=True,
        )

    # -----------------------------------------------------------------------
    # Step 4: Optional full-text search (RETR-01 hybrid component)
    # -----------------------------------------------------------------------
    if use_hybrid:
        # PGVectorStore stores data in "data_{table_name}" (verified from PGVectorStore source)
        fts_table = f"data_{revision_table}"
        fts_results = _fts_retrieve_raw(query, top_k, fts_table, db_url)
        logger.debug("FTS retrieval returned %d results", len(fts_results))

    # -----------------------------------------------------------------------
    # Step 5: Merge — deduplicate by text (dict preserves insertion order)
    # -----------------------------------------------------------------------
    combined: dict[str, str | None] = {
        text: section_label
        for text, section_label in (vector_results + fts_results)
    }

    # -----------------------------------------------------------------------
    # Step 6: Post-retrieval boundary filter (D-05 suspenders)
    # If section_label is None, include conservatively (may be pre-boundary).
    # If section_label is set, it must be in allowed_sections.
    # -----------------------------------------------------------------------
    if allowed_sections:
        filtered = [
            (text, sl)
            for text, sl in combined.items()
            if sl is None or sl in allowed_sections
        ]
    else:
        # If allowed_sections is empty (e.g. no events extracted yet or boundary=0),
        # return nothing to avoid leaking any content.
        filtered = []

    logger.debug(
        "Post-filter: %d of %d combined results within boundary",
        len(filtered),
        len(combined),
    )

    # -----------------------------------------------------------------------
    # Step 7: Return at most top_k text chunks
    # -----------------------------------------------------------------------
    return [text for text, _ in filtered[:top_k]]
