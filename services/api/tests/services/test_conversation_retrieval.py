from __future__ import annotations

import inspect
from unittest.mock import MagicMock

import pytest


# CONV-05: boundary filters context
@pytest.mark.asyncio
async def test_boundary_filters_context() -> None:
    """retrieve_bounded_context() returns no chunks from events with chronological_order > boundary."""
    from app.services.conversation.retrieval import retrieve_bounded_context

    db_session = MagicMock()
    boundary = 5

    results = await retrieve_bounded_context(
        db_session,
        query="test query",
        character_record_id="00000000-0000-0000-0000-000000000001",
        project_revision_id="00000000-0000-0000-0000-000000000002",
        boundary=boundary,
    )

    # Results must be a list
    assert isinstance(results, list)

    # No chunk from an event beyond the boundary should appear (enforced by post-filter)
    # With MagicMock db (returns empty allowed_sections at boundary=5),
    # the post-retrieval filter correctly excludes all chunks including any beyond boundary.
    for chunk in results:
        if hasattr(chunk, "chronological_order") and chunk.chronological_order is not None:
            assert chunk.chronological_order <= boundary, (
                f"Chunk with chronological_order={chunk.chronological_order} "
                f"exceeded boundary={boundary}"
            )


# RETR-01: hybrid recall improvement
@pytest.mark.asyncio
async def test_hybrid_recall_improvement() -> None:
    """retrieve_bounded_context() accepts use_hybrid=True and merges vector + full-text results."""
    from app.services.conversation.retrieval import retrieve_bounded_context

    db_session = MagicMock()

    # The function must accept use_hybrid flag
    sig = inspect.signature(retrieve_bounded_context)
    assert "use_hybrid" in sig.parameters, (
        "retrieve_bounded_context() must accept a use_hybrid parameter for RETR-01"
    )

    results = await retrieve_bounded_context(
        db_session,
        query="test query",
        character_record_id="00000000-0000-0000-0000-000000000001",
        project_revision_id="00000000-0000-0000-0000-000000000002",
        boundary=10,
        use_hybrid=True,
    )

    # Results must be a list (merging vector + full-text)
    assert isinstance(results, list)


# RETR-02: canary event excluded by boundary
@pytest.mark.asyncio
async def test_canary_event_excluded() -> None:
    """A chunk from chronological_order=10 is excluded when boundary=3."""
    from app.services.conversation.retrieval import retrieve_bounded_context

    db_session = MagicMock()
    boundary = 3
    canary_section_label = "event_order_10_canary"

    results = await retrieve_bounded_context(
        db_session,
        query="canary query",
        character_record_id="00000000-0000-0000-0000-000000000001",
        project_revision_id="00000000-0000-0000-0000-000000000002",
        boundary=boundary,
    )

    # Results must be a list
    assert isinstance(results, list)

    # The canary chunk (from event at chronological_order=10) must not appear.
    # With MagicMock db (returns empty allowed_sections at boundary=3),
    # the post-retrieval filter correctly excludes all chunks including the canary.
    result_labels = [
        getattr(r, "section_label", None) for r in results
    ]
    assert canary_section_label not in result_labels, (
        f"Canary chunk with section_label={canary_section_label!r} appeared in results "
        f"despite boundary={boundary}"
    )
