"""Integration probe for RETR-02 / SC #2 — boundary canary exclusion against live Postgres.

This test closes the behavioural coverage gap identified by Phase 13 verification:
the MagicMock-based unit test in test_conversation_retrieval.py exercises the
post-filter trivially (allowed_sections is empty so filter returns []).

This integration test:
1. Connects to a real Postgres database (default: docker-compose storyteller-postgres on :5433)
2. Seeds narrative_record with two events — in-bounds (chronological_order=3) and canary (chronological_order=10)
3. Calls _get_allowed_sections() directly to verify the pre-retrieval SQL belt
4. Calls retrieve_bounded_context() end-to-end (with vector retrieval mocked to surface the canary chunk)
   to verify the post-retrieval Python suspenders drop the canary

Skip cleanly when no Postgres is reachable so the suite remains green on dev laptops without Docker.
"""
from __future__ import annotations

import os
from unittest.mock import patch
from uuid import uuid4

import pytest

PG_URL = os.environ.get(
    "STORYTELLER_TEST_POSTGRES_URL",
    "postgresql+psycopg://storyteller:storyteller@localhost:5433/storyteller",
)


def _postgres_reachable(url: str) -> bool:
    """Return True iff we can open a connection to the given Postgres URL."""
    try:
        from sqlalchemy import create_engine, text

        engine = create_engine(url, pool_pre_ping=True)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _postgres_reachable(PG_URL),
    reason="Integration probe — no live Postgres at STORYTELLER_TEST_POSTGRES_URL",
)


@pytest.fixture()
def pg_session():
    """Yield a SQLAlchemy session bound to the test Postgres, with a fresh schema."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app.db.models import Base

    engine = create_engine(PG_URL, pool_pre_ping=True, future=True)
    # Drop + recreate public schema for hermetic test
    from sqlalchemy import text as sa_text

    with engine.begin() as conn:
        conn.execute(sa_text("DROP SCHEMA IF EXISTS public CASCADE"))
        conn.execute(sa_text("CREATE SCHEMA public"))
    Base.metadata.create_all(bind=engine)

    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _seed_project_revision_with_events(session, canary_name: str = "canary_event_10"):
    """Seed a project + revision + two narrative events. Return (project_id, revision_id)."""
    from app.db.models import NarrativeRecord, Project, ProjectRevision

    project = Project(
        id=uuid4(),
        title="Probe Project",
        description="integration test",
        overview_route="probe",
    )
    session.add(project)
    session.flush()

    revision = ProjectRevision(
        id=uuid4(),
        project_id=project.id,
        revision_number=1,
    )
    session.add(revision)
    session.flush()

    # In-bounds event (chronological_order=3, within boundary=5)
    in_bounds = NarrativeRecord(
        id=uuid4(),
        project_id=project.id,
        project_revision_id=revision.id,
        record_type="event",
        canonical_name="in_bounds_event_3",
        chronological_order=3,
    )
    # Canary event (chronological_order=10, past boundary=5)
    canary = NarrativeRecord(
        id=uuid4(),
        project_id=project.id,
        project_revision_id=revision.id,
        record_type="event",
        canonical_name=canary_name,
        chronological_order=10,
    )
    session.add_all([in_bounds, canary])
    session.commit()

    return project.id, revision.id


# ---------------------------------------------------------------------------
# Test 1 — SQL belt: pre-retrieval _get_allowed_sections
# ---------------------------------------------------------------------------

def test_get_allowed_sections_excludes_canary_event(pg_session) -> None:
    """_get_allowed_sections SQL WHERE chronological_order <= boundary excludes canary against real Postgres."""
    from app.services.conversation.retrieval import _get_allowed_sections

    _, revision_id = _seed_project_revision_with_events(pg_session, canary_name="canary_event_10")

    allowed = _get_allowed_sections(pg_session, str(revision_id), boundary=5)

    assert "in_bounds_event_3" in allowed, "in-bounds event must be in allowed_sections"
    assert "canary_event_10" not in allowed, (
        "RETR-02 violation: canary event (chronological_order=10) leaked past boundary=5"
    )


def test_get_allowed_sections_excludes_null_chronological_order(pg_session) -> None:
    """T-13-04-04: events with NULL chronological_order are excluded by the IS NOT NULL filter."""
    from app.db.models import NarrativeRecord
    from app.services.conversation.retrieval import _get_allowed_sections

    _, revision_id = _seed_project_revision_with_events(pg_session)

    # Add a third event with NULL chronological_order
    null_event = NarrativeRecord(
        id=uuid4(),
        project_id=pg_session.query(NarrativeRecord).first().project_id,
        project_revision_id=revision_id,
        record_type="event",
        canonical_name="unordered_event_null",
        chronological_order=None,
    )
    pg_session.add(null_event)
    pg_session.commit()

    allowed = _get_allowed_sections(pg_session, str(revision_id), boundary=5)

    assert "unordered_event_null" not in allowed, (
        "T-13-04-04 violation: NULL chronological_order event leaked into allowed_sections"
    )


# ---------------------------------------------------------------------------
# Test 2 — Python suspenders: post-retrieval filter against real allowed_sections
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_retrieve_bounded_context_drops_canary_chunk_end_to_end(pg_session) -> None:
    """retrieve_bounded_context drops a vector-surfaced canary chunk via the Python post-filter.

    Pre-retrieval SQL belt is exercised against real Postgres data.
    Vector retrieval is mocked to deliberately surface the canary chunk — the
    suspenders must catch it and exclude it from the returned context.
    """
    from app.services.conversation import retrieval as retrieval_mod

    _, revision_id = _seed_project_revision_with_events(pg_session, canary_name="canary_event_10")

    # Point the conversation retrieval module at the test Postgres so its
    # internal create_engine + create-via-env calls hit the same DB.
    with patch.dict(os.environ, {"STORYTELLER_DATABASE_URL": PG_URL}):
        # Mock the sync vector retrieval to return ONE in-bounds + ONE canary chunk.
        # If the post-filter works, only the in-bounds chunk survives.
        def fake_vector_retrieve(query, top_k, vector_store, embed_model):
            return [
                ("Story text inside the boundary.", "in_bounds_event_3"),
                ("CANARY SPOILER from past the boundary.", "canary_event_10"),
            ]

        with (
            patch.object(retrieval_mod, "_vector_retrieve_sync", side_effect=fake_vector_retrieve),
            # Bypass FTS — it would try to query a non-existent table and gracefully
            # return [] anyway. Mock to keep the assertion focused on the boundary filter.
            patch.object(retrieval_mod, "_fts_retrieve_raw", return_value=[]),
            # Stub the PGVectorStore + embed model construction so we don't need Ollama up.
            patch("llama_index.vector_stores.postgres.PGVectorStore.from_params", return_value=object()),
            patch("app.services.indexing.config.load_embedding_config") as mock_cfg,
            patch("app.services.indexing.base.get_embedding_provider") as mock_provider,
        ):
            mock_cfg.return_value.dimensions = 768
            mock_provider.return_value.get_llama_embed_model.return_value = object()

            result = await retrieval_mod.retrieve_bounded_context(
                pg_session,
                query="What happens at the climax?",
                character_record_id=str(uuid4()),
                project_revision_id=str(revision_id),
                boundary=5,
                use_hybrid=True,
                top_k=5,
            )

    # Both the in-bounds text MAY appear; the canary text MUST NOT.
    canary_leaked = any("CANARY SPOILER" in chunk for chunk in result)
    assert not canary_leaked, (
        f"RETR-02 / SC #2 violation: canary chunk leaked past boundary=5. "
        f"Returned chunks: {result}"
    )
    # Sanity: in-bounds chunk made it through (proves filter is not over-eager)
    in_bounds_present = any("inside the boundary" in chunk for chunk in result)
    assert in_bounds_present, (
        "Post-filter incorrectly dropped the in-bounds chunk — over-eager filtering. "
        f"Returned: {result}"
    )
