from __future__ import annotations

from app.db.models import CuratedRecord, EvidenceLink, NarrativeRecord, ProjectRevision, SourceSpan
from app.db.session import get_db_session, reset_all_tables
from app.repositories.project_exploration import get_project_exploration_view_detail, list_project_exploration_views
from app.repositories.projects import CreateProjectInput, create_project


def setup_function() -> None:
    reset_all_tables()


def test_list_project_exploration_views_prefers_curated_active_revision_values() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Ged met Vetch on Roke in Chapter 2.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id

        source_record = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A mage in training.",
            attributes_json={"aliases": ["Sparrowhawk"]},
        )
        session.add(source_record)
        session.flush()
        span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=0,
            end_offset=3,
            excerpt_text="Ged",
            chapter_label="Chapter 2",
        )
        session.add(span)
        session.flush()
        session.add(
            EvidenceLink(
                narrative_record_id=source_record.id,
                source_span_id=span.id,
                relationship_type="supports",
            )
        )
        session.flush()
        curated = CuratedRecord(
            project_id=project.id,
            source_record_id=source_record.id,
            record_type="character",
            canonical_name="Ged Sparrowhawk",
            summary="Archmage of Earthsea.",
            attributes_json={"aliases": ["Ged", "Sparrowhawk"]},
            status="active",
        )
        session.add(curated)
        session.commit()

        rows = list_project_exploration_views(
            session,
            project_id=project.id,
            record_types=("character",),
        )

        assert len(rows) == 1
        assert rows[0].record_id == curated.id
        assert rows[0].canonical_name == "Ged Sparrowhawk"
        assert rows[0].evidence[0].chapter_label == "Chapter 2"
    finally:
        session.close()


def test_get_project_exploration_view_detail_resolves_source_record_lookup() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="The dragon spoke in Chapter 3.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id

        event = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="event",
            canonical_name="Dragon Parley",
            summary="Ged speaks with the dragon.",
            attributes_json={"participants": ["Ged"], "timeMarker": "Scene 3"},
        )
        session.add(event)
        session.commit()

        detail = get_project_exploration_view_detail(
            session,
            project_id=project.id,
            record_id=event.id,
            record_type="event",
        )

        assert detail is not None
        assert detail.record_id == event.id
        assert detail.source_record_id == event.id
        assert detail.attributes["participants"] == ["Ged"]
    finally:
        session.close()
