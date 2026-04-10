from __future__ import annotations

from io import BytesIO

from app.db.models import Project
from app.db.session import get_db_session


def test_submitting_pasted_text_enqueues_one_initial_run(api_client) -> None:
    response = api_client.post(
        "/api/projects",
        json={
            "title": "The Left Hand of Darkness",
            "description": "Winter politics and envoy intrigue.",
            "sourceKind": "pasted_text",
            "storyText": "On Gethen, nothing was one, and nothing was the same.",
        },
    )

    assert response.status_code == 202

    payload = response.json()
    assert payload["projectId"]
    assert payload["processingStatus"]["currentRun"]["runKind"] == "initial"
    assert payload["processingStatus"]["currentRun"]["stage"] == "queued"
    assert payload["processingStatus"]["currentRun"]["sourceKind"] == "pasted_text"
    assert payload["processingStatus"]["currentRun"]["errorSummary"] is None
    assert payload["processingStatus"]["runHistory"] == [payload["processingStatus"]["currentRun"]]
    assert payload["processingStatus"]["activeRevision"] == 1
    assert payload["overviewRoute"] == f"/projects/{payload['projectId']}"

    session = get_db_session()
    try:
        projects = session.query(Project).all()
        assert len(projects) == 1
    finally:
        session.close()


def test_submitting_supported_uploaded_file_enqueues_one_initial_run(api_client) -> None:
    upload = BytesIO(b"%PDF-1.7 fake")
    response = api_client.post(
        "/api/projects",
        data={
            "title": "Moby-Dick",
            "description": "A whaling voyage turned obsession.",
            "sourceKind": "uploaded_file",
        },
        files={
            "storyFile": ("moby-dick.pdf", upload, "application/pdf"),
        },
    )

    assert response.status_code == 202

    payload = response.json()
    assert payload["processingStatus"]["currentRun"]["runKind"] == "initial"
    assert payload["processingStatus"]["currentRun"]["stage"] == "queued"
    assert payload["processingStatus"]["currentRun"]["sourceKind"] == "uploaded_file"
    assert payload["processingStatus"]["runHistory"] == [payload["processingStatus"]["currentRun"]]
