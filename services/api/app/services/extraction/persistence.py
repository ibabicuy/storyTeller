from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import NarrativeRecord
from app.repositories.narrative_records import persist_narrative_records
from app.services.extraction.types import ExtractionEnvelope


def persist_extraction_result(
    session: Session,
    *,
    project_id: UUID,
    project_revision_id: UUID,
    source_document_id: UUID,
    extraction: ExtractionEnvelope,
) -> list[NarrativeRecord]:
    return persist_narrative_records(
        session,
        project_id=project_id,
        project_revision_id=project_revision_id,
        source_document_id=source_document_id,
        extraction=extraction,
    )
