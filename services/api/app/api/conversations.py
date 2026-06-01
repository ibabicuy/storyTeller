"""Conversations API router.

Endpoints:
- GET    /api/projects/{project_id}/conversations
- POST   /api/projects/{project_id}/conversations              (201)
- GET    /api/projects/{project_id}/conversations/{session_id}
- DELETE /api/projects/{project_id}/conversations/{session_id} (204)
- POST   /api/projects/{project_id}/conversations/{session_id}/messages (SSE)

The streaming endpoint persists the user message synchronously BEFORE returning
the EventSourceResponse — this guarantees CONV-07 (server-side persistence) even
when the LLM stream subsequently fails. Post-stream assistant-message persistence
runs inside a fresh ``get_db_session()`` context to avoid DetachedInstanceError
in the async generator (Pitfall 1).
"""
from __future__ import annotations

import logging
from collections.abc import Generator
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.sse import EventSourceResponse, ServerSentEvent
from sqlalchemy.orm import Session

from app.db.models import ConversationSession
from app.db.session import get_db_session
from app.repositories.conversations import (
    InvalidCharacterRecord,
    append_message,
    create_session,
    delete_session,
    get_session_with_messages,
    list_sessions,
)
from app.repositories.projects import get_project
from app.schemas.conversations import (
    MessageResponse,
    MessageSendRequest,
    SessionCreateRequest,
    SessionListItemResponse,
    SessionResponse,
)
from app.services.conversation.base import (
    ConversationError,
    get_conversation_provider,
)
from app.services.conversation.config import load_conversation_config
from app.services.conversation.prompt import build_messages
from app.services.conversation.retrieval import retrieve_bounded_context

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/projects", tags=["conversations"])


def get_session() -> Generator[Session, None, None]:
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


def _serialize_message(message: Any) -> dict[str, Any]:
    return MessageResponse.model_validate(
        {
            "messageId": str(message.id),
            "sessionId": str(message.session_id),
            "role": message.role,
            "content": message.content,
            "createdAt": message.created_at.isoformat(),
        }
    ).model_dump(by_alias=True)


def _serialize_session(conv: ConversationSession) -> dict[str, Any]:
    return SessionResponse.model_validate(
        {
            "sessionId": str(conv.id),
            "projectId": str(conv.project_id),
            "characterRecordId": str(conv.character_record_id),
            "chronologicalBoundary": conv.chronological_boundary,
            "title": conv.title,
            "createdAt": conv.created_at.isoformat(),
            "updatedAt": conv.updated_at.isoformat(),
            "messages": [_serialize_message(m) for m in conv.messages],
        }
    ).model_dump(by_alias=True)


def _serialize_session_list_item(conv: ConversationSession) -> dict[str, Any]:
    return SessionListItemResponse.model_validate(
        {
            "sessionId": str(conv.id),
            "projectId": str(conv.project_id),
            "characterRecordId": str(conv.character_record_id),
            "chronologicalBoundary": conv.chronological_boundary,
            "title": conv.title,
            "messageCount": len(conv.messages),
            "createdAt": conv.created_at.isoformat(),
        }
    ).model_dump(by_alias=True)


@router.get("/{project_id}/conversations")
def list_conversations_endpoint(
    project_id: UUID,
    session: Session = Depends(get_session),
) -> list[dict[str, Any]]:
    _check_project_or_404(project_id, session)
    sessions = list_sessions(session, project_id=project_id)
    return [_serialize_session_list_item(s) for s in sessions]


@router.post(
    "/{project_id}/conversations",
    status_code=status.HTTP_201_CREATED,
)
def create_conversation_endpoint(
    project_id: UUID,
    body: SessionCreateRequest,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    try:
        conv = create_session(
            session,
            project_id=project_id,
            character_record_id=body.character_record_id,
            chronological_boundary=body.chronological_boundary,
        )
    except InvalidCharacterRecord as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        # Invalid UUID format
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    return _serialize_session(conv)


@router.get("/{project_id}/conversations/{session_id}")
def get_conversation_endpoint(
    project_id: UUID,
    session_id: UUID,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    conv = get_session_with_messages(
        session, project_id=project_id, session_id=session_id
    )
    if conv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation session not found",
        )
    return _serialize_session(conv)


@router.delete(
    "/{project_id}/conversations/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_conversation_endpoint(
    project_id: UUID,
    session_id: UUID,
    session: Session = Depends(get_session),
) -> Response:
    _check_project_or_404(project_id, session)
    deleted = delete_session(
        session, project_id=project_id, session_id=session_id
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation session not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{project_id}/conversations/{session_id}/messages",
    response_class=EventSourceResponse,
)
async def send_message_endpoint(
    project_id: UUID,
    session_id: UUID,
    body: MessageSendRequest,
    session: Session = Depends(get_session),
):
    """Stream a conversation turn as Server-Sent Events.

    FastAPI 0.135's SSE integration consumes the path operation itself as an
    async generator when ``response_class=EventSourceResponse`` — yield
    ``ServerSentEvent`` instances directly; do NOT return an
    EventSourceResponse wrapping a separate generator.

    Flow:
    1. Validate project + session (raise 404 if missing).
    2. Persist the user message synchronously (CONV-07: history survives even
       if the LLM stream subsequently fails).
    3. Resolve active revision, run retrieval, build prompt — all using the
       request-scoped DB session.
    4. Stream tokens via provider.stream_chat; persist the assistant message
       in a fresh DB session at the end (Pitfall 1: avoid DetachedInstanceError
       in async generator scope).
    5. Emit terminating ``event: done`` (or ``event: error`` on failure).
    """
    _check_project_or_404(project_id, session)
    conv = get_session_with_messages(
        session, project_id=project_id, session_id=session_id
    )
    if conv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation session not found",
        )

    # CONV-07: persist user message BEFORE any retrieval / LLM work. If
    # downstream steps fail (e.g. no embedding index, LLM unavailable) the
    # user message is still stored and visible via GET /conversations/{sid}.
    append_message(
        session, session_id=session_id, role="user", content=body.content
    )

    project = get_project(session, project_id)
    active_revision_id = (
        project.active_revision_id if project is not None else None
    )
    boundary = conv.chronological_boundary
    character_record_id = conv.character_record_id

    # Pre-compute everything that touches the request-scoped DB session BEFORE
    # we start yielding tokens (the request-scoped session lifetime is bound
    # to the dependency; after the response body starts streaming we work
    # with detached data and fresh sessions only).
    context_chunks: list[str] = []
    retrieval_error: str | None = None
    if active_revision_id is None:
        retrieval_error = "No active revision index for this project."
    else:
        try:
            context_chunks = await retrieve_bounded_context(
                session,
                query=body.content,
                character_record_id=str(character_record_id),
                project_revision_id=str(active_revision_id),
                boundary=boundary,
            )
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning(
                "Retrieval failed for session %s: %s", session_id, exc
            )
            retrieval_error = "Retrieval failed; replying without story context."

    # Reload session (messages now include the just-appended user message).
    conv = get_session_with_messages(
        session, project_id=project_id, session_id=session_id
    )
    if conv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation session disappeared mid-request",
        )

    setup_error: str | None = retrieval_error
    messages: list[dict] | None = None
    config = None
    provider = None
    if setup_error is None:
        try:
            messages = build_messages(conv, context_chunks, body.content)
            config = load_conversation_config()
            provider = get_conversation_provider(config)
        except Exception as exc:
            logger.warning(
                "Conversation setup failed for session %s: %s",
                session_id,
                exc,
            )
            setup_error = str(exc) or "Conversation setup failed"

    # ---- SSE stream starts here (path operation acts as async generator) ----
    if setup_error is not None or provider is None or config is None or messages is None:
        yield ServerSentEvent(
            event="error",
            data={"detail": setup_error or "Conversation setup failed"},
        )
        yield ServerSentEvent(event="done", data={})
        return

    accumulated: list[str] = []
    try:
        async for token in provider.stream_chat(messages, config):
            accumulated.append(token)
            yield ServerSentEvent(data={"token": token})
        full_content = "".join(accumulated)
        # Persist assistant message in a FRESH DB session — the request-
        # scoped session may be closed by the time we reach here.
        post_db = get_db_session()
        try:
            append_message(
                post_db,
                session_id=session_id,
                role="assistant",
                content=full_content,
            )
        finally:
            post_db.close()
        yield ServerSentEvent(event="done", data={})
    except ConversationError as exc:
        logger.warning(
            "Conversation provider error for session %s: %s",
            session_id,
            exc,
        )
        yield ServerSentEvent(event="error", data={"detail": str(exc)})
    except Exception:
        # Generic catch: never leak internal traceback to the client
        # (T-13-05-04 mitigation).
        logger.exception(
            "Unexpected conversation error for session %s", session_id
        )
        yield ServerSentEvent(
            event="error",
            data={"detail": "Internal error during conversation"},
        )
