from __future__ import annotations

from typing import Annotated, Literal, TypeAlias

from fastapi import File, Form, UploadFile
from pydantic import BaseModel, ConfigDict, Field

SourceKind: TypeAlias = Literal["pasted_text", "uploaded_file"]
SourceStatus: TypeAlias = Literal["draft", "saved"]
EvidenceRelationshipType: TypeAlias = Literal["supports", "contradicts", "mentions"]
ProcessingStage: TypeAlias = Literal["queued", "normalizing", "extracting", "completed", "failed"]
ProcessingRunKind: TypeAlias = Literal["initial", "rerun"]
NarrativeRecordType: TypeAlias = Literal["character", "event", "location", "organization"]


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")


class CreateProjectTextRequest(CamelModel):
    title: str
    description: str
    source_kind: Literal["pasted_text"] = Field(
        validation_alias="sourceKind",
        serialization_alias="sourceKind",
    )
    story_text: str = Field(
        validation_alias="storyText",
        serialization_alias="storyText",
    )


class LoadDemoProjectRequest(CamelModel):
    fixture_key: Literal["obsidian_citadel", "lantern_dossier"] = Field(
        validation_alias="fixtureKey",
        serialization_alias="fixtureKey",
    )


class AutosaveProjectRequest(CamelModel):
    description: str
    story_text: str | None = Field(
        default=None,
        validation_alias="storyText",
        serialization_alias="storyText",
    )


class ProjectOverviewResponse(CamelModel):
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    title: str
    description: str
    overview_route: str = Field(
        validation_alias="overviewRoute",
        serialization_alias="overviewRoute",
    )
    source_document_id: str = Field(
        validation_alias="sourceDocumentId",
        serialization_alias="sourceDocumentId",
    )
    source_kind: SourceKind = Field(
        validation_alias="sourceKind",
        serialization_alias="sourceKind",
    )
    source_status: SourceStatus = Field(
        validation_alias="sourceStatus",
        serialization_alias="sourceStatus",
    )
    latest_revision: int = Field(
        validation_alias="latestRevision",
        serialization_alias="latestRevision",
    )
    story_file_name: str | None = Field(
        default=None,
        validation_alias="storyFileName",
        serialization_alias="storyFileName",
    )
    story_mime_type: str | None = Field(
        default=None,
        validation_alias="storyMimeType",
        serialization_alias="storyMimeType",
    )
    story_byte_size: int | None = Field(
        default=None,
        validation_alias="storyByteSize",
        serialization_alias="storyByteSize",
    )


class ProcessingRunResponse(CamelModel):
    run_id: str = Field(validation_alias="runId", serialization_alias="runId")
    run_kind: ProcessingRunKind = Field(
        validation_alias="runKind",
        serialization_alias="runKind",
    )
    stage: ProcessingStage
    source_kind: SourceKind = Field(
        validation_alias="sourceKind",
        serialization_alias="sourceKind",
    )
    started_at: str | None = Field(
        default=None,
        validation_alias="startedAt",
        serialization_alias="startedAt",
    )
    completed_at: str | None = Field(
        default=None,
        validation_alias="completedAt",
        serialization_alias="completedAt",
    )
    failed_at: str | None = Field(
        default=None,
        validation_alias="failedAt",
        serialization_alias="failedAt",
    )
    error_summary: str | None = Field(
        default=None,
        validation_alias="errorSummary",
        serialization_alias="errorSummary",
    )
    updated_at: str | None = Field(
        default=None,
        validation_alias="updatedAt",
        serialization_alias="updatedAt",
    )


class ProcessingStatusResponse(CamelModel):
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    active_revision: int = Field(
        validation_alias="activeRevision",
        serialization_alias="activeRevision",
    )
    current_run: ProcessingRunResponse | None = Field(
        default=None,
        validation_alias="currentRun",
        serialization_alias="currentRun",
    )
    run_history: list[ProcessingRunResponse] = Field(
        default_factory=list,
        validation_alias="runHistory",
        serialization_alias="runHistory",
    )
    last_successful_run: ProcessingRunResponse | None = Field(
        default=None,
        validation_alias="lastSuccessfulRun",
        serialization_alias="lastSuccessfulRun",
    )


class ProjectCreateResponse(ProjectOverviewResponse):
    processing_status: ProcessingStatusResponse | None = Field(
        default=None,
        validation_alias="processingStatus",
        serialization_alias="processingStatus",
    )


class SourceSpanResponse(CamelModel):
    source_span_id: str = Field(validation_alias="sourceSpanId", serialization_alias="sourceSpanId")
    source_document_id: str = Field(
        validation_alias="sourceDocumentId",
        serialization_alias="sourceDocumentId",
    )
    start_offset: int = Field(validation_alias="startOffset", serialization_alias="startOffset")
    end_offset: int = Field(validation_alias="endOffset", serialization_alias="endOffset")
    excerpt_text: str = Field(validation_alias="excerptText", serialization_alias="excerptText")
    chapter_label: str | None = Field(
        default=None,
        validation_alias="chapterLabel",
        serialization_alias="chapterLabel",
    )
    page_number: int | None = Field(
        default=None,
        validation_alias="pageNumber",
        serialization_alias="pageNumber",
    )


class EvidenceLinkResponse(CamelModel):
    evidence_link_id: str = Field(
        validation_alias="evidenceLinkId",
        serialization_alias="evidenceLinkId",
    )
    narrative_record_id: str = Field(
        validation_alias="narrativeRecordId",
        serialization_alias="narrativeRecordId",
    )
    source_span_id: str = Field(validation_alias="sourceSpanId", serialization_alias="sourceSpanId")
    relationship_type: EvidenceRelationshipType = Field(
        validation_alias="relationshipType",
        serialization_alias="relationshipType",
    )


class CuratedEvidenceItemResponse(CamelModel):
    evidence_link_id: str = Field(
        validation_alias="evidenceLinkId",
        serialization_alias="evidenceLinkId",
    )
    source_span_id: str = Field(validation_alias="sourceSpanId", serialization_alias="sourceSpanId")
    source_document_id: str = Field(
        validation_alias="sourceDocumentId",
        serialization_alias="sourceDocumentId",
    )
    relationship_type: EvidenceRelationshipType = Field(
        validation_alias="relationshipType",
        serialization_alias="relationshipType",
    )
    start_offset: int = Field(validation_alias="startOffset", serialization_alias="startOffset")
    end_offset: int = Field(validation_alias="endOffset", serialization_alias="endOffset")
    excerpt_text: str = Field(validation_alias="excerptText", serialization_alias="excerptText")
    chapter_label: str | None = Field(
        default=None,
        validation_alias="chapterLabel",
        serialization_alias="chapterLabel",
    )
    page_number: int | None = Field(
        default=None,
        validation_alias="pageNumber",
        serialization_alias="pageNumber",
    )


class CuratedRecordListItemResponse(CamelModel):
    record_id: str = Field(validation_alias="recordId", serialization_alias="recordId")
    source_record_id: str = Field(
        validation_alias="sourceRecordId",
        serialization_alias="sourceRecordId",
    )
    record_type: NarrativeRecordType = Field(
        validation_alias="recordType",
        serialization_alias="recordType",
    )
    canonical_name: str = Field(
        validation_alias="canonicalName",
        serialization_alias="canonicalName",
    )
    summary: str | None = None
    attributes: dict[str, object] = Field(default_factory=dict)
    evidence_count: int = Field(
        validation_alias="evidenceCount",
        serialization_alias="evidenceCount",
    )
    is_canonical: bool = Field(
        validation_alias="isCanonical",
        serialization_alias="isCanonical",
    )
    status: str
    merged_into_id: str | None = Field(
        default=None,
        validation_alias="mergedIntoId",
        serialization_alias="mergedIntoId",
    )


class CuratedRecordDetailResponse(CuratedRecordListItemResponse):
    evidence: list[CuratedEvidenceItemResponse] = Field(default_factory=list)


class CuratedRecordUpdateRequest(CamelModel):
    canonical_name: str | None = Field(
        default=None,
        validation_alias="canonicalName",
        serialization_alias="canonicalName",
    )
    summary: str | None = None
    attributes: dict[str, object] | None = None


class CuratedCharacterMergeRequest(CamelModel):
    winner_record_id: str = Field(
        validation_alias="winnerRecordId",
        serialization_alias="winnerRecordId",
    )
    loser_record_id: str = Field(
        validation_alias="loserRecordId",
        serialization_alias="loserRecordId",
    )


class CuratedRelationshipUpdateRequest(CamelModel):
    target_name: str | None = Field(
        default=None,
        validation_alias="targetName",
        serialization_alias="targetName",
    )
    relationship_type: str | None = Field(
        default=None,
        validation_alias="relationshipType",
        serialization_alias="relationshipType",
    )
    summary: str | None = None


class ExplorationQueryParams(CamelModel):
    q: str | None = None
    character: str | None = None
    location: str | None = None
    section: str | None = None
    spoiler_boundary: str | None = Field(
        default=None,
        validation_alias="spoilerBoundary",
        serialization_alias="spoilerBoundary",
    )


class ExplorationFilterOptionResponse(CamelModel):
    value: str
    label: str


class ExplorationFilterMetadataResponse(CamelModel):
    characters: list[ExplorationFilterOptionResponse] = Field(default_factory=list)
    locations: list[ExplorationFilterOptionResponse] = Field(default_factory=list)
    sections: list[ExplorationFilterOptionResponse] = Field(default_factory=list)


class ExplorationCharacterCardResponse(CamelModel):
    record_id: str = Field(validation_alias="recordId", serialization_alias="recordId")
    source_record_id: str = Field(
        validation_alias="sourceRecordId",
        serialization_alias="sourceRecordId",
    )
    canonical_name: str = Field(
        validation_alias="canonicalName",
        serialization_alias="canonicalName",
    )
    summary: str | None = None
    aliases: list[str] = Field(default_factory=list)
    related_entities: list[str] = Field(
        default_factory=list,
        validation_alias="relatedEntities",
        serialization_alias="relatedEntities",
    )
    evidence_count: int = Field(
        validation_alias="evidenceCount",
        serialization_alias="evidenceCount",
    )
    section_labels: list[str] = Field(
        default_factory=list,
        validation_alias="sectionLabels",
        serialization_alias="sectionLabels",
    )
    is_canonical: bool = Field(
        validation_alias="isCanonical",
        serialization_alias="isCanonical",
    )


class ExplorationCharacterListResponse(CamelModel):
    items: list[ExplorationCharacterCardResponse] = Field(default_factory=list)
    filters: ExplorationFilterMetadataResponse


class ExplorationCharacterDetailResponse(CamelModel):
    record_id: str = Field(validation_alias="recordId", serialization_alias="recordId")
    source_record_id: str = Field(
        validation_alias="sourceRecordId",
        serialization_alias="sourceRecordId",
    )
    record_type: NarrativeRecordType = Field(
        validation_alias="recordType",
        serialization_alias="recordType",
    )
    canonical_name: str = Field(
        validation_alias="canonicalName",
        serialization_alias="canonicalName",
    )
    summary: str | None = None
    aliases: list[str] = Field(default_factory=list)
    related_entities: list[str] = Field(
        default_factory=list,
        validation_alias="relatedEntities",
        serialization_alias="relatedEntities",
    )
    attributes: dict[str, object] = Field(default_factory=dict)
    evidence_count: int = Field(
        validation_alias="evidenceCount",
        serialization_alias="evidenceCount",
    )
    section_labels: list[str] = Field(
        default_factory=list,
        validation_alias="sectionLabels",
        serialization_alias="sectionLabels",
    )
    is_canonical: bool = Field(
        validation_alias="isCanonical",
        serialization_alias="isCanonical",
    )
    evidence: list[CuratedEvidenceItemResponse] = Field(default_factory=list)
    relationships: list[ExplorationRelationshipItem] = Field(default_factory=list)
    knowledge_facts: list[ExplorationKnowledgeFact] = Field(
        default_factory=list,
        validation_alias="knowledgeFacts",
        serialization_alias="knowledgeFacts",
    )


class ExplorationTimelineItemResponse(CamelModel):
    record_id: str = Field(validation_alias="recordId", serialization_alias="recordId")
    source_record_id: str = Field(
        validation_alias="sourceRecordId",
        serialization_alias="sourceRecordId",
    )
    canonical_name: str = Field(
        validation_alias="canonicalName",
        serialization_alias="canonicalName",
    )
    summary: str | None = None
    participants: list[str] = Field(default_factory=list)
    location_name: str | None = Field(
        default=None,
        validation_alias="locationName",
        serialization_alias="locationName",
    )
    section_labels: list[str] = Field(
        default_factory=list,
        validation_alias="sectionLabels",
        serialization_alias="sectionLabels",
    )
    evidence_count: int = Field(
        validation_alias="evidenceCount",
        serialization_alias="evidenceCount",
    )
    narrative_order: int | None = Field(
        default=None,
        validation_alias="narrativeOrder",
        serialization_alias="narrativeOrder",
    )
    order_label: str | None = Field(
        default=None,
        validation_alias="orderLabel",
        serialization_alias="orderLabel",
    )
    is_order_approximate: bool = Field(
        validation_alias="isOrderApproximate",
        serialization_alias="isOrderApproximate",
    )
    evidence: list[CuratedEvidenceItemResponse] = Field(default_factory=list)


class ExplorationTimelineResponse(CamelModel):
    items: list[ExplorationTimelineItemResponse] = Field(default_factory=list)
    filters: ExplorationFilterMetadataResponse


class ExplorationRelationshipItem(CamelModel):
    relationship_id: str = Field(validation_alias="relationshipId", serialization_alias="relationshipId")
    source_record_id: str = Field(validation_alias="sourceRecordId", serialization_alias="sourceRecordId")
    source_canonical_name: str = Field(
        validation_alias="sourceCanonicalName",
        serialization_alias="sourceCanonicalName",
    )
    source_record_type: NarrativeRecordType = Field(
        validation_alias="sourceRecordType",
        serialization_alias="sourceRecordType",
    )
    target_record_id: str = Field(validation_alias="targetRecordId", serialization_alias="targetRecordId")
    target_canonical_name: str = Field(
        validation_alias="targetCanonicalName",
        serialization_alias="targetCanonicalName",
    )
    target_record_type: NarrativeRecordType = Field(
        validation_alias="targetRecordType",
        serialization_alias="targetRecordType",
    )
    relationship_type: str = Field(validation_alias="relationshipType", serialization_alias="relationshipType")
    summary: str | None = None
    evidence_count: int = Field(validation_alias="evidenceCount", serialization_alias="evidenceCount")
    evidence: list[CuratedEvidenceItemResponse] = Field(default_factory=list)


class ExplorationKnowledgeFact(CamelModel):
    fact_id: str = Field(validation_alias="factId", serialization_alias="factId")
    description: str
    section_label: str | None = Field(
        default=None,
        validation_alias="sectionLabel",
        serialization_alias="sectionLabel",
    )
    narrative_order: int | None = Field(
        default=None,
        validation_alias="narrativeOrder",
        serialization_alias="narrativeOrder",
    )
    evidence: list[CuratedEvidenceItemResponse] = Field(default_factory=list)


class ExplorationRelationshipListResponse(CamelModel):
    items: list[ExplorationRelationshipItem] = Field(default_factory=list)
    filters: ExplorationFilterMetadataResponse


class ExplorationSearchResultResponse(CamelModel):
    record_id: str = Field(validation_alias="recordId", serialization_alias="recordId")
    source_record_id: str = Field(
        validation_alias="sourceRecordId",
        serialization_alias="sourceRecordId",
    )
    record_type: NarrativeRecordType = Field(
        validation_alias="recordType",
        serialization_alias="recordType",
    )
    canonical_name: str = Field(
        validation_alias="canonicalName",
        serialization_alias="canonicalName",
    )
    summary: str | None = None
    matched_on: list[str] = Field(
        default_factory=list,
        validation_alias="matchedOn",
        serialization_alias="matchedOn",
    )
    section_labels: list[str] = Field(
        default_factory=list,
        validation_alias="sectionLabels",
        serialization_alias="sectionLabels",
    )


class ExplorationSearchResponse(CamelModel):
    results: list[ExplorationSearchResultResponse] = Field(default_factory=list)
    filters: ExplorationFilterMetadataResponse


class NarrativeRecordListItemResponse(CamelModel):
    record_type: NarrativeRecordType = Field(
        validation_alias="recordType",
        serialization_alias="recordType",
    )
    canonical_name: str = Field(
        validation_alias="canonicalName",
        serialization_alias="canonicalName",
    )
    summary: str | None = None
    attributes: dict[str, object] = Field(default_factory=dict)
    evidence_count: int = Field(
        validation_alias="evidenceCount",
        serialization_alias="evidenceCount",
    )


NarrativeRecordListResponse: TypeAlias = list[NarrativeRecordListItemResponse]


class CreateProjectUploadForm(CamelModel):
    title: str
    description: str
    source_kind: Literal["uploaded_file"] = Field(
        validation_alias="sourceKind",
        serialization_alias="sourceKind",
    )
    story_file_name: str | None = Field(
        default=None,
        validation_alias="storyFileName",
        serialization_alias="storyFileName",
    )


async def parse_create_project_upload_form(
    title: Annotated[str, Form(...)],
    description: Annotated[str, Form(...)],
    source_kind: Annotated[Literal["uploaded_file"], Form(alias="sourceKind")],
    story_file: Annotated[UploadFile, File(alias="storyFile")],
) -> tuple[CreateProjectUploadForm, UploadFile]:
    form = CreateProjectUploadForm(
        title=title,
        description=description,
        sourceKind=source_kind,
        storyFileName=story_file.filename,
    )
    return form, story_file
