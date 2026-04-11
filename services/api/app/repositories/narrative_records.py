from __future__ import annotations

import re
from collections.abc import Iterable
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import EvidenceLink, NarrativeRecord, Project, SourceDocument, SourceSpan
from app.services.extraction.types import ExtractionEnvelope


def persist_narrative_records(
    session: Session,
    *,
    project_id: UUID,
    project_revision_id: UUID,
    source_document_id: UUID,
    extraction: ExtractionEnvelope,
) -> list[NarrativeRecord]:
    source_document = session.get(SourceDocument, source_document_id)
    story_text = source_document.story_text or ""
    persisted: list[NarrativeRecord] = []

    for extracted in extraction.records:
        record = NarrativeRecord(
            project_id=project_id,
            project_revision_id=project_revision_id,
            record_type=extracted.record_type,
            canonical_name=extracted.canonical_name,
            summary=extracted.summary,
            attributes_json=extracted.attributes,
        )
        session.add(record)
        session.flush()
        persisted.append(record)

        for evidence in extracted.evidence:
            offsets = _find_excerpt_offsets(story_text, evidence.excerpt_text)
            if offsets is None:
                continue

            span = SourceSpan(
                source_document_id=source_document_id,
                start_offset=offsets[0],
                end_offset=offsets[1],
                excerpt_text=evidence.excerpt_text,
            )
            session.add(span)
            session.flush()
            session.add(
                EvidenceLink(
                    narrative_record_id=record.id,
                    source_span_id=span.id,
                    relationship_type=evidence.relationship_type,
                )
            )

    session.commit()
    for record in persisted:
        session.refresh(record)
    return persisted


def list_active_revision_records(
    session: Session,
    *,
    project_id: UUID,
    record_types: Iterable[str],
) -> list[tuple[NarrativeRecord, int]]:
    project = session.get(Project, project_id)
    if project is None or project.active_revision_id is None:
        return []

    statement = (
        select(NarrativeRecord, func.count(EvidenceLink.id))
        .outerjoin(EvidenceLink, EvidenceLink.narrative_record_id == NarrativeRecord.id)
        .where(NarrativeRecord.project_revision_id == project.active_revision_id)
        .where(NarrativeRecord.record_type.in_(tuple(record_types)))
        .group_by(NarrativeRecord.id)
        .order_by(NarrativeRecord.canonical_name.asc(), NarrativeRecord.created_at.asc())
    )
    return list(session.execute(statement).all())


def _find_excerpt_offsets(story_text: str, excerpt: str) -> tuple[int, int] | None:
    if not story_text or not excerpt:
        return None

    exact_start = story_text.find(excerpt)
    if exact_start >= 0:
        return exact_start, exact_start + len(excerpt)

    lowered_story = story_text.lower()
    lowered_excerpt = excerpt.lower()
    lowered_start = lowered_story.find(lowered_excerpt)
    if lowered_start >= 0:
        return lowered_start, lowered_start + len(excerpt)

    normalized_story, story_map = _normalize_with_offsets(story_text)
    normalized_excerpt, _ = _normalize_with_offsets(excerpt)
    if not normalized_excerpt:
        return None

    normalized_start = normalized_story.find(normalized_excerpt)
    if normalized_start < 0:
        return None

    start_offset = story_map[normalized_start]
    end_offset = story_map[normalized_start + len(normalized_excerpt) - 1] + 1
    return start_offset, end_offset


def _normalize_with_offsets(text: str) -> tuple[str, list[int]]:
    normalized_chars: list[str] = []
    offsets: list[int] = []
    last_was_space = False

    for index, char in enumerate(text):
        if char.isspace():
            if normalized_chars and not last_was_space:
                normalized_chars.append(" ")
                offsets.append(index)
            last_was_space = True
            continue

        normalized_chars.append(char.lower())
        offsets.append(index)
        last_was_space = False

    while normalized_chars and normalized_chars[-1] == " ":
        normalized_chars.pop()
        offsets.pop()

    return "".join(normalized_chars), offsets
