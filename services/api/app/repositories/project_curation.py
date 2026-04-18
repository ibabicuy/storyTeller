from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from uuid import NAMESPACE_URL, UUID, uuid5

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
    merged_into_id: UUID | None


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
        .where(
            ~select(CuratedRecord.id)
            .where(CuratedRecord.source_record_id == NarrativeRecord.id)
            .where(CuratedRecord.status == "merged")
            .correlate(NarrativeRecord)
            .exists()
        )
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
        attributes_json=_normalize_attributes(source_record.id, source_record.record_type, source_record.attributes_json),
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
        curated.attributes_json = _normalize_attributes(source_record.id, record_type, attributes)

    session.add(curated)
    session.commit()
    session.refresh(curated)
    return curated


def merge_curated_characters(
    session: Session,
    *,
    project_id: UUID,
    winner_record_id: UUID,
    loser_record_id: UUID,
) -> CuratedRecord:
    winner = _resolve_character_curated_record(
        session,
        project_id=project_id,
        record_id=winner_record_id,
    )
    loser = _resolve_character_curated_record(
        session,
        project_id=project_id,
        record_id=loser_record_id,
    )
    if winner is None or loser is None or winner.id == loser.id:
        raise ValueError("Merge target not found for project.")

    # Idempotency guard: if loser is already merged (e.g. from a previous
    # attempt that 500'd before the list filter was in place), skip the
    # duplicate status update and return the winner as-is.
    if loser.status == "merged":
        session.refresh(winner)
        return winner

    winner_aliases = _string_list(winner.attributes_json.get("aliases"))
    loser_aliases = _string_list(loser.attributes_json.get("aliases"))
    winner_roles = _string_list(winner.attributes_json.get("roles"))
    loser_roles = _string_list(loser.attributes_json.get("roles"))
    merged_relationships = _merge_relationship_lists(
        winner.attributes_json.get("relationships"),
        loser.attributes_json.get("relationships"),
        source_record_id=winner.source_record_id,
    )

    # Auto-alias: add the loser's canonical name (and its own aliases) to the winner
    # so future story extractions and existing relationship references resolve correctly.
    winner.attributes_json = {
        **winner.attributes_json,
        "aliases": _dedupe_strings(winner_aliases + loser_aliases + [loser.canonical_name]),
        "roles": _dedupe_strings(winner_roles + loser_roles),
        "relationships": merged_relationships,
    }
    if not winner.summary and loser.summary:
        winner.summary = loser.summary

    loser.status = "merged"
    loser.merged_into_id = winner.id
    session.add(winner)
    session.add(loser)
    session.commit()
    session.refresh(winner)
    return winner


def update_character_relationship(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
    target_name: str | None,
    relationship_type: str | None,
    summary: str | None,
) -> CuratedRecord:
    curated = _resolve_character_curated_record(
        session,
        project_id=project_id,
        record_id=record_id,
    )
    if curated is None:
        raise ValueError("Character not found for project.")

    relationships = _relationship_list(curated.attributes_json.get("relationships"), curated.source_record_id)
    match = next((item for item in relationships if item["id"] == relationship_id), None)
    if match is None:
        raise ValueError("Relationship not found.")

    if target_name is not None:
        match["targetName"] = target_name
    if relationship_type is not None:
        match["relationshipType"] = relationship_type
    if summary is not None:
        match["summary"] = summary

    curated.attributes_json = {**curated.attributes_json, "relationships": relationships}
    session.add(curated)
    session.commit()
    session.refresh(curated)
    return curated


def remove_character_relationship(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
) -> CuratedRecord:
    curated = _resolve_character_curated_record(
        session,
        project_id=project_id,
        record_id=record_id,
    )
    if curated is None:
        raise ValueError("Character not found for project.")

    relationships = _relationship_list(curated.attributes_json.get("relationships"), curated.source_record_id)
    filtered = [item for item in relationships if item["id"] != relationship_id]
    if len(filtered) == len(relationships):
        raise ValueError("Relationship not found.")

    curated.attributes_json = {**curated.attributes_json, "relationships": filtered}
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
        attributes=_normalize_attributes(
            record.id,
            record.record_type,
            curated.attributes_json if curated is not None else record.attributes_json,
        ),
        status=curated.status if curated is not None else "active",
        is_canonical=curated is not None,
        evidence=evidence,
        merged_into_id=curated.merged_into_id if curated is not None else None,
    )


def _resolve_character_curated_record(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
) -> CuratedRecord | None:
    # First: look for an active curated record by curated-record ID.
    active = session.scalar(
        select(CuratedRecord)
        .where(CuratedRecord.project_id == project_id)
        .where(CuratedRecord.status == "active")
        .where(CuratedRecord.record_type == "character")
        .where(CuratedRecord.id == record_id)
    )
    if active is not None:
        return active

    # Second: look for any existing curated record (including already-merged)
    # so callers can detect the current state without triggering a re-upsert.
    existing = session.scalar(
        select(CuratedRecord)
        .where(CuratedRecord.project_id == project_id)
        .where(CuratedRecord.record_type == "character")
        .where(CuratedRecord.id == record_id)
    )
    if existing is not None:
        return existing

    source = session.scalar(
        select(NarrativeRecord)
        .where(NarrativeRecord.project_id == project_id)
        .where(NarrativeRecord.record_type == "character")
        .where(NarrativeRecord.id == record_id)
    )
    if source is None:
        return None
    return upsert_curated_record_from_source_baseline(
        session,
        project_id=project_id,
        source_record_id=source.id,
    )


def _normalize_attributes(
    source_record_id: UUID,
    record_type: str,
    attributes: dict[str, object],
) -> dict[str, object]:
    normalized = dict(attributes)
    if record_type != "character":
        return normalized

    relationship_source = (
        normalized.get("relationships")
        or normalized.get("relationshipStubs")
        or normalized.get("relationship_stubs")
        or []
    )
    normalized["relationships"] = _relationship_list(relationship_source, source_record_id)
    normalized.pop("relationshipStubs", None)
    normalized.pop("relationship_stubs", None)
    return normalized


def _relationship_list(value: object, source_record_id: UUID) -> list[dict[str, object]]:
    if not isinstance(value, list):
        return []

    normalized: list[dict[str, object]] = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            continue
        target_name = str(
            item.get("targetName")
            or item.get("target_name")
            or item.get("name")
            or ""
        ).strip()
        relationship_type = str(
            item.get("relationshipType")
            or item.get("relationship_type")
            or "related"
        ).strip()
        summary = str(item.get("summary") or "").strip()
        evidence_excerpts = _string_list(item.get("evidenceExcerpts") or item.get("evidence"))
        identifier = str(
            item.get("id")
            or uuid5(
                NAMESPACE_URL,
                f"{source_record_id}:{index}:{target_name}:{relationship_type}:{summary}",
            )
        )
        normalized.append(
            {
                "id": identifier,
                "targetName": target_name,
                "relationshipType": relationship_type,
                "summary": summary,
                "evidenceExcerpts": evidence_excerpts,
            }
        )
    return normalized


def _merge_relationship_lists(
    winner: object,
    loser: object,
    *,
    source_record_id: UUID,
) -> list[dict[str, object]]:
    merged: list[dict[str, object]] = []
    seen: set[tuple[str, str, str]] = set()
    for item in _relationship_list(winner, source_record_id) + _relationship_list(loser, source_record_id):
        key = (item["targetName"], item["relationshipType"], item["summary"])
        if key in seen:
            continue
        seen.add(key)
        merged.append(item)
    return merged


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _dedupe_strings(values: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped: list[str] = []
    for value in values:
        key = value.casefold()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(value)
    return deduped
