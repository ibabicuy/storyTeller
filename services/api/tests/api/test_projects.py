from __future__ import annotations

from io import BytesIO


def test_create_project_from_pasted_text_requires_complete_payload(api_client) -> None:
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
    assert payload["title"] == "The Left Hand of Darkness"
    assert payload["description"] == "Winter politics and envoy intrigue."
    assert payload["overviewRoute"].startswith("/projects/")
    assert payload["sourceKind"] == "pasted_text"
    assert payload["processingStatus"]["currentRun"]["runKind"] == "initial"
    assert payload["processingStatus"]["currentRun"]["stage"] == "queued"
    assert payload["processingStatus"]["activeRevision"] == 1

    missing_story_text = api_client.post(
        "/api/projects",
        json={
            "title": "The Left Hand of Darkness",
            "description": "Winter politics and envoy intrigue.",
            "sourceKind": "pasted_text",
        },
    )
    assert missing_story_text.status_code == 422

    missing_description = api_client.post(
        "/api/projects",
        json={
            "title": "The Left Hand of Darkness",
            "sourceKind": "pasted_text",
            "storyText": "Missing the required short description.",
        },
    )
    assert missing_description.status_code == 422


def test_create_project_from_uploaded_file_persists_upload_metadata(api_client) -> None:
    upload = BytesIO(b"Call me Ishmael.")
    response = api_client.post(
        "/api/projects",
        data={
            "title": "Moby-Dick",
            "description": "A whaling voyage turned obsession.",
            "sourceKind": "uploaded_file",
        },
        files={
            "storyFile": ("moby-dick.txt", upload, "text/plain"),
        },
    )

    assert response.status_code == 202

    payload = response.json()
    assert payload["projectId"]
    assert payload["processingStatus"]["activeRevision"] == 1
    assert payload["processingStatus"]["currentRun"]["runKind"] == "initial"
    assert payload["processingStatus"]["currentRun"]["stage"] == "queued"
    assert payload["processingStatus"]["currentRun"]["sourceKind"] == "uploaded_file"

    project_row = api_client.get(f"/api/projects/{payload['projectId']}")
    assert project_row.status_code == 200
    assert project_row.json()["storyFileName"] == "moby-dick.txt"
