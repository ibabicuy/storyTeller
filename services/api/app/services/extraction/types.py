from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator

_VALID_RELATIONSHIP_TYPES = {"supports", "contradicts", "mentions"}


class ExtractionModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvidenceSnippet(ExtractionModel):
    excerpt_text: str
    relationship_type: Literal["supports", "contradicts", "mentions"] = "supports"

    @field_validator("relationship_type", mode="before")
    @classmethod
    def coerce_relationship_type(cls, v: object) -> object:
        if not isinstance(v, str) or v not in _VALID_RELATIONSHIP_TYPES:
            return "supports"
        return v


class ExtractionRecordBase(ExtractionModel):
    record_type: str
    canonical_name: str
    summary: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    evidence: list[EvidenceSnippet] = Field(default_factory=list)

    @field_validator("evidence", mode="before")
    @classmethod
    def coerce_evidence(cls, v: object) -> object:
        """Coerce plain strings to EvidenceSnippet dicts.

        Some LLMs (e.g. llama3.2) return evidence as a list of raw strings
        instead of {"excerpt_text": ..., "relationship_type": ...} objects.
        """
        if not isinstance(v, list):
            return v
        coerced = []
        for item in v:
            if isinstance(item, str):
                coerced.append({"excerpt_text": item, "relationship_type": "supports"})
            else:
                coerced.append(item)
        return coerced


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
