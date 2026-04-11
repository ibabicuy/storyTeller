from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.project_curation import (
    CuratedEvidenceItem,
    CuratedRecordView,
    get_curated_record_detail,
    list_curated_records,
    merge_curated_characters,
    remove_character_relationship,
    update_curated_record,
    update_character_relationship,
)
from app.schemas.projects import (
    CuratedEvidenceItemResponse,
    CuratedRecordDetailResponse,
    CuratedRecordListItemResponse,
)


def build_curated_evidence_item(item: CuratedEvidenceItem) -> CuratedEvidenceItemResponse:
    return CuratedEvidenceItemResponse(
        evidenceLinkId=str(item.evidence_link_id),
        sourceSpanId=str(item.source_span_id),
        sourceDocumentId=str(item.source_document_id),
        relationshipType=item.relationship_type,
        startOffset=item.start_offset,
        endOffset=item.end_offset,
        excerptText=item.excerpt_text,
        chapterLabel=item.chapter_label,
        pageNumber=item.page_number,
    )


def build_curated_record_list_item(view: CuratedRecordView) -> CuratedRecordListItemResponse:
    return CuratedRecordListItemResponse(
        recordId=str(view.record_id),
        sourceRecordId=str(view.source_record_id),
        recordType=view.record_type,
        canonicalName=view.canonical_name,
        summary=view.summary,
        attributes=view.attributes,
        evidenceCount=len(view.evidence),
        isCanonical=view.is_canonical,
        status=view.status,
        mergedIntoId=str(view.merged_into_id) if view.merged_into_id is not None else None,
    )


def build_curated_record_detail(view: CuratedRecordView) -> CuratedRecordDetailResponse:
    return CuratedRecordDetailResponse(
        **build_curated_record_list_item(view).model_dump(),
        evidence=[build_curated_evidence_item(item) for item in view.evidence],
    )


def list_project_curation_records(
    session: Session,
    *,
    project_id: UUID,
    record_types: tuple[str, ...],
) -> list[CuratedRecordListItemResponse]:
    return [
        build_curated_record_list_item(view)
        for view in list_curated_records(session, project_id=project_id, record_types=record_types)
    ]


def get_project_curation_record_detail(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    record_type: str,
) -> CuratedRecordDetailResponse | None:
    view = get_curated_record_detail(
        session,
        project_id=project_id,
        record_id=record_id,
        record_type=record_type,
    )
    if view is None:
        return None
    return build_curated_record_detail(view)


def update_project_curation_record(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    record_type: str,
    canonical_name: str | None,
    summary: str | None,
    attributes: dict[str, object] | None,
) -> CuratedRecordDetailResponse | None:
    try:
        curated = update_curated_record(
            session,
            project_id=project_id,
            record_id=record_id,
            record_type=record_type,
            canonical_name=canonical_name,
            summary=summary,
            attributes=attributes,
        )
    except ValueError:
        return None

    detail = get_project_curation_record_detail(
        session,
        project_id=project_id,
        record_id=curated.id,
        record_type=record_type,
    )
    return detail


def merge_project_curation_characters(
    session: Session,
    *,
    project_id: UUID,
    winner_record_id: UUID,
    loser_record_id: UUID,
) -> CuratedRecordDetailResponse | None:
    try:
        winner = merge_curated_characters(
            session,
            project_id=project_id,
            winner_record_id=winner_record_id,
            loser_record_id=loser_record_id,
        )
    except ValueError:
        return None

    return get_project_curation_record_detail(
        session,
        project_id=project_id,
        record_id=winner.id,
        record_type="character",
    )


def update_project_curation_character_relationship(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
    target_name: str | None,
    relationship_type: str | None,
    summary: str | None,
) -> CuratedRecordDetailResponse | None:
    try:
        curated = update_character_relationship(
            session,
            project_id=project_id,
            record_id=record_id,
            relationship_id=relationship_id,
            target_name=target_name,
            relationship_type=relationship_type,
            summary=summary,
        )
    except ValueError:
        return None
    return get_project_curation_record_detail(
        session,
        project_id=project_id,
        record_id=curated.id,
        record_type="character",
    )


def remove_project_curation_character_relationship(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
) -> CuratedRecordDetailResponse | None:
    try:
        curated = remove_character_relationship(
            session,
            project_id=project_id,
            record_id=record_id,
            relationship_id=relationship_id,
        )
    except ValueError:
        return None
    return get_project_curation_record_detail(
        session,
        project_id=project_id,
        record_id=curated.id,
        record_type="character",
    )
