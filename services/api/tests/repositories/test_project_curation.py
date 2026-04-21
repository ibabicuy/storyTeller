from __future__ import annotations

from app.db.models import CuratedRecord, EvidenceLink, NarrativeRecord, ProjectRevision, SourceSpan
from app.db.session import get_db_session, reset_all_tables
from app.repositories.project_curation import get_curated_record_detail, list_curated_records, upsert_curated_record_from_source_baseline
from app.repositories.projects import CreateProjectInput, create_project


def setup_function() -> None:
    reset_all_tables()


def test_upsert_curated_record_from_source_baseline_clones_source_values_once() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard school notes.",
                source_kind="pasted_text",
                story_text="Ged studies on Roke.",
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
            summary="A wizard in training.",
            attributes_json={"roles": ["wizard"]},
        )
        session.add(source_record)
        session.commit()

        curated = upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=source_record.id,
        )
        again = upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=source_record.id,
        )

        assert curated.id == again.id
        assert session.query(CuratedRecord).count() == 1
        assert curated.canonical_name == "Ged"
        assert curated.attributes_json == {"roles": ["wizard"], "relationships": []}
    finally:
        session.close()


def test_list_curated_records_prefers_active_curated_values_and_keeps_evidence() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard school notes.",
                source_kind="pasted_text",
                story_text="Ged studies on Roke.",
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
            summary="A wizard in training.",
            attributes_json={"roles": ["wizard"]},
        )
        session.add(source_record)
        session.flush()
        span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=0,
            end_offset=3,
            excerpt_text="Ged",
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
        curated = upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=source_record.id,
        )
        curated.canonical_name = "Ged Sparrowhawk"
        curated.summary = "The truest name of the mage."
        session.commit()

        rows = list_curated_records(session, project_id=project.id, record_types=("character",))

        assert len(rows) == 1
        assert rows[0].record_id == curated.id
        assert rows[0].source_record_id == source_record.id
        assert rows[0].canonical_name == "Ged Sparrowhawk"
        assert rows[0].summary == "The truest name of the mage."
        assert rows[0].is_canonical is True
        assert rows[0].evidence[0].excerpt_text == "Ged"
    finally:
        session.close()


def test_get_curated_record_detail_uses_source_record_id_lookup() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard school notes.",
                source_kind="pasted_text",
                story_text="Ged studies on Roke.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        source_record = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="event",
            canonical_name="Arrival at Roke",
            summary="Ged reaches the school.",
            attributes_json={"participants": ["Ged"]},
        )
        session.add(source_record)
        session.commit()

        detail = get_curated_record_detail(
            session,
            project_id=project.id,
            record_id=source_record.id,
            record_type="event",
        )

        assert detail is not None
        assert detail.record_id == source_record.id
        assert detail.source_record_id == source_record.id
        assert detail.is_canonical is False
        assert detail.attributes == {"participants": ["Ged"]}
    finally:
        session.close()
