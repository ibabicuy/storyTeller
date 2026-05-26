from __future__ import annotations

import pytest


def _create_project(api_client) -> dict:
    response = api_client.post(
        "/api/projects",
        json={
            "title": "Conversation Test Project",
            "description": "A project for conversation API tests.",
            "sourceKind": "pasted_text",
            "storyText": "In the beginning was the word.",
        },
    )
    assert response.status_code == 202
    return response.json()


# CONV-07: session persisted after message
@pytest.mark.xfail(reason="CONV-07: not yet implemented", strict=True)
def test_session_persisted_after_message(api_client) -> None:
    """POST a message to a session, then GET the session — user message appears in history."""
    created = _create_project(api_client)
    project_id = created["projectId"]

    # Create a conversation session
    session_response = api_client.post(
        f"/api/projects/{project_id}/conversations",
        json={
            "characterId": "00000000-0000-0000-0000-000000000001",
            "chronologicalBoundary": 5,
        },
    )
    assert session_response.status_code == 201
    session_data = session_response.json()
    session_id = session_data["sessionId"]

    # Post a message
    message_response = api_client.post(
        f"/api/projects/{project_id}/conversations/{session_id}/messages",
        json={"content": "Who are you?"},
    )
    assert message_response.status_code == 200

    # GET session and assert user message appears
    get_response = api_client.get(
        f"/api/projects/{project_id}/conversations/{session_id}"
    )
    assert get_response.status_code == 200
    session_detail = get_response.json()
    messages = session_detail.get("messages", [])
    user_messages = [m for m in messages if m.get("role") == "user"]
    assert len(user_messages) > 0
    assert any("Who are you?" in m.get("content", "") for m in user_messages)


# CONV-08: list sessions for project
@pytest.mark.xfail(reason="CONV-08: not yet implemented", strict=True)
def test_list_sessions_for_project(api_client) -> None:
    """Create two sessions for the same project — GET /conversations returns both."""
    created = _create_project(api_client)
    project_id = created["projectId"]

    # Create first session
    session1_response = api_client.post(
        f"/api/projects/{project_id}/conversations",
        json={
            "characterId": "00000000-0000-0000-0000-000000000001",
            "chronologicalBoundary": 3,
        },
    )
    assert session1_response.status_code == 201
    session1_id = session1_response.json()["sessionId"]

    # Create second session
    session2_response = api_client.post(
        f"/api/projects/{project_id}/conversations",
        json={
            "characterId": "00000000-0000-0000-0000-000000000001",
            "chronologicalBoundary": 7,
        },
    )
    assert session2_response.status_code == 201
    session2_id = session2_response.json()["sessionId"]

    # List sessions
    list_response = api_client.get(f"/api/projects/{project_id}/conversations")
    assert list_response.status_code == 200
    sessions = list_response.json()
    assert isinstance(sessions, list)
    session_ids = [s["sessionId"] for s in sessions]
    assert session1_id in session_ids
    assert session2_id in session_ids
