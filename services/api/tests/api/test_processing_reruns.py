from __future__ import annotations

from uuid import UUID

from app.db.models import ProcessingRun, Project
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
