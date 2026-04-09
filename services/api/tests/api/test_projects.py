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

    assert response.status_code == 201
    assert response.json() == {
        "projectId": response.json()["projectId"],
        "title": "The Left Hand of Darkness",
        "description": "Winter politics and envoy intrigue.",
        "overviewRoute": f"/projects/{response.json()['projectId']}",
        "sourceDocumentId": response.json()["sourceDocumentId"],
        "sourceKind": "pasted_text",
        "sourceStatus": "saved",
        "latestRevision": 1,
        "storyFileName": None,
        "storyMimeType": None,
        "storyByteSize": None,
    }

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

    assert response.status_code == 201

    payload = response.json()
    assert payload["title"] == "Moby-Dick"
    assert payload["description"] == "A whaling voyage turned obsession."
    assert payload["sourceKind"] == "uploaded_file"
    assert payload["sourceStatus"] == "saved"
    assert payload["overviewRoute"] == f"/projects/{payload['projectId']}"
    assert payload["sourceDocumentId"]
    assert payload["latestRevision"] == 1
    assert payload["storyFileName"] == "moby-dick.txt"
    assert payload["storyMimeType"] == "text/plain"
    assert payload["storyByteSize"] == len(b"Call me Ishmael.")

    project_row = api_client.get(f"/api/projects/{payload['projectId']}")
    assert project_row.status_code == 200
    assert project_row.json()["storyFileName"] == "moby-dick.txt"
