from __future__ import annotations

from uuid import UUID

from app.db.models import NarrativeRecord, ProcessingRun, Project, ProjectRevision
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


def test_rerunning_project_creates_new_run_without_duplicate_project(api_client) -> None:
    created = _create_project(api_client)

    rerun_response = api_client.post(f"/api/projects/{created['projectId']}/processing-runs")
    assert rerun_response.status_code == 202

    payload = rerun_response.json()
    assert payload["projectId"] == created["projectId"]
    assert payload["currentRun"]["runKind"] == "rerun"
    assert payload["currentRun"]["stage"] == "queued"
    assert len(payload["runHistory"]) == 2
    assert payload["runHistory"][0]["runKind"] == "rerun"
    assert payload["runHistory"][1]["runKind"] == "initial"

    session = get_db_session()
    try:
        assert session.query(Project).count() == 1
        assert session.query(ProcessingRun).filter_by(project_id=UUID(created["projectId"])).count() == 2
    finally:
        session.close()


def test_failed_rerun_preserves_last_successful_output_pointer(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        initial_run = project.processing_runs[0]
        project.active_revision_id = project.revisions[0].id
        initial_run.stage = "completed"
        session.commit()
    finally:
        session.close()

    rerun_response = api_client.post(f"/api/projects/{created['projectId']}/processing-runs")
    assert rerun_response.status_code == 202

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        rerun = sorted(project.processing_runs, key=lambda run: run.created_at)[-1]
        rerun.stage = "failed"
        rerun.error_summary = "Extraction timed out after normalization."
        rerun.error_detail = "internal parser trace"
        session.commit()
    finally:
        session.close()

    status_response = api_client.get(f"/api/projects/{created['projectId']}/processing-status")
    assert status_response.status_code == 200
    payload = status_response.json()
    assert payload["activeRevision"] == 1
    assert payload["currentRun"]["runKind"] == "rerun"
    assert payload["currentRun"]["stage"] == "failed"
    assert payload["currentRun"]["errorSummary"] == "Extraction timed out after normalization."


def test_failed_rerun_keeps_record_list_endpoints_on_last_successful_revision(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        successful_revision = project.revisions[0]
        failed_revision = ProjectRevision(
            project_id=project.id,
            revision_number=2,
            change_summary="failed rerun extraction",
        )
        session.add(failed_revision)
        session.flush()
        project.active_revision_id = successful_revision.id
        session.add(
            NarrativeRecord(
                project_id=project.id,
                project_revision_id=successful_revision.id,
                record_type="character",
                canonical_name="Tenar",
                summary="Priestess of the Tombs.",
                attributes_json={"roles": ["priestess"]},
            )
        )
        session.add(
            NarrativeRecord(
                project_id=project.id,
                project_revision_id=failed_revision.id,
                record_type="character",
                canonical_name="Ged",
                summary="A mage from Gont.",
                attributes_json={"roles": ["wizard"]},
            )
        )
        initial_run = project.processing_runs[0]
        initial_run.stage = "completed"
        rerun = ProcessingRun(
            project_id=project.id,
            run_kind="rerun",
            stage="failed",
            source_kind=project.source_documents[0].source_kind,
            error_summary="Extraction timed out after normalization.",
            error_detail="internal parser trace",
        )
        session.add(rerun)
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/characters")
    assert response.status_code == 200
    assert response.json() == [
        {
            "recordType": "character",
            "canonicalName": "Tenar",
            "summary": "Priestess of the Tombs.",
            "attributes": {"roles": ["priestess"]},
            "evidenceCount": 0,
        }
    ]
