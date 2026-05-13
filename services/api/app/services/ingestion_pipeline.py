from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import ProcessingRun, ProjectRevision, SourceDocument
from app.repositories.processing_runs import complete_run, fail_run, mark_run_stage
from app.services.extraction.base import ExtractionError
from app.services.arc_extraction import extract_and_persist_arcs
from app.services.extraction.persistence import persist_extraction_result
from app.services.extraction.service import extract_narrative_records
from app.services.indexing.base import EmbeddingError
from app.services.indexing.config import load_embedding_config
from app.services.indexing.service import (
    drop_revision_index,
    index_story,
    retrieve_context_for_extraction,
)
from app.services.normalization.base import (
    NormalizationAdapter,
    NormalizationError,
    NormalizedDocument,
)
from app.services.normalization.docling_adapter import DoclingNormalizationAdapter
from app.services.normalization.epub_adapter import EpubNormalizationAdapter
from app.services.normalization.text_adapter import TextNormalizationAdapter

logger = logging.getLogger(__name__)


class IndexingError(RuntimeError):
    """Raised when indexing cannot proceed due to a configuration conflict (D-10)."""

    pass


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

        # --- D-10: Cross-revision provider mismatch guard ---
        # Check BEFORE creating a new revision or marking indexing stage.
        # If the project has an active revision that was indexed with a different
        # provider/dimensions, hard-fail now with a clear error message.
        embedding_config = load_embedding_config()
        db_url = os.environ.get("STORYTELLER_DATABASE_URL", "")

        if run.project.active_revision_id is not None:
            prior_revision = session.get(
                ProjectRevision,
                run.project.active_revision_id,
            )
            if (
                prior_revision is not None
                and prior_revision.embedding_provider is not None
                and (
                    prior_revision.embedding_provider != embedding_config.provider
                    or prior_revision.embedding_dimensions != embedding_config.dimensions
                )
            ):
                raise IndexingError(
                    f"Cannot re-index: embedding provider changed from "
                    f"{prior_revision.embedding_provider} "
                    f"(dims={prior_revision.embedding_dimensions}) to "
                    f"{embedding_config.provider} "
                    f"(dims={embedding_config.dimensions}). "
                    f"Clear the project index first."
                )

        # --- Stage: indexing (D-15) ---
        mark_run_stage(session, run.id, "indexing")
        revision = _create_processing_revision(
            session,
            project_id=run.project_id,
            run_kind=run.run_kind,
            media_type=normalized.media_type,
        )

        index_available = False
        retrieved_context: dict[str, list[str]] = {}

        if db_url:
            try:
                index_story(
                    story_text=normalized.text,
                    revision_id=str(revision.id),
                    config=embedding_config,
                    db_url=db_url,
                    revision=revision,  # D-10: update embedding_provider/dimensions on success
                )
                index_available = True
                retrieved_context = retrieve_context_for_extraction(
                    revision_id=str(revision.id),
                    config=embedding_config,
                    db_url=db_url,
                )
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "Indexing failed for revision %s; falling back to full-text extraction. Error: %s",
                    revision.id,
                    exc,
                )
                index_available = False

        # --- Stage: extracting (D-15) ---
        mark_run_stage(session, run.id, "extracting")

        if index_available:
            # Use retrieved chunks as context per record type (D-15)
            # Concatenate all three context windows into a single focused prompt
            char_chunks = "\n\n".join(retrieved_context.get("character", []))
            event_chunks = "\n\n".join(retrieved_context.get("event", []))
            loc_chunks = "\n\n".join(retrieved_context.get("location_organization", []))
            focused_text = "\n\n---\n\n".join(
                filter(None, [char_chunks, event_chunks, loc_chunks])
            ) or normalized.text
        else:
            focused_text = normalized.text  # fallback (D-16)

        extraction = extract_narrative_records(story_text=focused_text)
        persist_extraction_result(
            session,
            project_id=run.project_id,
            project_revision_id=revision.id,
            source_document_id=source_document.id,
            extraction=extraction,
        )

        # --- Arc extraction step (non-fatal) ---
        try:
            extract_and_persist_arcs(
                session,
                project_id=run.project_id,
                revision_id=revision.id,
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Arc extraction failed for project %s revision %s: %s",
                run.project_id,
                revision.id,
                exc,
            )

        # Drop old revision index before promoting new one (INDEX-03)
        old_revision_id = (
            str(run.project.active_revision_id)
            if run.project.active_revision_id
            else None
        )

        complete_run(session, run.id, active_revision=revision)

        if old_revision_id and old_revision_id != str(revision.id) and db_url:
            try:
                drop_revision_index(db_url=db_url, revision_id=old_revision_id)
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "Failed to drop old revision index for revision %s: %s",
                    old_revision_id,
                    exc,
                )

        return IngestionPipelineResult(
            run_id=run.id, stage="completed", adapter_name=adapter.name
        )

    except IndexingError as exc:
        fail_run(session, run.id, error_summary=str(exc), error_detail=str(exc))
        return IngestionPipelineResult(
            run_id=run.id, stage="failed", adapter_name=adapter.name, error_summary=str(exc)
        )
    except NormalizationError as exc:
        fail_run(session, run.id, error_summary=exc.summary, error_detail=exc.detail)
        return IngestionPipelineResult(
            run_id=run.id,
            stage="failed",
            adapter_name=adapter.name,
            error_summary=exc.summary,
        )
    except ExtractionError as exc:
        fail_run(session, run.id, error_summary=str(exc), error_detail=str(exc))
        return IngestionPipelineResult(
            run_id=run.id,
            stage="failed",
            adapter_name=adapter.name,
            error_summary=str(exc),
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
