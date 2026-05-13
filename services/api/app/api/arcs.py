from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.db.models import StoryArc
from app.db.session import get_db_session
from app.repositories.arcs import (
    ArcEventAlreadyMember,
    ArcEventNotFound,
    add_event_to_arc,
    create_arc,
    delete_arc,
    get_arc,
    list_arcs,
    remove_event_from_arc,
    update_arc,
)
from app.repositories.projects import get_project
from app.schemas.arcs import (
    ArcCreateRequest,
    ArcEventAddRequest,
    ArcListItemResponse,
    ArcResponse,
    ArcUpdateRequest,
)

router = APIRouter(prefix="/api/projects", tags=["arcs"])


def get_session() -> Session:
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()


def _check_project_or_404(project_id: UUID, session: Session) -> None:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )


def _serialize_arc(arc: StoryArc) -> dict[str, Any]:
    return ArcResponse.model_validate(
        {
            "arcId": str(arc.id),
            "projectId": str(arc.project_id),
            "name": arc.name,
            "description": arc.description,
            "origin": arc.origin,
            "createdAt": arc.created_at.isoformat(),
            "updatedAt": arc.updated_at.isoformat(),
            "events": [
                {
                    "eventId": str(ae.event_id),
                    "canonicalName": ae.event.canonical_name,
                    "chronologicalOrder": ae.event.chronological_order,
                }
                for ae in arc.arc_events
            ],
        }
    ).model_dump(by_alias=True)


def _serialize_arc_list_item(arc: StoryArc) -> dict[str, Any]:
    return ArcListItemResponse.model_validate(
        {
            "arcId": str(arc.id),
            "projectId": str(arc.project_id),
            "name": arc.name,
            "description": arc.description,
            "origin": arc.origin,
            "eventCount": len(arc.arc_events),
            "createdAt": arc.created_at.isoformat(),
            "updatedAt": arc.updated_at.isoformat(),
        }
    ).model_dump(by_alias=True)


@router.get("/{project_id}/arcs")
def list_arcs_endpoint(
    project_id: UUID,
    session: Session = Depends(get_session),
) -> list[dict[str, Any]]:
    _check_project_or_404(project_id, session)
    arcs = list_arcs(session, project_id=project_id)
    return [_serialize_arc_list_item(arc) for arc in arcs]


@router.post("/{project_id}/arcs", status_code=status.HTTP_201_CREATED)
def create_arc_endpoint(
    project_id: UUID,
    body: ArcCreateRequest,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    arc = create_arc(
        session,
        project_id=project_id,
        name=body.name,
        description=body.description,
    )
    return _serialize_arc(arc)


@router.get("/{project_id}/arcs/{arc_id}")
def get_arc_endpoint(
    project_id: UUID,
    arc_id: UUID,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    arc = get_arc(session, project_id=project_id, arc_id=arc_id)
    if arc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found"
        )
    return _serialize_arc(arc)


@router.patch("/{project_id}/arcs/{arc_id}")
def update_arc_endpoint(
    project_id: UUID,
    arc_id: UUID,
    body: ArcUpdateRequest,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    arc = update_arc(
        session,
        project_id=project_id,
        arc_id=arc_id,
        name=body.name,
        description=body.description,
        fields_set=body.model_fields_set,
    )
    if arc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found"
        )
    return _serialize_arc(arc)


@router.delete("/{project_id}/arcs/{arc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_arc_endpoint(
    project_id: UUID,
    arc_id: UUID,
    session: Session = Depends(get_session),
) -> Response:
    _check_project_or_404(project_id, session)
    deleted = delete_arc(session, project_id=project_id, arc_id=arc_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{project_id}/arcs/{arc_id}/events")
def add_event_to_arc_endpoint(
    project_id: UUID,
    arc_id: UUID,
    body: ArcEventAddRequest,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    try:
        arc = add_event_to_arc(
            session,
            project_id=project_id,
            arc_id=arc_id,
            event_id=UUID(body.event_id),
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found"
        )
    except ArcEventNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event not found in project"
        )
    except ArcEventAlreadyMember:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event is already a member of this arc",
        )
    return _serialize_arc(arc)


@router.delete("/{project_id}/arcs/{arc_id}/events/{event_id}")
def remove_event_from_arc_endpoint(
    project_id: UUID,
    arc_id: UUID,
    event_id: UUID,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    try:
        arc = remove_event_from_arc(
            session,
            project_id=project_id,
            arc_id=arc_id,
            event_id=event_id,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found"
        )
    except ArcEventNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event is not in this arc"
        )
    return _serialize_arc(arc)
