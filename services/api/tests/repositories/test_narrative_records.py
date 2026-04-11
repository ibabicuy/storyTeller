from __future__ import annotations

from app.db.models import EvidenceLink, NarrativeRecord, Project, ProjectRevision, SourceDocument, SourceSpan
from app.db.session import get_db_session, reset_all_tables
from app.repositories.narrative_records import persist_narrative_records
from app.repositories.projects import CreateProjectInput, create_project
from app.services.extraction.types import ExtractionEnvelope


def setup_function() -> None:
    reset_all_tables()


def test_persist_narrative_records_links_records_to_revision_and_creates_evidence() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="A Wizard of Earthsea",
                description="A boy becomes a mage.",
                source_kind="pasted_text",
                story_text="Ged met Ogion in Re Albi.",
            ),
        )
        revision = ProjectRevision(
            project_id=project.id,
            revision_number=2,
            change_summary="Extraction run",
        )
        session.add(revision)
        session.commit()
        session.refresh(revision)

        envelope = ExtractionEnvelope.model_validate(
            {
                "records": [
                    {
                        "record_type": "character",
                        "canonical_name": "Ged",
                        "summary": "Wizard of Gont.",
                        "attributes": {"roles": ["wizard"]},
                        "evidence": [{"excerpt_text": "Ged met Ogion", "relationship_type": "supports"}],
                    },
                    {
                        "record_type": "organization",
                        "canonical_name": "School of Roke",
                        "summary": "A school for wizards.",
                        "attributes": {"members": ["Ged"]},
                        "evidence": [{"excerpt_text": "Missing excerpt", "relationship_type": "mentions"}],
                    },
                ]
            }
        )

        persisted = persist_narrative_records(
            session,
            project_id=project.id,
            project_revision_id=revision.id,
            source_document_id=project.source_documents[0].id,
            extraction=envelope,
        )

        assert [record.canonical_name for record in persisted] == ["Ged", "School of Roke"]
        assert session.query(NarrativeRecord).filter_by(project_revision_id=revision.id).count() == 2
        span = session.query(SourceSpan).one()
        link = session.query(EvidenceLink).one()
        assert span.excerpt_text == "Ged met Ogion"
        assert link.relationship_type == "supports"
        assert session.query(SourceSpan).count() == 1
        assert session.query(EvidenceLink).count() == 1
    finally:
        session.close()
