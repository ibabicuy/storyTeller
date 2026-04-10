from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.models import ProcessingRun, Project, ProjectRevision, utc_now


def enqueue_processing_run(
    session: Session,
    *,
    project: Project,
    run_kind: str,
) -> ProcessingRun:
    source_document = project.source_documents[0]
    run = ProcessingRun(
        project_id=project.id,
        run_kind=run_kind,
        stage="queued",
        source_kind=source_document.source_kind,
    )
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


def claim_next_queued_run(session: Session) -> ProcessingRun | None:
    statement = (
        select(ProcessingRun)
        .where(ProcessingRun.stage == "queued")
        .order_by(ProcessingRun.created_at.asc())
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    run = session.scalar(statement)
    if run is None:
        return None

    run.stage = "normalizing"
    run.started_at = utc_now()
    session.commit()
    session.refresh(run)
    return run


def mark_run_stage(session: Session, run_id: UUID, stage: str) -> ProcessingRun | None:
    run = session.get(ProcessingRun, run_id)
    if run is None:
        return None

    run.stage = stage
    if stage == "normalizing" and run.started_at is None:
        run.started_at = utc_now()
    if stage not in {"failed", "completed"}:
        run.failed_at = None
        run.completed_at = None
    session.commit()
    session.refresh(run)
    return run


def fail_run(
    session: Session,
    run_id: UUID,
    *,
    error_summary: str,
    error_detail: str | None = None,
) -> ProcessingRun | None:
    run = session.get(ProcessingRun, run_id)
    if run is None:
        return None

    run.stage = "failed"
    run.failed_at = utc_now()
    run.error_summary = error_summary
    run.error_detail = error_detail
    session.commit()
    session.refresh(run)
    return run


def complete_run(
    session: Session,
    run_id: UUID,
    *,
    active_revision: ProjectRevision | None = None,
) -> ProcessingRun | None:
    run = session.get(ProcessingRun, run_id)
    if run is None:
        return None

    run.stage = "completed"
    run.completed_at = utc_now()
    run.error_summary = None
    run.error_detail = None
    if active_revision is not None:
        run.project.active_revision_id = active_revision.id
    session.commit()
    session.refresh(run)
    return run


def get_current_run(session: Session, project_id: UUID) -> ProcessingRun | None:
    statement = (
        select(ProcessingRun)
        .where(ProcessingRun.project_id == project_id)
        .order_by(ProcessingRun.created_at.desc())
        .limit(1)
    )
    return session.scalar(statement)


def list_project_runs(session: Session, project_id: UUID) -> list[ProcessingRun]:
    statement = (
        select(ProcessingRun)
        .where(ProcessingRun.project_id == project_id)
        .order_by(ProcessingRun.created_at.desc())
    )
    return list(session.scalars(statement))


def get_project_with_runs(session: Session, project_id: UUID) -> Project | None:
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
