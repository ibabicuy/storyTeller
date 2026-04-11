from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.narrative_records import list_active_revision_records
from app.schemas.projects import NarrativeRecordListItemResponse


def build_narrative_record_list_item(
    *,
    record_type: str,
    canonical_name: str,
    summary: str | None,
    attributes: dict[str, object],
    evidence_count: int,
) -> NarrativeRecordListItemResponse:
    return NarrativeRecordListItemResponse(
        recordType=record_type,
        canonicalName=canonical_name,
        summary=summary,
        attributes=attributes,
        evidenceCount=evidence_count,
    )


def list_project_records(
    session: Session,
    *,
    project_id: UUID,
    record_types: tuple[str, ...],
) -> list[NarrativeRecordListItemResponse]:
    rows = list_active_revision_records(
        session,
        project_id=project_id,
        record_types=record_types,
    )
    return [
        build_narrative_record_list_item(
            record_type=record.record_type,
            canonical_name=record.canonical_name,
            summary=record.summary,
            attributes=record.attributes_json,
            evidence_count=evidence_count,
        )
        for record, evidence_count in rows
    ]
