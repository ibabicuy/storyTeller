from __future__ import annotations

import os
from uuid import uuid4

import pytest
from sqlalchemy import text

from app.db.models import NarrativeRecord, Project, ProjectRevision
from app.db.session import get_db_session, reset_all_tables
from app.repositories.projects import CreateProjectInput, create_project

try:
    from app.services.arc_extraction import (
        HeuristicArcGrouper,
        LLMArcGrouper,
        extract_and_persist_arcs,
        get_arc_extraction_strategy,
    )
    from app.db.models import StoryArc, StoryArcEvent

    _arc_module_available = True
except ImportError:
    _arc_module_available = False


def setup_function() -> None:
    reset_all_tables()


def _make_event(session, *, project_id, revision_id, name: str, summary: str) -> NarrativeRecord:
    """Create a NarrativeRecord row with record_type='event' and return it."""
    record = NarrativeRecord(
        id=uuid4(),
        project_id=project_id,
        project_revision_id=revision_id,
        record_type="event",
        canonical_name=name,
        summary=summary,
    )
    session.add(record)
    session.flush()
    return record


def _create_project_with_revision(session) -> tuple:
    """Create a project and a project revision; return (project_id, revision_id)."""
    project = create_project(
        session,
        CreateProjectInput(
            title="Arc Test Story",
            description="Test story for arc extraction",
            source_kind="pasted_text",
            story_text="Once upon a time.",
        ),
    )
    # Get the revision created automatically with the project
    revision = session.query(ProjectRevision).filter_by(project_id=project.id).first()
    return project.id, revision.id


@pytest.mark.skipif(not _arc_module_available, reason="arc_extraction module not yet implemented")
def test_heuristic_grouper_produces_arc_rows() -> None:
    """ARC-01: Processing produces story_arc rows with name and description."""
    session = get_db_session()
    try:
        project_id, revision_id = _create_project_with_revision(session)
        for i in range(6):
            _make_event(
                session,
                project_id=project_id,
                revision_id=revision_id,
                name=f"Event {i + 1}",
                summary=f"Summary of event {i + 1}.",
            )
        extract_and_persist_arcs(session, project_id=project_id, revision_id=revision_id)
        arc_count = session.query(StoryArc).filter_by(project_id=project_id).count()
        assert arc_count >= 1
        arcs = session.query(StoryArc).filter_by(project_id=project_id).all()
        for arc in arcs:
            assert arc.name and arc.name.strip(), "Arc must have a non-empty name"
            # description is nullable but should still be a string when set
    finally:
        session.close()


@pytest.mark.skipif(not _arc_module_available, reason="arc_extraction module not yet implemented")
def test_chronological_order_populated_for_all_events() -> None:
    """ARC-08: chronological_order is populated for all events after extraction."""
    session = get_db_session()
    try:
        project_id, revision_id = _create_project_with_revision(session)
        for i in range(4):
            _make_event(
                session,
                project_id=project_id,
                revision_id=revision_id,
                name=f"Event {i + 1}",
                summary=f"Summary of event {i + 1}.",
            )
        extract_and_persist_arcs(session, project_id=project_id, revision_id=revision_id)
        events = (
            session.query(NarrativeRecord)
            .filter_by(project_revision_id=revision_id, record_type="event")
            .all()
        )
        assert len(events) == 4
        for event in events:
            assert event.chronological_order is not None, (
                f"Event '{event.canonical_name}' has null chronological_order"
            )
    finally:
        session.close()


@pytest.mark.skipif(not _arc_module_available, reason="arc_extraction module not yet implemented")
def test_no_null_chronological_order_after_processing() -> None:
    """ARC-08: No event has NULL chronological_order after arc extraction."""
    session = get_db_session()
    try:
        project_id, revision_id = _create_project_with_revision(session)
        for i in range(4):
            _make_event(
                session,
                project_id=project_id,
                revision_id=revision_id,
                name=f"Event {i + 1}",
                summary=f"Summary of event {i + 1}.",
            )
        extract_and_persist_arcs(session, project_id=project_id, revision_id=revision_id)
        null_count = session.execute(
            text(
                "SELECT COUNT(*) FROM narrative_record "
                "WHERE record_type = 'event' "
                "AND project_revision_id = :revision_id "
                "AND chronological_order IS NULL"
            ),
            {"revision_id": str(revision_id)},
        ).scalar()
        assert null_count == 0, f"Found {null_count} events with NULL chronological_order"
    finally:
        session.close()


@pytest.mark.skipif(not _arc_module_available, reason="arc_extraction module not yet implemented")
def test_event_can_belong_to_multiple_arcs() -> None:
    """ARC-03: An event can belong to multiple arcs simultaneously via story_arc_event."""
    session = get_db_session()
    try:
        project_id, revision_id = _create_project_with_revision(session)
        event = _make_event(
            session,
            project_id=project_id,
            revision_id=revision_id,
            name="Shared Event",
            summary="This event appears in two arcs.",
        )
        arc1 = StoryArc(
            id=uuid4(),
            project_id=project_id,
            name="Arc One",
            description="First arc",
            origin="manual",
        )
        arc2 = StoryArc(
            id=uuid4(),
            project_id=project_id,
            name="Arc Two",
            description="Second arc",
            origin="manual",
        )
        session.add(arc1)
        session.add(arc2)
        session.flush()

        sae1 = StoryArcEvent(arc_id=arc1.id, event_id=event.id)
        sae2 = StoryArcEvent(arc_id=arc2.id, event_id=event.id)
        session.add(sae1)
        session.add(sae2)
        # This must not raise IntegrityError — an event can belong to multiple arcs
        session.flush()

        memberships = (
            session.query(StoryArcEvent).filter_by(event_id=event.id).count()
        )
        assert memberships == 2, "Event should belong to exactly 2 arcs"
    finally:
        session.close()


@pytest.mark.skipif(not _arc_module_available, reason="arc_extraction module not yet implemented")
def test_reprocessing_preserves_manual_arcs() -> None:
    """SC-4 / ARC-01: Re-processing replaces extracted arcs; manual arcs survive."""
    session = get_db_session()
    try:
        project_id, revision_id = _create_project_with_revision(session)
        manual_arc = StoryArc(
            id=uuid4(),
            project_id=project_id,
            name="My Manual Arc",
            description="User-created arc that must survive re-extraction",
            origin="manual",
        )
        session.add(manual_arc)
        session.flush()
        manual_arc_id = manual_arc.id

        for i in range(3):
            _make_event(
                session,
                project_id=project_id,
                revision_id=revision_id,
                name=f"Event {i + 1}",
                summary=f"Summary of event {i + 1}.",
            )

        extract_and_persist_arcs(session, project_id=project_id, revision_id=revision_id)

        surviving_arc = session.get(StoryArc, manual_arc_id)
        assert surviving_arc is not None, "Manual arc must survive re-extraction"
        assert surviving_arc.origin == "manual"
    finally:
        session.close()


@pytest.mark.skipif(not _arc_module_available, reason="arc_extraction module not yet implemented")
def test_llm_grouper_gated_by_env_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    """ARC-01: LLM grouper is selected when STORYTELLER_ARC_EXTRACTION=llm; heuristic is default."""
    monkeypatch.setenv("STORYTELLER_ARC_EXTRACTION", "llm")
    assert get_arc_extraction_strategy() == "llm"

    monkeypatch.delenv("STORYTELLER_ARC_EXTRACTION", raising=False)
    assert get_arc_extraction_strategy() == "heuristic"

    monkeypatch.setenv("STORYTELLER_ARC_EXTRACTION", "heuristic")
    assert get_arc_extraction_strategy() == "heuristic"


@pytest.mark.skipif(not _arc_module_available, reason="arc_extraction module not yet implemented")
def test_arc_extraction_failure_does_not_fail_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """ARC-01: Arc extraction failure must be non-fatal — the processing run must still complete."""
    from app.repositories.processing_runs import claim_next_queued_run, enqueue_processing_run
    from app.services.extraction.types import ExtractionEnvelope
    from app.services.ingestion_pipeline import execute_processing_run
    from app.storage.uploads import store_upload

    # Patch extract_narrative_records to return empty envelope (no events)
    monkeypatch.setattr(
        "app.services.ingestion_pipeline.extract_narrative_records",
        lambda **_: ExtractionEnvelope.model_validate({"records": []}),
    )

    # Patch extract_and_persist_arcs to raise RuntimeError
    monkeypatch.setattr(
        "app.services.ingestion_pipeline.extract_and_persist_arcs",
        lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("arc extraction failed")),
    )

    session = get_db_session()
    try:
        upload = store_upload(
            filename="story.txt",
            content_type="text/plain",
            data=b"A story about many arcs.",
        )
        project = create_project(
            session,
            CreateProjectInput(
                title="Arc Failure Test",
                description="Test non-fatal arc failure",
                source_kind="uploaded_file",
                upload=upload,
            ),
        )
        run = enqueue_processing_run(session, project=project, run_kind="initial")
    finally:
        session.close()

    session = get_db_session()
    try:
        claimed_run = claim_next_queued_run(session)
        assert claimed_run is not None
        result = execute_processing_run(session, claimed_run)
        assert result.stage == "completed", (
            f"Run must complete even when arc extraction raises; got stage={result.stage!r}"
        )
    finally:
        session.close()
