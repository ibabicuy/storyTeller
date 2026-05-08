from __future__ import annotations

from uuid import UUID, uuid4

from app.db.models import NarrativeRecord, Project, ProjectRevision, StoryArc, StoryArcEvent
from app.db.session import get_db_session


def _create_project(api_client) -> dict[str, str]:
    response = api_client.post(
        "/api/projects",
        json={
            "title": "Arc Test Project",
            "description": "A project for arc API tests.",
            "sourceKind": "pasted_text",
            "storyText": "In the beginning was the word.",
        },
    )
    assert response.status_code == 202
    return response.json()


# ARC-04: create arc
def test_create_arc_returns_201_with_manual_origin(api_client) -> None:
    created = _create_project(api_client)
    project_id = created["projectId"]
    response = api_client.post(
        f"/api/projects/{project_id}/arcs",
        json={"name": "The Fellowship's Journey"},
    )
    assert response.status_code == 201
    arc = response.json()
    assert arc["name"] == "The Fellowship's Journey"
    assert arc["origin"] == "manual"
    assert "arcId" in arc


# ARC-04: created arc appears in list
def test_created_arc_appears_in_list(api_client) -> None:
    created = _create_project(api_client)
    project_id = created["projectId"]
    api_client.post(f"/api/projects/{project_id}/arcs", json={"name": "List Arc"})
    response = api_client.get(f"/api/projects/{project_id}/arcs")
    assert response.status_code == 200
    names = [a["name"] for a in response.json()]
    assert "List Arc" in names


# ARC-05: add event to arc
def test_add_event_to_arc_returns_event_in_arc(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])
    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Test")
        session.add(revision)
        session.flush()
        event = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="event",
            canonical_name="The Battle of Five Armies",
        )
        session.add(event)
        arc = StoryArc(project_id=project.id, name="War Arc", origin="manual")
        session.add(arc)
        session.commit()
        event_id = str(event.id)
        arc_id = str(arc.id)
    finally:
        session.close()
    response = api_client.post(
        f"/api/projects/{project_id}/arcs/{arc_id}/events",
        json={"eventId": event_id},
    )
    assert response.status_code == 200
    body = response.json()
    assert any(e["eventId"] == event_id for e in body["events"])


# ARC-05: remove event from arc leaves other memberships intact
def test_remove_event_from_arc_leaves_other_memberships(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])
    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Test")
        session.add(revision)
        session.flush()
        event_a = NarrativeRecord(
            project_id=project.id, project_revision_id=revision.id,
            record_type="event", canonical_name="Event A",
        )
        event_b = NarrativeRecord(
            project_id=project.id, project_revision_id=revision.id,
            record_type="event", canonical_name="Event B",
        )
        arc = StoryArc(project_id=project.id, name="Two Event Arc", origin="manual")
        session.add_all([event_a, event_b, arc])
        session.flush()
        session.add(StoryArcEvent(arc_id=arc.id, event_id=event_a.id))
        session.add(StoryArcEvent(arc_id=arc.id, event_id=event_b.id))
        session.commit()
        event_a_id = str(event_a.id)
        event_b_id = str(event_b.id)
        arc_id = str(arc.id)
    finally:
        session.close()
    response = api_client.delete(
        f"/api/projects/{project_id}/arcs/{arc_id}/events/{event_a_id}"
    )
    assert response.status_code == 200
    body = response.json()
    remaining_ids = [e["eventId"] for e in body["events"]]
    assert event_a_id not in remaining_ids
    assert event_b_id in remaining_ids


# ARC-05 / T-11-02: duplicate event membership returns 409
def test_add_duplicate_event_returns_409(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])
    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Test")
        session.add(revision)
        session.flush()
        event = NarrativeRecord(
            project_id=project.id, project_revision_id=revision.id,
            record_type="event", canonical_name="Duplicate Event",
        )
        arc = StoryArc(project_id=project.id, name="Dupe Arc", origin="manual")
        session.add_all([event, arc])
        session.flush()
        session.add(StoryArcEvent(arc_id=arc.id, event_id=event.id))
        session.commit()
        event_id = str(event.id)
        arc_id = str(arc.id)
    finally:
        session.close()
    response = api_client.post(
        f"/api/projects/{project_id}/arcs/{arc_id}/events",
        json={"eventId": event_id},
    )
    assert response.status_code == 409


# ARC-06: rename arc reflected in subsequent reads
def test_rename_arc_reflected_in_subsequent_reads(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])
    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        arc = StoryArc(project_id=project.id, name="Old Name", origin="manual")
        session.add(arc)
        session.commit()
        arc_id = str(arc.id)
    finally:
        session.close()
    response = api_client.patch(
        f"/api/projects/{project_id}/arcs/{arc_id}",
        json={"name": "New Name"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "New Name"
    get_response = api_client.get(f"/api/projects/{project_id}/arcs/{arc_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "New Name"


# ARC-06: delete arc removes event memberships
def test_delete_arc_removes_event_memberships(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])
    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Test")
        session.add(revision)
        session.flush()
        event = NarrativeRecord(
            project_id=project.id, project_revision_id=revision.id,
            record_type="event", canonical_name="Event to orphan",
        )
        arc = StoryArc(project_id=project.id, name="Doomed Arc", origin="manual")
        session.add_all([event, arc])
        session.flush()
        session.add(StoryArcEvent(arc_id=arc.id, event_id=event.id))
        session.commit()
        arc_id = str(arc.id)
    finally:
        session.close()
    response = api_client.delete(f"/api/projects/{project_id}/arcs/{arc_id}")
    assert response.status_code == 204
    get_response = api_client.get(f"/api/projects/{project_id}/arcs/{arc_id}")
    assert get_response.status_code == 404


# SC-2 (ARC-03): event can belong to multiple arcs via API
def test_event_can_belong_to_multiple_arcs_via_api(api_client) -> None:
    created = _create_project(api_client)
    project_id = UUID(created["projectId"])
    session = get_db_session()
    try:
        project = session.get(Project, project_id)
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Test")
        session.add(revision)
        session.flush()
        event = NarrativeRecord(
            project_id=project.id, project_revision_id=revision.id,
            record_type="event", canonical_name="Shared Event",
        )
        arc_a = StoryArc(project_id=project.id, name="Arc Alpha", origin="manual")
        arc_b = StoryArc(project_id=project.id, name="Arc Beta", origin="manual")
        session.add_all([event, arc_a, arc_b])
        session.commit()
        event_id = str(event.id)
        arc_a_id = str(arc_a.id)
        arc_b_id = str(arc_b.id)
    finally:
        session.close()
    resp_a = api_client.post(
        f"/api/projects/{project_id}/arcs/{arc_a_id}/events",
        json={"eventId": event_id},
    )
    assert resp_a.status_code == 200
    resp_b = api_client.post(
        f"/api/projects/{project_id}/arcs/{arc_b_id}/events",
        json={"eventId": event_id},
    )
    assert resp_b.status_code == 200


# SC-4: arc not found returns 404
def test_arc_not_found_returns_404(api_client) -> None:
    created = _create_project(api_client)
    project_id = created["projectId"]
    nonexistent = str(uuid4())
    response = api_client.get(f"/api/projects/{project_id}/arcs/{nonexistent}")
    assert response.status_code == 404


# SC-4: project not found returns 404
def test_project_not_found_returns_404(api_client) -> None:
    nonexistent = str(uuid4())
    response = api_client.get(f"/api/projects/{nonexistent}/arcs")
    assert response.status_code == 404
