from __future__ import annotations

from uuid import UUID

from app.db.models import EvidenceLink, NarrativeRecord, Project, ProjectRevision, SourceSpan
from app.db.session import get_db_session

from app.schemas.projects import NarrativeRecordListItemResponse


def test_narrative_record_list_item_response_uses_camel_case_contract() -> None:
    payload = NarrativeRecordListItemResponse(
        recordType="character",
        canonicalName="Ged",
        summary="A mage from Gont.",
        attributes={"roles": ["wizard"]},
        evidenceCount=2,
    ).model_dump(by_alias=True)

    assert payload == {
        "recordType": "character",
        "canonicalName": "Ged",
        "summary": "A mage from Gont.",
        "attributes": {"roles": ["wizard"]},
        "evidenceCount": 2,
    }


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
) -> None:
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


def test_characters_endpoint_returns_only_active_revision_character_rows(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        active_revision = project.active_revision
        stale_revision = ProjectRevision(
            project_id=project.id,
            revision_number=2,
            change_summary="stale extraction",
        )
        session.add(stale_revision)
        session.flush()
        _seed_record(
            session=session,
            project=project,
            revision=active_revision,
            record_type="character",
            canonical_name="Ged",
            summary="A mage from Gont.",
            attributes={"roles": ["wizard"]},
            evidence_count=2,
        )
        _seed_record(
            session=session,
            project=project,
            revision=active_revision,
            record_type="event",
            canonical_name="Shadow Unleashed",
            summary="Ged released the shadow.",
            attributes={"participants": ["Ged"]},
            evidence_count=1,
        )
        _seed_record(
            session=session,
            project=project,
            revision=stale_revision,
            record_type="character",
            canonical_name="Vetch",
            summary="A friend from Roke.",
            attributes={"roles": ["friend"]},
            evidence_count=1,
        )
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/characters")
    assert response.status_code == 200
    assert response.json() == [
        {
            "recordType": "character",
            "canonicalName": "Ged",
            "summary": "A mage from Gont.",
            "attributes": {"roles": ["wizard"]},
            "evidenceCount": 2,
        }
    ]


def test_events_endpoint_preserves_event_attributes(api_client) -> None:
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
            canonical_name="Dragon Parley",
            summary="Ged speaks with Yevaud.",
            attributes={
                "participants": ["Ged", "Yevaud"],
                "locationName": "Pendor",
                "timeMarker": "late journey",
            },
            evidence_count=1,
        )
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/events")
    assert response.status_code == 200
    assert response.json() == [
        {
            "recordType": "event",
            "canonicalName": "Dragon Parley",
            "summary": "Ged speaks with Yevaud.",
            "attributes": {
                "participants": ["Ged", "Yevaud"],
                "locationName": "Pendor",
                "timeMarker": "late journey",
            },
            "evidenceCount": 1,
        }
    ]


def test_locations_endpoint_combines_locations_and_organizations(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="location",
            canonical_name="Roke",
            summary="The island school.",
            attributes={"region": "Inner Sea"},
            evidence_count=1,
        )
        _seed_record(
            session=session,
            project=project,
            revision=project.active_revision,
            record_type="organization",
            canonical_name="School of Roke",
            summary="The order of wizards.",
            attributes={"members": ["Ged", "Vetch"]},
            evidence_count=0,
        )
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/locations")
    assert response.status_code == 200
    assert response.json() == [
        {
            "recordType": "location",
            "canonicalName": "Roke",
            "summary": "The island school.",
            "attributes": {"region": "Inner Sea"},
            "evidenceCount": 1,
        },
        {
            "recordType": "organization",
            "canonicalName": "School of Roke",
            "summary": "The order of wizards.",
            "attributes": {"members": ["Ged", "Vetch"]},
            "evidenceCount": 0,
        },
    ]
