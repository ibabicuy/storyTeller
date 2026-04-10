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
