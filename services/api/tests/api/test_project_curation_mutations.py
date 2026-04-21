from __future__ import annotations

from uuid import UUID

from app.db.models import NarrativeRecord, Project, ProjectRevision
from app.db.session import get_db_session


def _create_project(api_client) -> dict[str, str]:
    response = api_client.post(
        "/api/projects",
        json={
            "title": "The Tombs of Atuan",
            "description": "Labyrinths, names, and choosing freedom.",
            "sourceKind": "pasted_text",
            "storyText": "There was no moonlight in the Undertomb.",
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
    return record


def test_character_curation_patch_persists_canonical_values(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        record = _seed_record(
            session=session,
            project=project,
            revision=revision,
            record_type="character",
            canonical_name="Tenar",
            summary="Priestess of the Tombs.",
            attributes={"roles": ["priestess"]},
        )
        session.commit()
    finally:
        session.close()

    patch_response = api_client.patch(
        f"/api/projects/{created['projectId']}/curation/characters/{record.id}",
        json={
            "canonicalName": "Arha / Tenar",
            "summary": "Priestess who chooses freedom.",
            "attributes": {"roles": ["priestess", "traveler"]},
        },
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["canonicalName"] == "Arha / Tenar"
    assert patch_response.json()["isCanonical"] is True

    detail_response = api_client.get(
        f"/api/projects/{created['projectId']}/curation/characters/{patch_response.json()['recordId']}"
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["canonicalName"] == "Arha / Tenar"
    assert detail_response.json()["summary"] == "Priestess who chooses freedom."
    assert detail_response.json()["attributes"] == {"roles": ["priestess", "traveler"], "relationships": []}


def test_event_curation_patch_does_not_mutate_source_record(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        record = _seed_record(
            session=session,
            project=project,
            revision=revision,
            record_type="event",
            canonical_name="Freedom Chosen",
            summary="Tenar leaves the Tombs.",
            attributes={"participants": ["Tenar"]},
        )
        session.commit()
    finally:
        session.close()

    patch_response = api_client.patch(
        f"/api/projects/{created['projectId']}/curation/events/{record.id}",
        json={
            "canonicalName": "Tenar Leaves the Tombs",
            "summary": "Tenar chooses a life outside the Tombs.",
            "attributes": {"participants": ["Tenar", "Ged"]},
        },
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["canonicalName"] == "Tenar Leaves the Tombs"

    session = get_db_session()
    try:
        source = session.get(NarrativeRecord, record.id)
        assert source.canonical_name == "Freedom Chosen"
        assert source.summary == "Tenar leaves the Tombs."
        assert source.attributes_json == {"participants": ["Tenar"]}
    finally:
        session.close()
