export type SourceKind = "pasted_text" | "uploaded_file";

export type SourceStatus = "draft" | "saved";
export type ProcessingStage = "queued" | "normalizing" | "extracting" | "completed" | "failed";
export type ProcessingRunKind = "initial" | "rerun";

export interface CreateProjectTextRequest {
  title: string;
  description: string;
  sourceKind: "pasted_text";
  storyText: string;
}

export interface CreateProjectUploadRequest {
  title: string;
  description: string;
  sourceKind: "uploaded_file";
  storyFile: File;
}

export interface AutosaveProjectRequest {
  description: string;
  storyText?: string;
}

export interface ProcessingRunResponse {
  runId: string;
  runKind: ProcessingRunKind;
  stage: ProcessingStage;
  sourceKind: SourceKind;
  startedAt?: string | null;
  completedAt?: string | null;
  failedAt?: string | null;
  errorSummary?: string | null;
  updatedAt?: string | null;
}

export interface ProcessingStatusResponse {
  projectId: string;
  activeRevision: number;
  currentRun?: ProcessingRunResponse | null;
  runHistory: ProcessingRunResponse[];
  lastSuccessfulRun?: ProcessingRunResponse | null;
}

export interface ProjectOverviewResponse {
  projectId: string;
  title: string;
  description: string;
  overviewRoute: string;
  sourceDocumentId: string;
  sourceKind: SourceKind;
  sourceStatus: SourceStatus;
  latestRevision: number;
  storyFileName?: string | null;
  storyMimeType?: string | null;
  storyByteSize?: number | null;
  processingStatus?: ProcessingStatusResponse | null;
}

export interface SourceSpanResponse {
  sourceSpanId: string;
  sourceDocumentId: string;
  startOffset: number;
  endOffset: number;
  excerptText: string;
  chapterLabel?: string | null;
  pageNumber?: number | null;
}

export interface EvidenceLinkResponse {
  evidenceLinkId: string;
  narrativeRecordId: string;
  sourceSpanId: string;
  relationshipType: "supports" | "contradicts" | "mentions";
}

export interface CuratedEvidenceItemResponse {
  evidenceLinkId: string;
  sourceSpanId: string;
  sourceDocumentId: string;
  relationshipType: "supports" | "contradicts" | "mentions";
  startOffset: number;
  endOffset: number;
  excerptText: string;
  chapterLabel?: string | null;
  pageNumber?: number | null;
}

export interface CuratedRelationshipItem {
  id: string;
  targetName: string;
  relationshipType: string;
  summary: string;
}

export interface CuratedRecordListItemResponse {
  recordId: string;
  sourceRecordId: string;
  recordType: "character" | "event" | "location" | "organization";
  canonicalName: string;
  summary?: string | null;
  attributes: Record<string, unknown>;
  evidenceCount: number;
  isCanonical: boolean;
  status: string;
  mergedIntoId?: string | null;
}

export interface CuratedRecordDetailResponse extends CuratedRecordListItemResponse {
  evidence: CuratedEvidenceItemResponse[];
}

export interface CuratedRecordUpdateRequest {
  canonicalName?: string | null;
  summary?: string | null;
  attributes?: Record<string, unknown> | null;
}

export interface CuratedCharacterMergeRequest {
  winnerRecordId: string;
  loserRecordId: string;
}

export interface CuratedRelationshipUpdateRequest {
  targetName?: string | null;
  relationshipType?: string | null;
  summary?: string | null;
}

export interface ExplorationFilterOptionResponse {
  value: string;
  label: string;
}

export interface ExplorationFilterMetadataResponse {
  characters: ExplorationFilterOptionResponse[];
  locations: ExplorationFilterOptionResponse[];
  sections: ExplorationFilterOptionResponse[];
}

export interface ExplorationCharacterCardResponse {
  recordId: string;
  sourceRecordId: string;
  canonicalName: string;
  summary?: string | null;
  aliases: string[];
  relatedEntities: string[];
  evidenceCount: number;
  sectionLabels: string[];
  isCanonical: boolean;
}

export interface ExplorationCharacterListResponse {
  items: ExplorationCharacterCardResponse[];
  filters: ExplorationFilterMetadataResponse;
}

export interface ExplorationCharacterDetailResponse {
  recordId: string;
  sourceRecordId: string;
  recordType: "character";
  canonicalName: string;
  summary?: string | null;
  aliases: string[];
  relatedEntities: string[];
  attributes: Record<string, unknown>;
  evidenceCount: number;
  sectionLabels: string[];
  isCanonical: boolean;
  evidence: CuratedEvidenceItemResponse[];
  relationships: ExplorationRelationshipItem[];
  knowledgeFacts: ExplorationKnowledgeFact[];
}

export interface ExplorationTimelineItemResponse {
  recordId: string;
  sourceRecordId: string;
  canonicalName: string;
  summary?: string | null;
  participants: string[];
  locationName?: string | null;
  sectionLabels: string[];
  evidenceCount: number;
  narrativeOrder?: number | null;
  chronologicalOrder?: number | null;
  orderLabel?: string | null;
  isOrderApproximate: boolean;
  evidence: CuratedEvidenceItemResponse[];
}

export interface ExplorationTimelineResponse {
  items: ExplorationTimelineItemResponse[];
  filters: ExplorationFilterMetadataResponse;
}

export interface ExplorationRelationshipItem {
  relationshipId: string;
  sourceRecordId: string;
  sourceCanonicalName: string;
  sourceRecordType: "character" | "event" | "location" | "organization";
  targetRecordId: string;
  targetCanonicalName: string;
  targetRecordType: "character" | "event" | "location" | "organization";
  relationshipType: string;
  summary?: string | null;
  evidenceCount: number;
  evidence: CuratedEvidenceItemResponse[];
}

export interface ExplorationRelationshipListResponse {
  items: ExplorationRelationshipItem[];
  filters: ExplorationFilterMetadataResponse;
}

export interface ExplorationKnowledgeFact {
  factId: string;
  description: string;
  sectionLabel?: string | null;
  narrativeOrder?: number | null;
  evidence: CuratedEvidenceItemResponse[];
}

export interface ExplorationSearchResultResponse {
  recordId: string;
  sourceRecordId: string;
  recordType: "character" | "event" | "location" | "organization";
  canonicalName: string;
  summary?: string | null;
  matchedOn: string[];
  sectionLabels: string[];
}

export interface ExplorationSearchResponse {
  results: ExplorationSearchResultResponse[];
  filters: ExplorationFilterMetadataResponse;
}

export interface ExplorationQueryParams {
  q?: string;
  character?: string;
  location?: string;
  section?: string;
  spoilerBoundary?: string;
}

export interface ArcEventResponse {
  eventId: string;
  canonicalName: string;
  chronologicalOrder?: number | null;
}

export interface ArcResponse {
  arcId: string;
  projectId: string;
  name: string;
  description?: string | null;
  origin: "extracted" | "manual";
  createdAt: string;
  updatedAt: string;
  events: ArcEventResponse[];
}

export interface ArcListItemResponse {
  arcId: string;
  projectId: string;
  name: string;
  description?: string | null;
  origin: "extracted" | "manual";
  eventCount: number;
  createdAt: string;
  updatedAt: string;
}
