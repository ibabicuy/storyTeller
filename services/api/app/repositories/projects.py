from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.db.models import Project, ProjectRevision, SourceDocument
from app.storage.uploads import StoredUpload


@dataclass(slots=True)
class CreateProjectInput:
    title: str
    description: str
    source_kind: str
    story_text: str | None = None
    upload: StoredUpload | None = None


def create_project(session: Session, payload: CreateProjectInput) -> Project:
    project = Project(
        title=payload.title,
        description=payload.description,
        overview_route="/projects/pending",
    )
    session.add(project)
    session.flush()

    project.overview_route = f"/projects/{project.id}"

    source_document = SourceDocument(
        project_id=project.id,
        source_kind=payload.source_kind,
        source_status="saved",
        story_text=payload.story_text,
        original_filename=payload.upload.original_filename if payload.upload else None,
        mime_type=payload.upload.mime_type if payload.upload else None,
        byte_size=payload.upload.byte_size if payload.upload else None,
        stored_path=payload.upload.stored_path if payload.upload else None,
        storage_provider=payload.upload.storage_provider if payload.upload else None,
        checksum_sha256=payload.upload.checksum_sha256 if payload.upload else None,
    )
    session.add(source_document)

    revision = ProjectRevision(
        project_id=project.id,
        revision_number=1,
        change_summary="Initial project creation",
    )
    session.add(revision)
    session.flush()
    project.active_revision_id = revision.id
    session.commit()

    return get_project(session, project.id)


def autosave_project(
    session: Session,
    project_id: UUID,
    *,
    description: str,
    story_text: str | None,
) -> Project | None:
    project = get_project(session, project_id)
    if project is None:
        return None

    project.description = description
    source_document = project.source_documents[0]
    if story_text is not None and source_document.source_kind == "pasted_text":
        source_document.story_text = story_text

    latest_revision = max(revision.revision_number for revision in project.revisions)
    session.add(
        ProjectRevision(
            project_id=project.id,
            revision_number=latest_revision + 1,
            change_summary="Autosave",
        )
    )
    session.commit()
    return get_project(session, project_id)


def list_projects(session: Session) -> list[Project]:
    statement = (
        select(Project)
        .options(
            selectinload(Project.source_documents),
            selectinload(Project.revisions),
            selectinload(Project.processing_runs),
            selectinload(Project.active_revision),
        )
        .order_by(Project.created_at.desc())
    )
    return list(session.scalars(statement))


def get_project(session: Session, project_id: UUID) -> Project | None:
    statement = (
        select(Project)
        .options(
            selectinload(Project.source_documents),
            selectinload(Project.revisions),
            selectinload(Project.processing_runs),
            selectinload(Project.active_revision),
        )
        .execution_options(populate_existing=True)
        .where(Project.id == project_id)
    )
    return session.scalar(statement)


def get_project_for_update(session: Session, project_id: UUID) -> Project | None:
    statement = (
        select(Project)
        .options(
            selectinload(Project.source_documents),
            selectinload(Project.revisions),
            selectinload(Project.processing_runs),
            selectinload(Project.active_revision),
        )
        .execution_options(populate_existing=True)
        .where(Project.id == project_id)
    )
    return session.scalar(statement)


def latest_revision_number(session: Session, project_id: UUID) -> int:
    statement = select(func.max(ProjectRevision.revision_number)).where(
        ProjectRevision.project_id == project_id
    )
    return session.scalar(statement) or 0
