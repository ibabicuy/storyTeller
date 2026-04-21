"""Retrieval endpoint: POST /api/projects/{project_id}/retrieval/search

Returns ranked story passage chunks for a semantic query against the project's
active-revision LlamaIndex embedding index.

Security:
- query max_length=1000 prevents slow embedding calls (ASVS V5)
- top_k clamped to MAX_TOP_K=50 prevents oversized result sets (DoS)
- Project existence verified; 404 returned (not 403) for non-existent project
  or missing index to avoid information disclosure
- Phase 9 is internal-first with no user auth yet; ownership enforcement deferred
  to auth phase (T-09-03-04 accepted risk)
"""
from __future__ import annotations

import logging
import os
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from collections.abc import Generator

from app.db.models import Project
from app.db.session import get_db_session
from app.services.indexing.base import EmbeddingError, get_embedding_provider
from app.services.indexing.config import load_embedding_config
from llama_index.core import VectorStoreIndex
from llama_index.vector_stores.postgres import PGVectorStore

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_TOP_K = 50


def get_session() -> Generator[Session, None, None]:
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()


class RetrievalSearchRequest(BaseModel):
    query: Annotated[str, Field(min_length=1, max_length=1000)]
    top_k: int = Field(default=5, ge=1)

    @field_validator("top_k")
    @classmethod
    def clamp_top_k(cls, v: int) -> int:
        return min(v, MAX_TOP_K)


class ChunkResult(BaseModel):
    text: str
    score: float
    chunk_index: int
    char_offset_start: int
    char_offset_end: int
    section_label: str | None


class RetrievalSearchResponse(BaseModel):
    results: list[ChunkResult]


def _revision_table_name(revision_id: str) -> str:
    return f"story_chunk_{revision_id.replace('-', '_')}"


@router.post(
    "/api/projects/{project_id}/retrieval/search",
    response_model=RetrievalSearchResponse,
    tags=["retrieval"],
)
def search_story(
    project_id: str,
    body: RetrievalSearchRequest,
    session: Session = Depends(get_session),
) -> RetrievalSearchResponse:
    project = session.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    if project.active_revision_id is None:
        raise HTTPException(
            status_code=404,
            detail="No active revision index found for this project.",
        )

    revision_id = str(project.active_revision_id)
    embedding_config = load_embedding_config()
    db_url = os.environ["STORYTELLER_DATABASE_URL"]

    try:
        provider = get_embedding_provider(embedding_config)
        embed_model = provider.get_llama_embed_model(embedding_config)

        from urllib.parse import urlparse as _urlparse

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

        pg = _pg_params(db_url)
        vector_store = PGVectorStore.from_params(
            host=pg["host"],
            port=pg["port"],
            database=pg["database"],
            user=pg["user"],
            password=pg["password"],
            table_name=_revision_table_name(revision_id),
            embed_dim=embedding_config.dimensions,
            hnsw_kwargs={
                "hnsw_ef_search": 40,
                "hnsw_dist_method": "vector_cosine_ops",
            },
        )
        index = VectorStoreIndex.from_vector_store(
            vector_store=vector_store,
            embed_model=embed_model,
        )
        retriever = index.as_retriever(similarity_top_k=body.top_k)
        node_scores = retriever.retrieve(body.query)

    except EmbeddingError as exc:
        logger.warning("Retrieval failed for project %s: %s", project_id, exc)
        raise HTTPException(
            status_code=503,
            detail=f"Embedding provider unavailable: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Retrieval error for project %s", project_id)
        raise HTTPException(
            status_code=500,
            detail="Retrieval failed due to an internal error.",
        ) from exc

    results = [
        ChunkResult(
            text=ns.node.text,
            score=float(ns.score) if ns.score is not None else 0.0,
            chunk_index=int(ns.node.metadata.get("chunk_index", 0)),
            char_offset_start=int(ns.node.metadata.get("char_offset_start", 0)),
            char_offset_end=int(ns.node.metadata.get("char_offset_end", 0)),
            section_label=ns.node.metadata.get("section_label"),
        )
        for ns in node_scores
    ]

    return RetrievalSearchResponse(results=results)
