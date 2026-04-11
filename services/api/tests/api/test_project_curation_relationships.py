from __future__ import annotations

from uuid import UUID

from app.db.models import NarrativeRecord, Project, ProjectRevision
from app.db.session import get_db_session
from app.repositories.project_curation import upsert_curated_record_from_source_baseline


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


def test_character_relationship_patch_updates_one_relationship_by_stable_id(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        record = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Tenar",
            summary="Priestess of the Tombs.",
            attributes_json={
                "relationships": [
                    {"name": "Ged", "relationship_type": "ally"},
                    {"name": "Kossil", "relationship_type": "rival"},
                ]
            },
        )
        session.add(record)
        session.commit()
        curated = upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=record.id,
        )
        relationship_id = curated.attributes_json["relationships"][0]["id"]
    finally:
        session.close()

    response = api_client.patch(
        f"/api/projects/{created['projectId']}/curation/characters/{curated.id}/relationships/{relationship_id}",
        json={
            "targetName": "Ged Sparrowhawk",
            "relationshipType": "ally",
            "summary": "Trusted companion",
        },
    )
    assert response.status_code == 200
    assert response.json()["attributes"]["relationships"][0]["targetName"] == "Ged Sparrowhawk"
    assert response.json()["attributes"]["relationships"][0]["summary"] == "Trusted companion"
    assert response.json()["attributes"]["relationships"][1]["targetName"] == "Kossil"


def test_character_relationship_delete_removes_only_matching_relationship(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        record = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Tenar",
            summary="Priestess of the Tombs.",
            attributes_json={
                "relationships": [
                    {"name": "Ged", "relationship_type": "ally"},
                    {"name": "Kossil", "relationship_type": "rival"},
                ]
            },
        )
        session.add(record)
        session.commit()
        curated = upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=record.id,
        )
        relationship_id = curated.attributes_json["relationships"][1]["id"]
    finally:
        session.close()

    response = api_client.delete(
        f"/api/projects/{created['projectId']}/curation/characters/{curated.id}/relationships/{relationship_id}"
    )
    assert response.status_code == 200
    assert len(response.json()["attributes"]["relationships"]) == 1
    assert response.json()["attributes"]["relationships"][0]["targetName"] == "Ged"
