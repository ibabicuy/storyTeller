from __future__ import annotations

from uuid import UUID

from app.db.models import ProcessingRun, Project
from app.db.session import get_db_session


def _create_project(api_client) -> dict[str, str]:
    response = api_client.post(
        "/api/projects",
        json={
            "title": "Piranesi",
            "description": "A house, a sea, and careful observation.",
            "sourceKind": "pasted_text",
            "storyText": "When I first came to the House, I thought it was all there was.",
        },
    )
    assert response.status_code == 202
    return response.json()


def test_processing_status_exposes_discrete_pipeline_stages(api_client) -> None:
    created = _create_project(api_client)

    session = get_db_session()
    try:
        project = session.get(Project, UUID(created["projectId"]))
        run = project.processing_runs[0]
        run.stage = "normalizing"
        session.commit()
    finally:
        session.close()

    normalizing_response = api_client.get(f"/api/projects/{created['projectId']}/processing-status")
    assert normalizing_response.status_code == 200
    assert normalizing_response.json()["currentRun"]["stage"] == "normalizing"

    session = get_db_session()
    try:
        project = session.get(Project, UUID(created["projectId"]))
        run = project.processing_runs[0]
        run.stage = "extracting"
        session.commit()
    finally:
        session.close()

    extracting_response = api_client.get(f"/api/projects/{created['projectId']}/processing-status")
    assert extracting_response.status_code == 200
    assert extracting_response.json()["currentRun"]["stage"] == "extracting"

    session = get_db_session()
    try:
        project = session.get(Project, UUID(created["projectId"]))
        run = project.processing_runs[0]
        run.stage = "completed"
        session.commit()
    finally:
        session.close()

    completed_response = api_client.get(f"/api/projects/{created['projectId']}/processing-status")
    assert completed_response.status_code == 200
    assert completed_response.json()["currentRun"]["stage"] == "completed"


def test_failed_status_exposes_safe_error_summary(api_client) -> None:
    created = _create_project(api_client)

    session = get_db_session()
    try:
        run = session.query(ProcessingRun).filter_by(project_id=UUID(created["projectId"])).one()
        run.stage = "failed"
        run.error_summary = "Normalization failed for unsupported chapter markup."
        run.error_detail = "Traceback: parser://epub/internal stack secret"
        session.commit()
    finally:
        session.close()

    response = api_client.get(f"/api/projects/{created['projectId']}/processing-status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["currentRun"]["stage"] == "failed"
    assert payload["currentRun"]["errorSummary"] == "Normalization failed for unsupported chapter markup."
    assert "Traceback" not in str(payload)
    assert payload["currentRun"]["updatedAt"]
