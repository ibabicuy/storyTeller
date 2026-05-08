from __future__ import annotations

from pydantic import Field

from app.schemas.projects import CamelModel


class ArcCreateRequest(CamelModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None


class ArcUpdateRequest(CamelModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None


class ArcEventAddRequest(CamelModel):
    event_id: str = Field(validation_alias="eventId", serialization_alias="eventId")


class ArcEventResponse(CamelModel):
    event_id: str = Field(validation_alias="eventId", serialization_alias="eventId")
    canonical_name: str = Field(
        validation_alias="canonicalName", serialization_alias="canonicalName"
    )
    chronological_order: int | None = Field(
        default=None,
        validation_alias="chronologicalOrder",
        serialization_alias="chronologicalOrder",
    )


class ArcResponse(CamelModel):
    arc_id: str = Field(validation_alias="arcId", serialization_alias="arcId")
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    name: str
    description: str | None = None
    origin: str
    created_at: str = Field(validation_alias="createdAt", serialization_alias="createdAt")
    updated_at: str = Field(validation_alias="updatedAt", serialization_alias="updatedAt")
    events: list[ArcEventResponse] = Field(default_factory=list)


class ArcListItemResponse(CamelModel):
    arc_id: str = Field(validation_alias="arcId", serialization_alias="arcId")
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    name: str
    description: str | None = None
    origin: str
    event_count: int = Field(
        validation_alias="eventCount", serialization_alias="eventCount"
    )
    created_at: str = Field(validation_alias="createdAt", serialization_alias="createdAt")
    updated_at: str = Field(validation_alias="updatedAt", serialization_alias="updatedAt")
