from __future__ import annotations

from uuid import UUID

from app.db.models import CuratedRecord, NarrativeRecord, Project, ProjectRevision
from app.db.session import get_db_session
from app.repositories.project_curation import upsert_curated_record_from_source_baseline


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


def test_character_merge_marks_loser_as_merged_and_dedupes_aliases(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        winner_source = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A mage from Gont.",
            attributes_json={
                "aliases": ["Sparrowhawk"],
                "relationships": [{"name": "Vetch", "relationship_type": "friend"}],
            },
        )
        loser_source = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged the Archmage",
            summary="The same wizard under a later title.",
            attributes_json={
                "aliases": ["Ged", "Sparrowhawk"],
                "relationships": [{"name": "Vetch", "relationship_type": "friend"}],
            },
        )
        session.add(winner_source)
        session.add(loser_source)
        session.commit()
        winner = upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=winner_source.id,
        )
        loser = upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=loser_source.id,
        )
    finally:
        session.close()

    response = api_client.post(
        f"/api/projects/{created['projectId']}/curation/characters/merge",
        json={
            "winnerRecordId": str(winner.id),
            "loserRecordId": str(loser.id),
        },
    )
    assert response.status_code == 200
    assert response.json()["mergedIntoId"] is None
    assert response.json()["attributes"]["aliases"] == ["Sparrowhawk", "Ged"]
    assert len(response.json()["attributes"]["relationships"]) == 1

    session = get_db_session()
    try:
        merged_loser = session.get(CuratedRecord, loser.id)
        assert merged_loser.status == "merged"
        assert merged_loser.merged_into_id == winner.id
    finally:
        session.close()
