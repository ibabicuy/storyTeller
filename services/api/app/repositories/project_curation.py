from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.db.models import CuratedRecord, EvidenceLink, NarrativeRecord, Project, SourceSpan


@dataclass(slots=True)
class CuratedEvidenceItem:
    evidence_link_id: UUID
    source_span_id: UUID
    relationship_type: str
    source_document_id: UUID
    start_offset: int
    end_offset: int
    excerpt_text: str
    chapter_label: str | None
    page_number: int | None


@dataclass(slots=True)
class CuratedRecordView:
    record_id: UUID
    source_record_id: UUID
    record_type: str
    canonical_name: str
    summary: str | None
    attributes: dict[str, object]
    status: str
    is_canonical: bool
    evidence: list[CuratedEvidenceItem]


def list_curated_records(
    session: Session,
    *,
    project_id: UUID,
    record_types: Iterable[str],
) -> list[CuratedRecordView]:
    project = session.get(Project, project_id)
    if project is None or project.active_revision_id is None:
        return []

    statement = (
        select(NarrativeRecord)
        .options(
            selectinload(NarrativeRecord.evidence_links).selectinload(EvidenceLink.source_span),
            selectinload(NarrativeRecord.curated_records),
        )
        .where(NarrativeRecord.project_revision_id == project.active_revision_id)
        .where(NarrativeRecord.record_type.in_(tuple(record_types)))
        .order_by(NarrativeRecord.canonical_name.asc(), NarrativeRecord.created_at.asc())
    )
    records = list(session.scalars(statement))
    return [_build_view(record) for record in records]


def get_curated_record_detail(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    record_type: str,
) -> CuratedRecordView | None:
    project = session.get(Project, project_id)
    if project is None or project.active_revision_id is None:
        return None

    curated = session.scalar(
        select(CuratedRecord)
        .where(CuratedRecord.project_id == project_id)
        .where(CuratedRecord.id == record_id)
    )
    source_record_id = curated.source_record_id if curated is not None else record_id

    statement = (
        select(NarrativeRecord)
        .options(
            selectinload(NarrativeRecord.evidence_links).selectinload(EvidenceLink.source_span),
            selectinload(NarrativeRecord.curated_records),
        )
        .where(NarrativeRecord.project_revision_id == project.active_revision_id)
        .where(or_(NarrativeRecord.id == source_record_id, NarrativeRecord.id == record_id))
        .where(NarrativeRecord.record_type == record_type)
    )
    record = session.scalar(statement)
    if record is None:
        return None
    return _build_view(record)


def upsert_curated_record_from_source_baseline(
    session: Session,
    *,
    project_id: UUID,
    source_record_id: UUID,
) -> CuratedRecord:
    statement = (
        select(CuratedRecord)
        .where(CuratedRecord.project_id == project_id)
        .where(CuratedRecord.source_record_id == source_record_id)
        .where(CuratedRecord.status == "active")
    )
    existing = session.scalar(statement)
    if existing is not None:
        return existing

    source_record = session.get(NarrativeRecord, source_record_id)
    if source_record is None or source_record.project_id != project_id:
        raise ValueError("Source record not found for project.")

    curated = CuratedRecord(
        project_id=project_id,
        source_record_id=source_record.id,
        record_type=source_record.record_type,
        canonical_name=source_record.canonical_name,
        summary=source_record.summary,
        attributes_json=dict(source_record.attributes_json),
        status="active",
    )
    session.add(curated)
    session.commit()
    session.refresh(curated)
    return curated


def update_curated_record(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    record_type: str,
    canonical_name: str | None,
    summary: str | None,
    attributes: dict[str, object] | None,
) -> CuratedRecord:
    active_project = session.get(Project, project_id)
    if active_project is None or active_project.active_revision_id is None:
        raise ValueError("Project not found.")

    source_statement = (
        select(NarrativeRecord)
        .where(NarrativeRecord.project_id == project_id)
        .where(NarrativeRecord.project_revision_id == active_project.active_revision_id)
        .where(NarrativeRecord.record_type == record_type)
        .where(NarrativeRecord.id == record_id)
    )
    source_record = session.scalar(source_statement)
    curated_statement = (
        select(CuratedRecord)
        .where(CuratedRecord.project_id == project_id)
        .where(CuratedRecord.record_type == record_type)
        .where(CuratedRecord.status == "active")
        .where(CuratedRecord.id == record_id)
    )
    curated = session.scalar(curated_statement)

    if curated is not None:
        source_record = session.get(NarrativeRecord, curated.source_record_id)
    elif source_record is not None:
        curated = upsert_curated_record_from_source_baseline(
            session,
            project_id=project_id,
            source_record_id=source_record.id,
        )

    if curated is None or source_record is None:
        raise ValueError("Record not found for project.")

    if canonical_name is not None:
        curated.canonical_name = canonical_name
    if summary is not None:
        curated.summary = summary
    if attributes is not None:
        curated.attributes_json = attributes

    session.add(curated)
    session.commit()
    session.refresh(curated)
    return curated


def _build_view(record: NarrativeRecord) -> CuratedRecordView:
    curated = next(
        (item for item in record.curated_records if item.status == "active"),
        None,
    )
    evidence: list[CuratedEvidenceItem] = []
    for link in record.evidence_links:
        span: SourceSpan | None = link.source_span
        if span is None:
            continue
        evidence.append(
            CuratedEvidenceItem(
                evidence_link_id=link.id,
                source_span_id=span.id,
                relationship_type=link.relationship_type,
                source_document_id=span.source_document_id,
                start_offset=span.start_offset,
                end_offset=span.end_offset,
                excerpt_text=span.excerpt_text,
                chapter_label=span.chapter_label,
                page_number=span.page_number,
            )
        )

    return CuratedRecordView(
        record_id=curated.id if curated is not None else record.id,
        source_record_id=record.id,
        record_type=record.record_type,
        canonical_name=curated.canonical_name if curated is not None else record.canonical_name,
        summary=curated.summary if curated is not None else record.summary,
        attributes=dict(curated.attributes_json if curated is not None else record.attributes_json),
        status=curated.status if curated is not None else "active",
        is_canonical=curated is not None,
        evidence=evidence,
    )
