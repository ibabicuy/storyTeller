from __future__ import annotations


def test_reopening_project_returns_saved_overview_and_latest_revision(api_client) -> None:
    create_response = api_client.post(
        "/api/projects",
        json={
            "title": "A Wizard of Earthsea",
            "description": "Ged's early mistakes and hard-won balance.",
            "sourceKind": "pasted_text",
            "storyText": "The island of Gont, a single mountain that lifts a mile above the storm-racked sea...",
        },
    )
    assert create_response.status_code == 202

    created_project = create_response.json()

    autosave_response = api_client.patch(
        f"/api/projects/{created_project['projectId']}",
        json={
            "description": "Ged's early mistakes, pride, and hard-won balance.",
            "storyText": "The island of Gont rises mountain-steep from the North Reach.",
        },
    )
    assert autosave_response.status_code == 200

    reopen_response = api_client.get(f"/api/projects/{created_project['projectId']}")
    assert reopen_response.status_code == 200
    assert reopen_response.json() == {
        "projectId": created_project["projectId"],
        "title": "A Wizard of Earthsea",
        "description": "Ged's early mistakes, pride, and hard-won balance.",
        "overviewRoute": f"/projects/{created_project['projectId']}",
        "sourceDocumentId": reopen_response.json()["sourceDocumentId"],
        "sourceKind": "pasted_text",
        "sourceStatus": "saved",
        "latestRevision": 2,
        "storyFileName": None,
        "storyMimeType": None,
        "storyByteSize": None,
        "processingStatus": {
            "projectId": created_project["projectId"],
            "activeRevision": 1,
            "currentRun": {
                "runId": reopen_response.json()["processingStatus"]["currentRun"]["runId"],
                "runKind": "initial",
                "stage": "queued",
                "sourceKind": "pasted_text",
                "startedAt": None,
                "completedAt": None,
                "failedAt": None,
                "errorSummary": None,
                "updatedAt": reopen_response.json()["processingStatus"]["currentRun"]["updatedAt"],
            },
            "runHistory": [reopen_response.json()["processingStatus"]["currentRun"]],
            "lastSuccessfulRun": None,
        },
    }
