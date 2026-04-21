from __future__ import annotations

from uuid import UUID

from app.db.models import CuratedRecord, EvidenceLink, NarrativeRecord, Project, ProjectRevision, SourceSpan
from app.db.session import get_db_session

from app.schemas.projects import CuratedRecordDetailResponse


def test_curated_record_detail_response_uses_camel_case_contract() -> None:
    payload = CuratedRecordDetailResponse(
        recordId="curated-1",
        sourceRecordId="source-1",
        recordType="character",
        canonicalName="Ged",
        summary="A mage from Gont.",
        attributes={"roles": ["wizard"]},
        evidenceCount=1,
        isCanonical=True,
        status="active",
        evidence=[
            {
                "evidenceLinkId": "link-1",
                "sourceSpanId": "span-1",
                "sourceDocumentId": "doc-1",
                "relationshipType": "supports",
                "startOffset": 1,
                "endOffset": 4,
                "excerptText": "Ged",
                "chapterLabel": None,
                "pageNumber": None,
            }
        ],
    ).model_dump(by_alias=True)

    assert payload["recordId"] == "curated-1"
    assert payload["sourceRecordId"] == "source-1"
    assert payload["isCanonical"] is True
    assert payload["evidence"][0]["excerptText"] == "Ged"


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


def test_curation_character_list_falls_back_to_extracted_active_revision_record(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        active_revision = project.active_revision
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
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/curation/characters")
    assert response.status_code == 200
    assert response.json() == [
        {
            "recordId": response.json()[0]["recordId"],
            "sourceRecordId": response.json()[0]["sourceRecordId"],
            "recordType": "character",
            "canonicalName": "Ged",
            "summary": "A mage from Gont.",
            "attributes": {"roles": ["wizard"], "relationships": []},
            "evidenceCount": 2,
            "isCanonical": False,
            "status": "active",
            "mergedIntoId": None,
        }
    ]


def test_curation_character_list_prefers_curated_values_after_override(api_client) -> None:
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
            attributes={"roles": ["wizard"]},
            evidence_count=1,
        )
        curated = CuratedRecord(
            project_id=project.id,
            source_record_id=record.id,
            record_type="character",
            canonical_name="Ged Sparrowhawk",
            summary="Archmage of Earthsea.",
            attributes_json={"roles": ["archmage"]},
            status="active",
        )
        session.add(curated)
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/curation/characters")
    assert response.status_code == 200
    assert response.json() == [
        {
            "recordId": response.json()[0]["recordId"],
            "sourceRecordId": response.json()[0]["sourceRecordId"],
            "recordType": "character",
            "canonicalName": "Ged Sparrowhawk",
            "summary": "Archmage of Earthsea.",
            "attributes": {"roles": ["archmage"], "relationships": []},
            "evidenceCount": 1,
            "isCanonical": True,
            "status": "active",
            "mergedIntoId": None,
        }
    ]


def test_curation_event_detail_includes_evidence_and_extracted_fields(api_client) -> None:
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
            canonical_name="Dragon Parley",
            summary="Ged speaks with Yevaud.",
            attributes={
                "participants": ["Ged", "Yevaud"],
                "locationName": "Pendor",
            },
            evidence_count=1,
        )
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/curation/events/{record.id}")
    assert response.status_code == 200
    assert response.json() == {
        "recordId": str(record.id),
        "sourceRecordId": str(record.id),
        "recordType": "event",
        "canonicalName": "Dragon Parley",
        "summary": "Ged speaks with Yevaud.",
        "attributes": {
            "participants": ["Ged", "Yevaud"],
            "locationName": "Pendor",
        },
        "evidenceCount": 1,
        "isCanonical": False,
        "status": "active",
        "mergedIntoId": None,
        "evidence": [
            {
                "evidenceLinkId": response.json()["evidence"][0]["evidenceLinkId"],
                "sourceSpanId": response.json()["evidence"][0]["sourceSpanId"],
                "sourceDocumentId": response.json()["evidence"][0]["sourceDocumentId"],
                "relationshipType": "supports",
                "startOffset": 0,
                "endOffset": 1,
                "excerptText": "Dragon Parley-0",
                "chapterLabel": None,
                "pageNumber": None,
            }
        ],
    }
