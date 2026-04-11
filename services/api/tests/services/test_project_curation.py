from __future__ import annotations

from app.db.models import NarrativeRecord, ProjectRevision
from app.db.session import get_db_session, reset_all_tables
from app.repositories.project_curation import update_curated_record
from app.repositories.projects import CreateProjectInput, create_project


def setup_function() -> None:
    reset_all_tables()


def test_update_curated_record_keeps_source_record_unchanged() -> None:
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
        record = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A mage from Gont.",
            attributes_json={"roles": ["wizard"]},
        )
        session.add(record)
        session.commit()

        curated = update_curated_record(
            session,
            project_id=project.id,
            record_id=record.id,
            record_type="character",
            canonical_name="Ged Sparrowhawk",
            summary="Archmage of Earthsea.",
            attributes={"roles": ["archmage"]},
        )
        source = session.get(NarrativeRecord, record.id)

        assert curated.source_record_id == record.id
        assert source.canonical_name == "Ged"
        assert source.summary == "A mage from Gont."
        assert source.attributes_json == {"roles": ["wizard"]}
    finally:
        session.close()
