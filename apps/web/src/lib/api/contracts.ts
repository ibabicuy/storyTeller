export type SourceKind = "pasted_text" | "uploaded_file";

export type SourceStatus = "draft" | "saved";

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
