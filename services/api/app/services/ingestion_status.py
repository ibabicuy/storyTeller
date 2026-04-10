from __future__ import annotations

from app.db.models import ProcessingRun, Project
from app.schemas.projects import ProcessingRunResponse, ProcessingStatusResponse


def _serialize_timestamp(value) -> str | None:
    return value.isoformat() if value is not None else None


def build_processing_run(run: ProcessingRun) -> ProcessingRunResponse:
    return ProcessingRunResponse(
        runId=str(run.id),
        runKind=run.run_kind,
        stage=run.stage,
        sourceKind=run.source_kind,
        startedAt=_serialize_timestamp(run.started_at),
        completedAt=_serialize_timestamp(run.completed_at),
        failedAt=_serialize_timestamp(run.failed_at),
        errorSummary=run.error_summary,
        updatedAt=_serialize_timestamp(run.updated_at),
    )


def build_processing_status(project: Project) -> ProcessingStatusResponse:
    ordered_runs = sorted(
        project.processing_runs,
        key=lambda run: (
            run.created_at,
            run.updated_at,
            str(run.id),
        ),
        reverse=True,
    )
    current_run = ordered_runs[0] if ordered_runs else None
    last_successful_run = next((run for run in ordered_runs if run.stage == "completed"), None)
    active_revision = project.active_revision.revision_number if project.active_revision else 0
    return ProcessingStatusResponse(
        projectId=str(project.id),
        activeRevision=active_revision,
        currentRun=build_processing_run(current_run) if current_run else None,
        runHistory=[build_processing_run(run) for run in ordered_runs],
        lastSuccessfulRun=build_processing_run(last_successful_run) if last_successful_run else None,
    )
