from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import ProcessingRun, ProjectRevision, SourceDocument
from app.repositories.processing_runs import complete_run, fail_run, mark_run_stage
from app.services.normalization.base import (
    NormalizationAdapter,
    NormalizationError,
    NormalizedDocument,
)
from app.services.normalization.docling_adapter import DoclingNormalizationAdapter
from app.services.normalization.epub_adapter import EpubNormalizationAdapter
from app.services.normalization.text_adapter import TextNormalizationAdapter


@dataclass(slots=True)
class IngestionPipelineResult:
    run_id: UUID
    stage: str
    adapter_name: str | None = None
    error_summary: str | None = None


def available_normalization_adapters() -> tuple[NormalizationAdapter, ...]:
    return (
        TextNormalizationAdapter(),
        DoclingNormalizationAdapter(),
        EpubNormalizationAdapter(),
    )


def select_normalization_adapter(source_document: SourceDocument) -> NormalizationAdapter:
    for adapter in available_normalization_adapters():
        if adapter.supports(source_document):
            return adapter

    suffix = Path(source_document.original_filename or "").suffix.lower()
    raise NormalizationError(
        f"Normalization failed because {suffix or 'that file type'} is not supported yet."
    )


def execute_processing_run(session: Session, run: ProcessingRun) -> IngestionPipelineResult:
    source_document = run.project.source_documents[0]
    adapter = select_normalization_adapter(source_document)

    try:
        normalized = adapter.normalize(source_document)
        source_document.story_text = normalized.text
        mark_run_stage(session, run.id, "extracting")
        revision = _create_processing_revision(
            session,
            project_id=run.project_id,
            run_kind=run.run_kind,
            media_type=normalized.media_type,
        )
        complete_run(session, run.id, active_revision=revision)
        return IngestionPipelineResult(run_id=run.id, stage="completed", adapter_name=adapter.name)
    except NormalizationError as exc:
        fail_run(session, run.id, error_summary=exc.summary, error_detail=exc.detail)
        return IngestionPipelineResult(
            run_id=run.id,
            stage="failed",
            adapter_name=adapter.name,
            error_summary=exc.summary,
        )
    except Exception as exc:
        summary = "Processing failed while normalizing the source document."
        fail_run(session, run.id, error_summary=summary, error_detail=str(exc))
        return IngestionPipelineResult(
            run_id=run.id,
            stage="failed",
            adapter_name=adapter.name,
            error_summary=summary,
        )


def _create_processing_revision(
    session: Session,
    *,
    project_id,
    run_kind: str,
    media_type: str,
) -> ProjectRevision:
    next_revision_number = (
        session.scalar(
            select(func.max(ProjectRevision.revision_number)).where(
                ProjectRevision.project_id == project_id
            )
        )
        or 0
    ) + 1
    revision = ProjectRevision(
        project_id=project_id,
        revision_number=next_revision_number,
        change_summary=f"{run_kind.capitalize()} ingestion completed ({media_type})",
    )
    session.add(revision)
    session.commit()
    session.refresh(revision)
    return revision
