from __future__ import annotations

from io import BytesIO
from uuid import UUID
from zipfile import ZipFile

import pytest

from app.db.models import NarrativeRecord, ProcessingRun, Project, SourceDocument
from app.db.session import get_db_session, reset_all_tables
from app.repositories.processing_runs import claim_next_queued_run, enqueue_processing_run
from app.repositories.projects import CreateProjectInput, create_project
from app.services.extraction.base import ExtractionError
from app.services.extraction.types import ExtractionEnvelope
from app.services.ingestion_pipeline import execute_processing_run, select_normalization_adapter
from app.storage.uploads import store_upload


def _create_uploaded_project(*, filename: str, mime_type: str, data: bytes) -> tuple[str, UUID]:
    session = get_db_session()
    try:
        upload = store_upload(filename=filename, content_type=mime_type, data=data)
        project = create_project(
            session,
            CreateProjectInput(
                title=filename,
                description="Upload",
                source_kind="uploaded_file",
                upload=upload,
            ),
        )
        run = enqueue_processing_run(session, project=project, run_kind="initial")
        return str(project.id), run.id
    finally:
        session.close()


def setup_function() -> None:
    reset_all_tables()


def test_pdf_and_docx_sources_route_through_docling_adapter() -> None:
    _, pdf_run_id = _create_uploaded_project(
        filename="story.pdf",
        mime_type="application/pdf",
        data=b"%PDF-1.7 Example story text",
    )

    docx_buffer = BytesIO()
    with ZipFile(docx_buffer, "w") as archive:
        archive.writestr(
            "word/document.xml",
            "<w:document><w:body>The Left Hand of Darkness</w:body></w:document>",
        )
    _, docx_run_id = _create_uploaded_project(
        filename="story.docx",
        mime_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        data=docx_buffer.getvalue(),
    )

    session = get_db_session()
    try:
        pdf_run = session.get(ProcessingRun, pdf_run_id)
        docx_run = session.get(ProcessingRun, docx_run_id)
        assert select_normalization_adapter(pdf_run.project.source_documents[0]).name == "docling"
        assert select_normalization_adapter(docx_run.project.source_documents[0]).name == "docling"
    finally:
        session.close()


def test_epub_sources_route_through_epub_adapter() -> None:
    epub_buffer = BytesIO()
    with ZipFile(epub_buffer, "w") as archive:
        archive.writestr("OEBPS/chapter1.xhtml", "<html><body>Piranesi walks the House.</body></html>")

    _, run_id = _create_uploaded_project(
        filename="story.epub",
        mime_type="application/epub+zip",
        data=epub_buffer.getvalue(),
    )

    session = get_db_session()
    try:
        run = session.get(ProcessingRun, run_id)
        assert select_normalization_adapter(run.project.source_documents[0]).name == "epub"
    finally:
        session.close()


def test_txt_uploads_and_pasted_text_route_through_text_adapter() -> None:
    _, uploaded_run_id = _create_uploaded_project(
        filename="story.txt",
        mime_type="text/plain",
        data=b"Simple text upload.",
    )

    session = get_db_session()
    try:
        pasted_project = create_project(
            session,
            CreateProjectInput(
                title="Pasted",
                description="Text",
                source_kind="pasted_text",
                story_text="There was a wall.",
            ),
        )
        pasted_run = enqueue_processing_run(session, project=pasted_project, run_kind="initial")
        uploaded_run = session.get(ProcessingRun, uploaded_run_id)
        assert select_normalization_adapter(uploaded_run.project.source_documents[0]).name == "text"
        assert select_normalization_adapter(pasted_run.project.source_documents[0]).name == "text"
    finally:
        session.close()


def test_malformed_inputs_fail_with_safe_summary() -> None:
    _, run_id = _create_uploaded_project(
        filename="story.epub",
        mime_type="application/epub+zip",
        data=b"not a real epub archive",
    )

    session = get_db_session()
    try:
        run = claim_next_queued_run(session)
        assert run is not None
        result = execute_processing_run(session, run)
        failed_run = session.get(ProcessingRun, run_id)
        assert result.stage == "failed"
        assert failed_run.stage == "failed"
        assert failed_run.error_summary
        assert "Traceback" not in failed_run.error_summary
    finally:
        session.close()


def test_worker_execution_completes_runs_and_updates_story_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    project_id, _ = _create_uploaded_project(
        filename="story.txt",
        mime_type="text/plain",
        data=b"A wizard was never late.",
    )

    monkeypatch.setattr(
        "app.services.ingestion_pipeline.extract_narrative_records",
        lambda **_: ExtractionEnvelope.model_validate({"records": []}),
    )

    session = get_db_session()
    try:
        run = claim_next_queued_run(session)
        assert run is not None
        result = execute_processing_run(session, run)
        project = session.get(Project, UUID(project_id))
        source_document = session.query(SourceDocument).filter_by(project_id=project.id).one()
        assert result.stage == "completed"
        assert source_document.story_text == "A wizard was never late."
        assert project.active_revision.revision_number == 2
    finally:
        session.close()


def test_worker_execution_persists_extracted_records_for_new_revision(monkeypatch: pytest.MonkeyPatch) -> None:
    project_id, _ = _create_uploaded_project(
        filename="story.txt",
        mime_type="text/plain",
        data=b"Ged met Ogion in Re Albi.",
    )

    def fake_extract(*, story_text: str, provider=None, config=None) -> ExtractionEnvelope:
        del provider, config
        assert "Ged" in story_text
        return ExtractionEnvelope.model_validate(
            {
                "records": [
                    {
                        "record_type": "character",
                        "canonical_name": "Ged",
                        "summary": "A young wizard.",
                        "attributes": {"roles": ["wizard"]},
                        "evidence": [{"excerpt_text": "Ged", "relationship_type": "supports"}],
                    },
                    {
                        "record_type": "location",
                        "canonical_name": "Re Albi",
                        "summary": "Ogion's home.",
                        "attributes": {"region": "Gont"},
                        "evidence": [{"excerpt_text": "Re Albi", "relationship_type": "supports"}],
                    },
                ]
            }
        )

    monkeypatch.setattr(
        "app.services.ingestion_pipeline.extract_narrative_records",
        fake_extract,
    )

    session = get_db_session()
    try:
        run = claim_next_queued_run(session)
        assert run is not None
        result = execute_processing_run(session, run)
        project = session.get(Project, UUID(project_id))
        records = (
            session.query(NarrativeRecord)
            .filter_by(project_id=project.id, project_revision_id=project.active_revision_id)
            .order_by(NarrativeRecord.canonical_name.asc())
            .all()
        )
        assert result.stage == "completed"
        assert [record.canonical_name for record in records] == ["Ged", "Re Albi"]
        assert project.active_revision.revision_number == 2
    finally:
        session.close()


def test_extraction_failures_leave_last_successful_revision_active(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    project_id, _ = _create_uploaded_project(
        filename="story.txt",
        mime_type="text/plain",
        data=b"Arren crossed the dark land.",
    )

    session = get_db_session()
    try:
        first_run = claim_next_queued_run(session)
        assert first_run is not None
        monkeypatch.setattr(
            "app.services.ingestion_pipeline.extract_narrative_records",
            lambda **_: ExtractionEnvelope.model_validate({"records": []}),
        )
        execute_processing_run(session, first_run)
        project = session.get(Project, UUID(project_id))
        initial_active_revision_id = project.active_revision_id
        rerun = enqueue_processing_run(session, project=project, run_kind="rerun")
    finally:
        session.close()

    def raise_extraction_error(*, story_text: str, provider=None, config=None) -> ExtractionEnvelope:
        del story_text, provider, config
        raise ExtractionError("Extraction failed while generating reviewable narrative records.")

    monkeypatch.setattr(
        "app.services.ingestion_pipeline.extract_narrative_records",
        raise_extraction_error,
    )

    session = get_db_session()
    try:
        run = session.get(ProcessingRun, rerun.id)
        result = execute_processing_run(session, run)
        project = session.get(Project, UUID(project_id))
        failed_run = session.get(ProcessingRun, rerun.id)
        assert result.stage == "failed"
        assert failed_run.stage == "failed"
        assert failed_run.error_summary == "Extraction failed while generating reviewable narrative records."
        assert project.active_revision_id == initial_active_revision_id
        assert project.active_revision.revision_number == 2
    finally:
        session.close()
