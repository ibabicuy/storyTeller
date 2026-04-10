from __future__ import annotations

from app.db.models import Project
from app.schemas.projects import ProjectCreateResponse, ProjectOverviewResponse
from app.services.ingestion_status import build_processing_status


def build_project_overview(project: Project) -> ProjectOverviewResponse:
    source_document = project.source_documents[0]
    latest_revision = max(revision.revision_number for revision in project.revisions)
    return ProjectOverviewResponse(
        projectId=str(project.id),
        title=project.title,
        description=project.description,
        overviewRoute=project.overview_route,
        sourceDocumentId=str(source_document.id),
        sourceKind=source_document.source_kind,
        sourceStatus=source_document.source_status,
        latestRevision=latest_revision,
        storyFileName=source_document.original_filename,
        storyMimeType=source_document.mime_type,
        storyByteSize=source_document.byte_size,
    )


def build_project_create_response(project: Project) -> ProjectCreateResponse:
    overview = build_project_overview(project)
    return ProjectCreateResponse(
        **overview.model_dump(),
        processingStatus=build_processing_status(project),
    )
