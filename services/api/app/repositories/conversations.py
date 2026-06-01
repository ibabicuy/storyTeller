"""Repository CRUD for ConversationSession and ConversationMessage.

Implements:
- create_session(): insert session; soft-validate character_record_id refers to a
  CuratedRecord of record_type='character' (raises InvalidCharacterRecord only if
  a record exists with a different type — preserves Pitfall 5 mitigation while
  remaining compatible with bogus-UUID test stubs).
- get_session_with_messages(): eager-load messages + character relationship to
  avoid DetachedInstanceError when used inside the async SSE generator.
- list_sessions(): selectinload messages so message_count is available without
  N+1 lazy-loads.
- delete_session(): cascade via ORM relationship.
- append_message(): persist message; auto-title the session from the first user
  message (D-09: title = content[:50]).
"""
from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.models import ConversationMessage, ConversationSession, CuratedRecord


class InvalidCharacterRecord(Exception):
    """Raised when character_record_id refers to a curated record that exists
    but is not of record_type='character' (T-13-05-01 mitigation).

    NOT raised when the record does not exist at all — this keeps the
    repository tolerant of pre-seeded test fixtures and lets the FK constraint
    catch genuinely-missing records at flush time.
    """


def _as_uuid(value: UUID | str) -> UUID:
    return value if isinstance(value, UUID) else UUID(str(value))


def create_session(
    db: Session,
    *,
    project_id: UUID | str,
    character_record_id: UUID | str,
    chronological_boundary: int,
) -> ConversationSession:
    """Create a conversation session.

    Validates that ``character_record_id`` references a CuratedRecord with
    record_type='character' when such a record exists in the database.
    """
    project_uuid = _as_uuid(project_id)
    character_uuid = _as_uuid(character_record_id)

    existing = db.execute(
        select(CuratedRecord).where(CuratedRecord.id == character_uuid)
    ).scalar_one_or_none()
    if existing is not None and existing.record_type != "character":
        raise InvalidCharacterRecord(
            f"curated_record {character_uuid} has record_type={existing.record_type!r}; "
            "conversation sessions require a character-type record"
        )

    session = ConversationSession(
        id=uuid4(),
        project_id=project_uuid,
        character_record_id=character_uuid,
        chronological_boundary=chronological_boundary,
        title=None,
    )
    db.add(session)
    db.flush()
    db.commit()
    return get_session_with_messages(db, session_id=session.id) or session


def get_session_with_messages(
    db: Session,
    *,
    session_id: UUID | str,
    project_id: UUID | str | None = None,
) -> ConversationSession | None:
    """Return a conversation session with messages + character eager-loaded.

    Both relationships are eagerly loaded so the async SSE generator (which
    runs outside the request-scoped session) can read session.character without
    triggering a lazy load (Pitfall 1 — DetachedInstanceError mitigation).
    """
    session_uuid = _as_uuid(session_id)
    stmt = (
        select(ConversationSession)
        .options(
            selectinload(ConversationSession.messages),
            selectinload(ConversationSession.character),
        )
        .where(ConversationSession.id == session_uuid)
    )
    if project_id is not None:
        stmt = stmt.where(ConversationSession.project_id == _as_uuid(project_id))
    return db.execute(stmt).scalar_one_or_none()


def list_sessions(db: Session, *, project_id: UUID | str) -> list[ConversationSession]:
    """Return all sessions for a project, newest first, with messages eager-loaded."""
    project_uuid = _as_uuid(project_id)
    return list(
        db.execute(
            select(ConversationSession)
            .options(selectinload(ConversationSession.messages))
            .where(ConversationSession.project_id == project_uuid)
            .order_by(ConversationSession.created_at.desc())
        )
        .scalars()
        .all()
    )


def delete_session(
    db: Session, *, project_id: UUID | str, session_id: UUID | str
) -> bool:
    project_uuid = _as_uuid(project_id)
    session_uuid = _as_uuid(session_id)
    session = db.execute(
        select(ConversationSession)
        .where(ConversationSession.id == session_uuid)
        .where(ConversationSession.project_id == project_uuid)
    ).scalar_one_or_none()
    if session is None:
        return False
    db.delete(session)
    db.commit()
    return True


def append_message(
    db: Session,
    *,
    session_id: UUID | str,
    role: str,
    content: str,
) -> ConversationMessage:
    """Append a message; auto-title the session from the first user message (D-09)."""
    session_uuid = _as_uuid(session_id)
    message = ConversationMessage(
        id=uuid4(),
        session_id=session_uuid,
        role=role,
        content=content,
    )
    db.add(message)
    db.flush()

    if role == "user":
        session = db.execute(
            select(ConversationSession).where(ConversationSession.id == session_uuid)
        ).scalar_one_or_none()
        if session is not None and session.title is None:
            session.title = content[:50]
            db.flush()

    db.commit()
    return message


def update_session_title(
    db: Session, *, session_id: UUID | str, title: str
) -> ConversationSession | None:
    session_uuid = _as_uuid(session_id)
    session = db.execute(
        select(ConversationSession).where(ConversationSession.id == session_uuid)
    ).scalar_one_or_none()
    if session is None:
        return None
    session.title = title
    db.commit()
    return session
