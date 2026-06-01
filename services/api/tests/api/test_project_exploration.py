from __future__ import annotations

from uuid import UUID

from app.db.models import CuratedRecord, EvidenceLink, NarrativeRecord, Project, ProjectRevision, SourceSpan
from app.db.session import get_db_session
from app.schemas.projects import ExplorationCharacterListResponse, ExplorationTimelineItemResponse


def test_exploration_character_list_response_uses_camel_case_contract() -> None:
    payload = ExplorationCharacterListResponse(
        items=[
            {
                "recordId": "character-1",
                "sourceRecordId": "source-1",
                "canonicalName": "Ged",
                "summary": "A mage.",
                "aliases": ["Sparrowhawk"],
                "relatedEntities": ["Vetch"],
                "evidenceCount": 1,
                "sectionLabels": ["Chapter 2"],
                "isCanonical": True,
            }
        ],
        filters={"characters": [], "locations": [], "sections": []},
    ).model_dump(by_alias=True)

    assert payload["items"][0]["recordId"] == "character-1"
    assert payload["items"][0]["relatedEntities"] == ["Vetch"]


def _create_project(api_client) -> dict[str, str]:
    response = api_client.post(
        "/api/projects",
        json={
            "title": "A Wizard of Earthsea",
            "description": "A wizard, an island, and a shadow.",
            "sourceKind": "pasted_text",
            "storyText": "Ged sailed to Roke and faced the shadow.",
        },
    )
    assert response.status_code == 202
    return response.json()


def _seed_record(
    *,
    session,
    project: Project,
    revision: ProjectRevision,
    record_type: str,
    canonical_name: str,
    summary: str,
    attributes: dict[str, object],
    evidence_count: int,
    chapter_label: str | None = None,
) -> NarrativeRecord:
    record = NarrativeRecord(
        project_id=project.id,
        project_revision_id=revision.id,
        record_type=record_type,
        canonical_name=canonical_name,
        summary=summary,
        attributes_json=attributes,
    )
    session.add(record)
    session.flush()

    source_document = project.source_documents[0]
    for index in range(evidence_count):
        span = SourceSpan(
            source_document_id=source_document.id,
            start_offset=index,
            end_offset=index + 1,
            excerpt_text=f"{canonical_name}-{index}",
            chapter_label=chapter_label,
        )
        session.add(span)
        session.flush()
        session.add(
            EvidenceLink(
                narrative_record_id=record.id,
                source_span_id=span.id,
                relationship_type="supports",
            )
        )
    session.flush()
    return record


def test_exploration_character_endpoint_returns_character_cards_and_filters(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        record = _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="character",
            canonical_name="Ged",
            summary="A mage from Gont.",
            attributes={"aliases": ["Sparrowhawk"], "relationships": [{"targetName": "Vetch"}]},
            evidence_count=1,
            chapter_label="Chapter 2",
        )
        session.add(
            CuratedRecord(
                project_id=project.id,
                source_record_id=record.id,
                record_type="character",
                canonical_name="Ged Sparrowhawk",
                summary="Archmage of Earthsea.",
                attributes_json={"aliases": ["Ged", "Sparrowhawk"], "relationships": [{"targetName": "Vetch"}]},
                status="active",
            )
        )
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/exploration/characters")
    assert response.status_code == 200
    payload = response.json()
    assert payload["items"][0]["canonicalName"] == "Ged Sparrowhawk"
    assert payload["items"][0]["aliases"] == ["Ged", "Sparrowhawk"]
    assert payload["items"][0]["relatedEntities"] == ["Vetch"]
    assert payload["filters"]["sections"] == [{"value": "Chapter 2", "label": "Chapter 2"}]


def test_exploration_character_detail_endpoint_returns_evidence_backed_detail(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        record = _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="character",
            canonical_name="Tenar",
            summary="Priestess of the Tombs.",
            attributes={"aliases": ["Arha"]},
            evidence_count=1,
            chapter_label="Chapter 4",
        )
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/exploration/characters/{record.id}")
    assert response.status_code == 200
    assert response.json()["evidence"][0]["chapterLabel"] == "Chapter 4"
    assert response.json()["aliases"] == ["Arha"]


def test_exploration_timeline_endpoint_filters_by_spoiler_boundary(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="event",
            canonical_name="Roke Arrival",
            summary="Ged arrives.",
            attributes={"participants": ["Ged"], "narrativeOrder": 1, "locationName": "Roke"},
            evidence_count=1,
            chapter_label="Chapter 2",
        )
        _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="event",
            canonical_name="Dragon Parley",
            summary="Ged meets Yevaud.",
            attributes={"participants": ["Ged"], "narrativeOrder": 7, "locationName": "Pendor"},
            evidence_count=1,
            chapter_label="Chapter 7",
        )
        session.commit()
    finally:
        session.close()

    response = api_client.get(
        f"/api/projects/{created['projectId']}/exploration/timeline",
        params={"spoilerBoundary": "Chapter 3"},
    )
    assert response.status_code == 200
    assert [item["canonicalName"] for item in response.json()["items"]] == ["Roke Arrival"]


def test_exploration_search_endpoint_matches_aliases_and_locations(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="character",
            canonical_name="Ged",
            summary="A mage from Gont.",
            attributes={"aliases": ["Sparrowhawk"]},
            evidence_count=1,
            chapter_label="Chapter 1",
        )
        _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="event",
            canonical_name="Roke Lesson",
            summary="Ged studies wizardry.",
            attributes={"participants": ["Ged"], "locationName": "Roke"},
            evidence_count=1,
            chapter_label="Chapter 2",
        )
        session.commit()
    finally:
        session.close()

    alias_response = api_client.get(
        f"/api/projects/{created['projectId']}/exploration/search",
        params={"q": "sparrowhawk"},
    )
    location_response = api_client.get(
        f"/api/projects/{created['projectId']}/exploration/search",
        params={"q": "roke"},
    )

    assert alias_response.status_code == 200
    assert alias_response.json()["results"][0]["matchedOn"] == ["aliases"]
    assert location_response.status_code == 200
    assert "location" in location_response.json()["results"][0]["matchedOn"]


def test_timeline_item_response_schema_includes_chronological_order() -> None:
    """ExplorationTimelineItemResponse must serialize chronologicalOrder."""
    payload = ExplorationTimelineItemResponse(
        recordId="evt-1",
        sourceRecordId="src-1",
        canonicalName="The Battle",
        summary=None,
        participants=[],
        locationName=None,
        sectionLabels=[],
        evidenceCount=0,
        narrativeOrder=1,
        orderLabel=None,
        isOrderApproximate=False,
        chronologicalOrder=5,
        evidence=[],
    ).model_dump(by_alias=True)
    assert payload["chronologicalOrder"] == 5


def test_timeline_api_returns_chronological_order_field(api_client) -> None:
    """Timeline API response items must include chronologicalOrder from the DB."""
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        record = _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="event",
            canonical_name="The Coronation",
            summary="A new ruler is crowned.",
            attributes={"participants": ["Ged"], "narrativeOrder": 1, "locationName": "Havnor"},
            evidence_count=1,
            chapter_label="Chapter 5",
        )
        record.chronological_order = 3
        session.commit()
    finally:
        session.close()

    response = api_client.get(
        f"/api/projects/{created['projectId']}/exploration/timeline",
    )
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) >= 1
    assert items[0]["chronologicalOrder"] == 3
