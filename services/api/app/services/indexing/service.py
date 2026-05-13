"""LlamaIndex indexing service.

index_story()                    — chunk + embed + persist to PGVectorStore per revision
                                   + update revision.embedding_provider/dimensions (D-10)
retrieve_context_for_extraction() — semantic queries per extraction record type
drop_revision_index()            — DROP old revision's embedding table (INDEX-03)

Settings.llm = None is imported from chunker (set at module load).
"""
from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING

from llama_index.core import StorageContext, VectorStoreIndex
from llama_index.vector_stores.postgres import PGVectorStore

from app.services.indexing.base import EmbeddingError, get_embedding_provider
from app.services.indexing.chunker import chunk_story_text  # also sets Settings.llm = None
from app.services.indexing.config import EmbeddingConfig

if TYPE_CHECKING:
    from app.db.models import ProjectRevision

logger = logging.getLogger(__name__)

# Per-record-type retrieval probes (D-15 + critical finding #9)
_EXTRACTION_QUERIES: dict[str, str] = {
    "character": "character names, aliases, roles, protagonists, antagonists, relationships",
    "event": "events, actions, plot points, battles, meetings, what happened, timeline",
    "location_organization": "locations, places, settings, geography, buildings, organizations, factions, groups",
}


def _revision_table_name(revision_id: str) -> str:
    """PGVectorStore table_name param (without the data_ prefix PGVectorStore adds)."""
    return f"story_chunk_{revision_id.replace('-', '_')}"


def _parse_db_url(db_url: str) -> dict:
    """Extract host/port/dbname/user/password from a SQLAlchemy-style DB URL.

    PGVectorStore.from_params(connection_string=...) fails to parse the port when
    given a postgresql+psycopg:// URL because its async engine builder mangles the
    driver prefix.  Passing individual params avoids that code path entirely.
    """
    from urllib.parse import urlparse

    # Strip SQLAlchemy driver prefix (postgresql+psycopg -> postgresql)
    url = db_url
    if "+" in url.split("://")[0]:
        scheme, rest = url.split("://", 1)
        url = f"postgresql://{rest}"

    parsed = urlparse(url)
    return {
        "host": parsed.hostname or "localhost",
        "port": parsed.port or 5432,
        "database": parsed.path.lstrip("/"),
        "user": parsed.username or "",
        "password": parsed.password or "",
    }


def _build_vector_store(
    db_url: str,
    revision_id: str,
    embed_dim: int,
) -> PGVectorStore:
    params = _parse_db_url(db_url)
    return PGVectorStore.from_params(
        host=params["host"],
        port=params["port"],
        database=params["database"],
        user=params["user"],
        password=params["password"],
        table_name=_revision_table_name(revision_id),
        embed_dim=embed_dim,
        hnsw_kwargs={
            "hnsw_m": 16,
            "hnsw_ef_construction": 64,
            "hnsw_ef_search": 40,
            "hnsw_dist_method": "vector_cosine_ops",
        },
    )


def index_story(
    *,
    story_text: str,
    revision_id: str,
    config: EmbeddingConfig,
    db_url: str,
    revision: "ProjectRevision | None" = None,
) -> VectorStoreIndex:
    """Chunk story text, embed with configured provider, persist to PGVectorStore.

    If `revision` is provided, updates revision.embedding_provider and
    revision.embedding_dimensions after successful indexing (D-10 cross-revision
    provider consistency tracking).

    Returns the VectorStoreIndex for immediate retrieval use.
    Raises EmbeddingError if the embedding provider is unreachable or misconfigured.
    """
    nodes = chunk_story_text(story_text, config.chunk_size, config.chunk_overlap)

    provider = get_embedding_provider(config)
    embed_model = provider.get_llama_embed_model(config)

    vector_store = _build_vector_store(db_url, revision_id, config.dimensions)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    index = VectorStoreIndex(
        nodes=nodes,
        storage_context=storage_context,
        embed_model=embed_model,
        show_progress=False,
    )

    # D-10: record the provider/dimensions used so future runs can detect mismatches
    if revision is not None:
        revision.embedding_provider = config.provider
        revision.embedding_dimensions = config.dimensions

    logger.info(
        "Indexed %d chunks for revision %s using provider=%s model=%s dimensions=%d",
        len(nodes),
        revision_id,
        config.provider,
        config.model,
        config.dimensions,
    )
    return index


def retrieve_context_for_extraction(
    *,
    revision_id: str,
    config: EmbeddingConfig,
    db_url: str,
    top_k: int = 10,
) -> dict[str, list[str]]:
    """Run 3 semantic queries (characters, events, locations/orgs) against the index.

    Returns a dict mapping record type to list of top-K chunk texts.
    Used in execute_processing_run() to build focused extraction context windows.
    """
    provider = get_embedding_provider(config)
    embed_model = provider.get_llama_embed_model(config)

    vector_store = _build_vector_store(db_url, revision_id, config.dimensions)
    index = VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        embed_model=embed_model,
    )
    retriever = index.as_retriever(similarity_top_k=top_k)

    result: dict[str, list[str]] = {}
    for record_type, query in _EXTRACTION_QUERIES.items():
        nodes = retriever.retrieve(query)
        result[record_type] = [ns.node.text for ns in nodes]
        logger.debug(
            "Retrieved %d chunks for record_type=%s", len(result[record_type]), record_type
        )
    return result


def drop_revision_index(*, db_url: str, revision_id: str) -> None:
    """Drop the PGVectorStore-managed table for an old revision (INDEX-03 cleanup).

    PGVectorStore creates tables named data_<table_name>. We drop that directly.
    Called from complete_run() when a new revision supersedes the old one.
    """
    import sqlalchemy as sa

    table_name = f"data_{_revision_table_name(revision_id)}"
    engine = sa.create_engine(db_url)
    with engine.connect() as conn:
        conn.execute(sa.text(f'DROP TABLE IF EXISTS "{table_name}" CASCADE'))
        conn.commit()
    logger.info("Dropped old revision index table: %s", table_name)
