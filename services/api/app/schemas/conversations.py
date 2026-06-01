from __future__ import annotations

from pydantic import Field

from app.schemas.projects import CamelModel


class SessionCreateRequest(CamelModel):
    """Request body for POST /api/projects/{pid}/conversations.

    Accepts ``characterId`` (camelCase alias) per the existing API test contract.
    """

    character_record_id: str = Field(
        validation_alias="characterId",
        serialization_alias="characterId",
        min_length=1,
        max_length=64,
    )
    chronological_boundary: int = Field(
        validation_alias="chronologicalBoundary",
        serialization_alias="chronologicalBoundary",
        ge=0,
    )


class MessageSendRequest(CamelModel):
    """Request body for POST /api/projects/{pid}/conversations/{sid}/messages.

    ``content`` capped at 2000 chars (T-13-05-02 DoS mitigation per threat model).
    """

    content: str = Field(min_length=1, max_length=2000)


class MessageResponse(CamelModel):
    message_id: str = Field(
        validation_alias="messageId", serialization_alias="messageId"
    )
    session_id: str = Field(
        validation_alias="sessionId", serialization_alias="sessionId"
    )
    role: str
    content: str
    created_at: str = Field(
        validation_alias="createdAt", serialization_alias="createdAt"
    )


class SessionResponse(CamelModel):
    session_id: str = Field(
        validation_alias="sessionId", serialization_alias="sessionId"
    )
    project_id: str = Field(
        validation_alias="projectId", serialization_alias="projectId"
    )
    character_record_id: str = Field(
        validation_alias="characterRecordId",
        serialization_alias="characterRecordId",
    )
    chronological_boundary: int = Field(
        validation_alias="chronologicalBoundary",
        serialization_alias="chronologicalBoundary",
    )
    title: str | None = None
    created_at: str = Field(
        validation_alias="createdAt", serialization_alias="createdAt"
    )
    updated_at: str = Field(
        validation_alias="updatedAt", serialization_alias="updatedAt"
    )
    messages: list[MessageResponse] = Field(default_factory=list)


class SessionListItemResponse(CamelModel):
    session_id: str = Field(
        validation_alias="sessionId", serialization_alias="sessionId"
    )
    project_id: str = Field(
        validation_alias="projectId", serialization_alias="projectId"
    )
    character_record_id: str = Field(
        validation_alias="characterRecordId",
        serialization_alias="characterRecordId",
    )
    chronological_boundary: int = Field(
        validation_alias="chronologicalBoundary",
        serialization_alias="chronologicalBoundary",
    )
    title: str | None = None
    message_count: int = Field(
        validation_alias="messageCount", serialization_alias="messageCount"
    )
    created_at: str = Field(
        validation_alias="createdAt", serialization_alias="createdAt"
    )
