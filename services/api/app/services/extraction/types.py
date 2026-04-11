from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter


class ExtractionModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvidenceSnippet(ExtractionModel):
    excerpt_text: str
    relationship_type: Literal["supports", "contradicts", "mentions"] = "supports"


class ExtractionRecordBase(ExtractionModel):
    record_type: str
    canonical_name: str
    summary: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    evidence: list[EvidenceSnippet] = Field(default_factory=list)


class CharacterExtractionRecord(ExtractionRecordBase):
    record_type: Literal["character"]


class EventExtractionRecord(ExtractionRecordBase):
    record_type: Literal["event"]


class LocationExtractionRecord(ExtractionRecordBase):
    record_type: Literal["location"]


class OrganizationExtractionRecord(ExtractionRecordBase):
    record_type: Literal["organization"]


ExtractionRecord = Annotated[
    CharacterExtractionRecord
    | EventExtractionRecord
    | LocationExtractionRecord
    | OrganizationExtractionRecord,
    Field(discriminator="record_type"),
]

_RECORD_LIST_ADAPTER = TypeAdapter(list[ExtractionRecord])


class ExtractionEnvelope(ExtractionModel):
    records: list[ExtractionRecord]

    @classmethod
    def model_validate(cls, obj: Any, *args: Any, **kwargs: Any) -> "ExtractionEnvelope":
        if isinstance(obj, dict) and "records" in obj:
            obj = {**obj, "records": _RECORD_LIST_ADAPTER.validate_python(obj["records"])}
        return super().model_validate(obj, *args, **kwargs)
