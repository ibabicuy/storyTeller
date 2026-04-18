from __future__ import annotations

import re
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.project_curation import CuratedEvidenceItem, CuratedRecordView
from app.repositories.project_exploration import get_project_exploration_view_detail, list_project_exploration_views
from app.schemas.projects import (
    CuratedEvidenceItemResponse,
    ExplorationCharacterCardResponse,
    ExplorationCharacterDetailResponse,
    ExplorationFilterMetadataResponse,
    ExplorationFilterOptionResponse,
    ExplorationKnowledgeFact,
    ExplorationQueryParams,
    ExplorationRelationshipItem,
    ExplorationRelationshipListResponse,
    ExplorationSearchResponse,
    ExplorationSearchResultResponse,
    ExplorationTimelineItemResponse,
    ExplorationTimelineResponse,
)


@dataclass(slots=True)
class _ExplorationFilters:
    q: str | None
    character: str | None
    location: str | None
    section: str | None
    spoiler_boundary: str | None


def build_exploration_evidence_item(item: CuratedEvidenceItem) -> CuratedEvidenceItemResponse:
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


def list_project_exploration_characters(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> tuple[list[ExplorationCharacterCardResponse], ExplorationFilterMetadataResponse]:
    views = list_project_exploration_views(
        session,
        project_id=project_id,
        record_types=("character", "event", "location", "organization"),
    )
    filters = _build_filter_metadata(views)
    filtered = _apply_shared_filters(views, params)
    items = [
        ExplorationCharacterCardResponse(
            recordId=str(view.record_id),
            sourceRecordId=str(view.source_record_id),
            canonicalName=view.canonical_name,
            summary=view.summary,
            aliases=_string_list(view.attributes.get("aliases")),
            relatedEntities=_related_entities(view),
            evidenceCount=len(view.evidence),
            sectionLabels=_section_labels(view),
            isCanonical=view.is_canonical,
        )
        for view in filtered
        if view.record_type == "character"
    ]
    return items, filters


def get_project_exploration_character_detail(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
) -> ExplorationCharacterDetailResponse | None:
    detail = get_project_exploration_view_detail(
        session,
        project_id=project_id,
        record_id=record_id,
        record_type="character",
    )
    if detail is None:
        return None

    all_views = list_project_exploration_views(
        session,
        project_id=project_id,
        record_types=("character", "event", "location", "organization"),
    )

    return ExplorationCharacterDetailResponse(
        recordId=str(detail.record_id),
        sourceRecordId=str(detail.source_record_id),
        recordType=detail.record_type,
        canonicalName=detail.canonical_name,
        summary=detail.summary,
        aliases=_string_list(detail.attributes.get("aliases")),
        relatedEntities=_related_entities(detail),
        attributes=detail.attributes,
        evidenceCount=len(detail.evidence),
        sectionLabels=_section_labels(detail),
        isCanonical=detail.is_canonical,
        evidence=[build_exploration_evidence_item(item) for item in detail.evidence],
        relationships=_build_relationship_items(detail, all_views),
        knowledgeFacts=_build_knowledge_facts(detail),
    )


def list_project_exploration_timeline(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> tuple[list[ExplorationTimelineItemResponse], ExplorationFilterMetadataResponse]:
    views = list_project_exploration_views(
        session,
        project_id=project_id,
        record_types=("character", "event", "location", "organization"),
    )
    filters = _build_filter_metadata(views)
    filtered = _apply_shared_filters(views, params)
    items = [
        _build_timeline_item(view)
        for view in filtered
        if view.record_type == "event"
    ]
    items.sort(
        key=lambda item: (
            item.narrative_order is None,
            item.narrative_order if item.narrative_order is not None else 0,
            item.canonical_name.lower(),
        )
    )
    return items, filters


def search_project_exploration(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> tuple[list[ExplorationSearchResultResponse], ExplorationFilterMetadataResponse]:
    views = list_project_exploration_views(
        session,
        project_id=project_id,
        record_types=("character", "event", "location", "organization"),
    )
    filters = _build_filter_metadata(views)
    filtered = _apply_shared_filters(views, params)

    results: list[ExplorationSearchResultResponse] = []
    for view in filtered:
        matched_on = _matched_fields(view, params.q)
        if params.q and not matched_on:
            continue
        results.append(
            ExplorationSearchResultResponse(
                recordId=str(view.record_id),
                sourceRecordId=str(view.source_record_id),
                recordType=view.record_type,
                canonicalName=view.canonical_name,
                summary=view.summary,
                matchedOn=matched_on,
                sectionLabels=_section_labels(view),
            )
        )
    return results, filters


def list_project_exploration_character_response(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> dict[str, object]:
    items, filters = list_project_exploration_characters(session, project_id=project_id, params=params)
    return {"items": [item.model_dump() for item in items], "filters": filters.model_dump()}


def list_project_exploration_timeline_response(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> ExplorationTimelineResponse:
    items, filters = list_project_exploration_timeline(session, project_id=project_id, params=params)
    return ExplorationTimelineResponse(items=items, filters=filters)


def search_project_exploration_response(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> ExplorationSearchResponse:
    results, filters = search_project_exploration(session, project_id=project_id, params=params)
    return ExplorationSearchResponse(results=results, filters=filters)


def list_project_exploration_relationships(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> tuple[list[ExplorationRelationshipItem], ExplorationFilterMetadataResponse]:
    all_views = list_project_exploration_views(
        session,
        project_id=project_id,
        record_types=("character", "event", "location", "organization"),
    )
    filters = _build_filter_metadata(all_views)
    filtered = _apply_shared_filters(all_views, params)

    items: list[ExplorationRelationshipItem] = []
    for view in filtered:
        if view.record_type == "character":
            items.extend(_build_relationship_items(view, all_views))
    return _deduplicate_relationships(items), filters


def list_project_exploration_relationships_response(
    session: Session,
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
) -> ExplorationRelationshipListResponse:
    items, filters = list_project_exploration_relationships(
        session, project_id=project_id, params=params,
    )
    return ExplorationRelationshipListResponse(items=items, filters=filters)


def _build_timeline_item(view: CuratedRecordView) -> ExplorationTimelineItemResponse:
    participants = _string_list(view.attributes.get("participants"))
    location_name = _optional_string(
        view.attributes.get("locationName")
        or view.attributes.get("location")
    )
    narrative_order = _parse_narrative_order(view.attributes)
    order_label = _optional_string(
        view.attributes.get("timeMarker")
        or view.attributes.get("narrativeOrderLabel")
        or view.attributes.get("orderLabel")
    )
    return ExplorationTimelineItemResponse(
        recordId=str(view.record_id),
        sourceRecordId=str(view.source_record_id),
        canonicalName=view.canonical_name,
        summary=view.summary,
        participants=participants,
        locationName=location_name,
        sectionLabels=_section_labels(view),
        evidenceCount=len(view.evidence),
        narrativeOrder=narrative_order,
        orderLabel=order_label,
        isOrderApproximate=narrative_order is None,
        evidence=[build_exploration_evidence_item(item) for item in view.evidence],
    )


def _build_filter_metadata(views: list[CuratedRecordView]) -> ExplorationFilterMetadataResponse:
    character_names = sorted({view.canonical_name for view in views if view.record_type == "character"})
    location_names = {
        view.canonical_name
        for view in views
        if view.record_type == "location"
    }
    for view in views:
        location_name = _optional_string(view.attributes.get("locationName") or view.attributes.get("location"))
        if location_name:
            location_names.add(location_name)
    sections = sorted({section for view in views for section in _section_labels(view)})

    return ExplorationFilterMetadataResponse(
        characters=[ExplorationFilterOptionResponse(value=name, label=name) for name in character_names],
        locations=[ExplorationFilterOptionResponse(value=name, label=name) for name in sorted(location_names)],
        sections=[ExplorationFilterOptionResponse(value=name, label=name) for name in sections],
    )


def _apply_shared_filters(
    views: list[CuratedRecordView],
    params: ExplorationQueryParams,
) -> list[CuratedRecordView]:
    filters = _ExplorationFilters(
        q=_normalize_query_value(params.q),
        character=_normalize_query_value(params.character),
        location=_normalize_query_value(params.location),
        section=_normalize_query_value(params.section),
        spoiler_boundary=_normalize_query_value(params.spoiler_boundary),
    )

    return [
        view
        for view in views
        if _matches_character(view, filters.character)
        and _matches_location(view, filters.location)
        and _matches_section(view, filters.section)
        and _within_spoiler_boundary(view, filters.spoiler_boundary)
        and _matches_query(view, filters.q)
    ]


def _matches_character(view: CuratedRecordView, character: str | None) -> bool:
    if not character:
        return True
    haystacks = [view.canonical_name, *_string_list(view.attributes.get("aliases"))]
    haystacks.extend(_string_list(view.attributes.get("participants")))
    haystacks.extend(_related_entities(view))
    return any(character in item.lower() for item in haystacks)


def _matches_location(view: CuratedRecordView, location: str | None) -> bool:
    if not location:
        return True
    location_name = _optional_string(view.attributes.get("locationName") or view.attributes.get("location"))
    if view.record_type == "location" and location in view.canonical_name.lower():
        return True
    return location_name is not None and location in location_name.lower()


def _matches_section(view: CuratedRecordView, section: str | None) -> bool:
    if not section:
        return True
    return any(section in label.lower() for label in _section_labels(view))


def _within_spoiler_boundary(view: CuratedRecordView, spoiler_boundary: str | None) -> bool:
    if not spoiler_boundary:
        return True
    boundary_index = _section_index(spoiler_boundary)
    labels = _section_labels(view)
    if not labels:
        return True
    if boundary_index is None:
        return any(label.lower() == spoiler_boundary for label in labels)
    label_indexes = [_section_index(label) for label in labels]
    return any(index is not None and index <= boundary_index for index in label_indexes)


def _matches_query(view: CuratedRecordView, query: str | None) -> bool:
    if not query:
        return True
    return bool(_matched_fields(view, query))


def _matched_fields(view: CuratedRecordView, query: str | None) -> list[str]:
    if not query:
        return []
    matched_on: list[str] = []
    if query in view.canonical_name.lower():
        matched_on.append("canonicalName")
    if any(query in alias.lower() for alias in _string_list(view.attributes.get("aliases"))):
        matched_on.append("aliases")
    if view.summary and query in view.summary.lower():
        matched_on.append("summary")
    if any(query in participant.lower() for participant in _string_list(view.attributes.get("participants"))):
        matched_on.append("participants")
    if any(query in related.lower() for related in _related_entities(view)):
        matched_on.append("relatedEntities")
    location_name = _optional_string(view.attributes.get("locationName") or view.attributes.get("location"))
    if location_name and query in location_name.lower():
        matched_on.append("location")
    if any(query in section.lower() for section in _section_labels(view)):
        matched_on.append("section")
    return matched_on


def _related_entities(view: CuratedRecordView) -> list[str]:
    relationships = view.attributes.get("relationships")
    if not isinstance(relationships, list):
        return []
    related: list[str] = []
    for item in relationships:
        if not isinstance(item, dict):
            continue
        target = _optional_string(item.get("targetName") or item.get("name"))
        if target:
            related.append(target)
    return related


def _section_labels(view: CuratedRecordView) -> list[str]:
    labels = {
        item.chapter_label
        for item in view.evidence
        if item.chapter_label
    }
    for key in ("section", "sectionLabel", "storySection", "chapterLabel"):
        value = _optional_string(view.attributes.get(key))
        if value:
            labels.add(value)
    return sorted(labels)


def _parse_narrative_order(attributes: dict[str, object]) -> int | None:
    for key in ("narrativeOrder", "narrative_order", "order"):
        value = attributes.get(key)
        if isinstance(value, int):
            return value
        if isinstance(value, str) and value.isdigit():
            return int(value)

    time_marker = _optional_string(attributes.get("timeMarker"))
    if time_marker is None:
        return None
    match = re.search(r"(\d+)", time_marker)
    return int(match.group(1)) if match else None


def _section_index(value: str) -> int | None:
    match = re.search(r"(\d+)", value)
    return int(match.group(1)) if match else None


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item) for item in value if str(item).strip()]


def _optional_string(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _normalize_query_value(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    return normalized or None


def _resolve_target_record_id(
    views: list[CuratedRecordView],
    target_name: str,
) -> tuple[str, str, str] | None:
    """Return (record_id, record_type, canonical_name) for the matching view, or None.

    Matches by canonical name first, then by aliases. When a match is found via
    an alias (e.g. "Archivist Mirelle" is now an alias of "Mirelle Vale" after
    merging), the winner's canonical name is returned so relationship displays
    automatically update to the current canonical form.
    """
    target_lower = target_name.lower()
    for view in views:
        if view.canonical_name.lower() == target_lower:
            return str(view.record_id), view.record_type, view.canonical_name
        aliases = _string_list(view.attributes.get("aliases"))
        if any(alias.lower() == target_lower for alias in aliases):
            return str(view.record_id), view.record_type, view.canonical_name
    return None


def _build_relationship_items(
    view: CuratedRecordView,
    all_views: list[CuratedRecordView],
) -> list[ExplorationRelationshipItem]:
    relationships = view.attributes.get("relationships")
    if not isinstance(relationships, list):
        return []

    items: list[ExplorationRelationshipItem] = []
    for index, rel in enumerate(relationships):
        if not isinstance(rel, dict):
            continue
        target_name = _optional_string(rel.get("targetName") or rel.get("name")) or ""
        relationship_type = _optional_string(rel.get("relationshipType")) or "related"
        summary = _optional_string(rel.get("summary"))
        rel_id = str(rel.get("id") or f"{view.record_id}-{index}")

        resolved = _resolve_target_record_id(all_views, target_name) if target_name else None
        target_record_id = resolved[0] if resolved else ""
        target_record_type = resolved[1] if resolved else "character"
        # Use the resolved canonical name so merged aliases display as the winner's name
        target_canonical_name = resolved[2] if resolved else target_name

        items.append(
            ExplorationRelationshipItem(
                relationshipId=rel_id,
                sourceRecordId=str(view.record_id),
                sourceCanonicalName=view.canonical_name,
                sourceRecordType=view.record_type,
                targetRecordId=target_record_id,
                targetCanonicalName=target_canonical_name,
                targetRecordType=target_record_type,
                relationshipType=relationship_type,
                summary=summary,
                evidenceCount=len(_relationship_evidence(view, rel)),
                evidence=[build_exploration_evidence_item(item) for item in _relationship_evidence(view, rel)],
            )
        )
    return items


def _relationship_evidence(
    view: CuratedRecordView,
    relationship: dict[str, object],
) -> list[CuratedEvidenceItem]:
    raw_excerpts = relationship.get("evidenceExcerpts") or relationship.get("evidence")
    if not isinstance(raw_excerpts, list):
        return []

    excerpts = {
        str(item).strip()
        for item in raw_excerpts
        if str(item).strip()
    }
    if not excerpts:
        return []

    return [item for item in view.evidence if item.excerpt_text in excerpts]


def _share_name_token(name_a: str, name_b: str, min_token_len: int = 3) -> bool:
    """Return True if name_a and name_b share at least one significant word token."""
    tokens_a = {t.lower() for t in name_a.split() if len(t) >= min_token_len}
    tokens_b = {t.lower() for t in name_b.split() if len(t) >= min_token_len}
    return bool(tokens_a & tokens_b)


def _deduplicate_relationships(
    items: list[ExplorationRelationshipItem],
) -> list[ExplorationRelationshipItem]:
    """Remove duplicate relationship items that arise from duplicate-extraction records.

    Two items are considered duplicates when they:
    1. Resolve to the same target (by record_id or canonical name) with the same type.
    2. Their source canonical names share at least one significant name token (3+ chars),
       indicating they are name-variant extractions of the same character.

    When duplicates are found, the item with the most evidence is kept.
    """
    if len(items) <= 1:
        return items

    # Group by (resolved_target_key, relationship_type)
    groups: dict[tuple[str, str], list[ExplorationRelationshipItem]] = {}
    for item in items:
        target_key = item.target_record_id or item.target_canonical_name.lower()
        group_key = (target_key, item.relationship_type.lower())
        if group_key not in groups:
            groups[group_key] = []
        groups[group_key].append(item)

    result: list[ExplorationRelationshipItem] = []
    for group in groups.values():
        if len(group) == 1:
            result.append(group[0])
            continue

        # Multiple sources → same target + type. Deduplicate name-variant sources.
        kept: list[ExplorationRelationshipItem] = []
        for item in sorted(group, key=lambda x: x.evidence_count, reverse=True):
            is_dup = any(
                _share_name_token(item.source_canonical_name, kept_item.source_canonical_name)
                for kept_item in kept
            )
            if not is_dup:
                kept.append(item)
        result.extend(kept)

    return result


def _build_knowledge_facts(
    view: CuratedRecordView,
) -> list[ExplorationKnowledgeFact]:
    facts: list[ExplorationKnowledgeFact] = []
    seen_descriptions: set[str] = set()

    evidence_items = [build_exploration_evidence_item(item) for item in view.evidence]
    first_section = None
    if view.evidence:
        for item in view.evidence:
            if item.chapter_label:
                first_section = item.chapter_label
                break

    def _add_fact(description: str, section_label: str | None = None) -> None:
        if not description or description in seen_descriptions:
            return
        seen_descriptions.add(description)
        fact_id = f"{view.record_id}-fact-{len(facts)}"
        facts.append(
            ExplorationKnowledgeFact(
                factId=fact_id,
                description=description,
                sectionLabel=section_label,
                narrativeOrder=None,
                evidence=evidence_items if description == view.summary else [],
            )
        )

    if view.summary:
        _add_fact(view.summary, first_section)

    for role in _string_list(view.attributes.get("roles", [])):
        _add_fact(f"Role: {role}")

    relationships = view.attributes.get("relationships")
    if isinstance(relationships, list):
        for rel in relationships:
            if not isinstance(rel, dict):
                continue
            target = _optional_string(rel.get("targetName") or rel.get("name")) or "unknown"
            rel_summary = _optional_string(rel.get("summary")) or rel.get("relationshipType", "related")
            _add_fact(f"Connected to {target}: {rel_summary}")

    facts.sort(
        key=lambda f: (
            f.section_label is None,
            f.section_label or "",
            f.narrative_order or 0,
        )
    )
    return facts
