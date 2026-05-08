from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.db.models import NarrativeRecord, StoryArc, StoryArcEvent


class ArcEventAlreadyMember(Exception):
    """Raised when an event is already a member of the arc."""


class ArcEventNotFound(Exception):
    """Raised when an event membership does not exist in the arc."""


def get_arc(session: Session, *, project_id: UUID, arc_id: UUID) -> StoryArc | None:
    return session.execute(
        select(StoryArc)
        .options(selectinload(StoryArc.arc_events).selectinload(StoryArcEvent.event))
        .where(StoryArc.id == arc_id)
        .where(StoryArc.project_id == project_id)
    ).scalar_one_or_none()


def list_arcs(session: Session, *, project_id: UUID) -> list[StoryArc]:
    return list(
        session.execute(
            select(StoryArc)
            .options(selectinload(StoryArc.arc_events))
            .where(StoryArc.project_id == project_id)
            .order_by(StoryArc.created_at.asc())
        ).scalars().all()
    )


def create_arc(
    session: Session,
    *,
    project_id: UUID,
    name: str,
    description: str | None,
) -> StoryArc:
    arc = StoryArc(
        id=uuid4(),
        project_id=project_id,
        name=name,
        description=description,
        origin="manual",
    )
    session.add(arc)
    session.flush()
    session.commit()
    return get_arc(session, project_id=project_id, arc_id=arc.id)  # type: ignore[return-value]


def update_arc(
    session: Session,
    *,
    project_id: UUID,
    arc_id: UUID,
    name: str | None,
    description: str | None,
    fields_set: set[str],
) -> StoryArc | None:
    arc = get_arc(session, project_id=project_id, arc_id=arc_id)
    if arc is None:
        return None
    if "name" in fields_set and name is not None:
        arc.name = name
    if "description" in fields_set:
        arc.description = description
    session.flush()
    session.commit()
    return get_arc(session, project_id=project_id, arc_id=arc_id)


def delete_arc(session: Session, *, project_id: UUID, arc_id: UUID) -> bool:
    arc = session.execute(
        select(StoryArc)
        .where(StoryArc.id == arc_id)
        .where(StoryArc.project_id == project_id)
    ).scalar_one_or_none()
    if arc is None:
        return False
    session.delete(arc)
    session.commit()
    return True


def add_event_to_arc(
    session: Session,
    *,
    project_id: UUID,
    arc_id: UUID,
    event_id: UUID,
) -> StoryArc:
    arc = session.execute(
        select(StoryArc)
        .where(StoryArc.id == arc_id)
        .where(StoryArc.project_id == project_id)
    ).scalar_one_or_none()
    if arc is None:
        raise ValueError("Arc not found in project")

    event = session.execute(
        select(NarrativeRecord)
        .where(NarrativeRecord.id == event_id)
        .where(NarrativeRecord.project_id == project_id)
        .where(NarrativeRecord.record_type == "event")
    ).scalar_one_or_none()
    if event is None:
        raise ArcEventNotFound("Event not found in project")

    membership = StoryArcEvent(arc_id=arc_id, event_id=event_id)
    session.add(membership)
    try:
        session.flush()
    except IntegrityError:
        session.rollback()
        raise ArcEventAlreadyMember("Event is already a member of this arc")
    session.commit()
    return get_arc(session, project_id=project_id, arc_id=arc_id)  # type: ignore[return-value]


def remove_event_from_arc(
    session: Session,
    *,
    project_id: UUID,
    arc_id: UUID,
    event_id: UUID,
) -> StoryArc:
    arc = session.execute(
        select(StoryArc)
        .where(StoryArc.id == arc_id)
        .where(StoryArc.project_id == project_id)
    ).scalar_one_or_none()
    if arc is None:
        raise ValueError("Arc not found in project")

    result = session.execute(
        delete(StoryArcEvent)
        .where(StoryArcEvent.arc_id == arc_id)
        .where(StoryArcEvent.event_id == event_id)
    )
    if result.rowcount == 0:
        raise ArcEventNotFound("Event is not a member of this arc")
    session.commit()
    return get_arc(session, project_id=project_id, arc_id=arc_id)  # type: ignore[return-value]
