"""Tests for indexing service: chunker, config, service, pipeline integration."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from app.services.indexing.chunker import chunk_story_text
from app.services.indexing.config import EmbeddingConfig


def test_embedding_config_defaults():
    """EmbeddingConfig should use ollama defaults when no args supplied."""
    config = EmbeddingConfig()
    assert config.provider == "ollama"
    assert config.model == "nomic-embed-text"
    assert config.base_url == "http://ollama:11434"
    assert config.dimensions == 768
    assert config.chunk_size == 512
    assert config.chunk_overlap == 64


def test_index_story_chunks_text():
    """chunk_story_text() should return at least one TextNode from story text."""
    nodes = chunk_story_text("The hobbit Frodo set out on a long journey. " * 20)
    assert len(nodes) > 0
    # All nodes should be TextNode objects with a text attribute
    for node in nodes:
        assert hasattr(node, "text")
        assert len(node.text) > 0


def test_chunk_metadata():
    """Each TextNode should have the required metadata keys with correct types."""
    nodes = chunk_story_text("Hello world. " * 100)
    assert len(nodes) > 0
    first = nodes[0]
    assert first.metadata["chunk_index"] == 0
    assert first.metadata["char_offset_start"] >= 0
    assert "char_offset_end" in first.metadata
    assert "section_label" in first.metadata
    # Verify chunk_index is sequential
    for i, node in enumerate(nodes):
        assert node.metadata["chunk_index"] == i


def test_dimension_mismatch_raises():
    """execute_processing_run() should hard-fail with IndexingError when provider/dimensions change (D-10).

    The pipeline catches IndexingError, calls fail_run(), and returns stage=failed.
    This verifies the cross-revision mismatch scenario prevents re-indexing.
    """
    from app.services.ingestion_pipeline import execute_processing_run

    # Arrange: prior revision was indexed with ollama/768
    prior_revision = MagicMock()
    prior_revision.embedding_provider = "ollama"
    prior_revision.embedding_dimensions = 768

    project = MagicMock()
    project.active_revision_id = "prior-revision-uuid"
    project.active_revision = prior_revision
    project.source_documents = [MagicMock()]

    run = MagicMock()
    run.project = project
    run.project_id = "test-project-id"

    session = MagicMock()
    session.get.return_value = prior_revision

    # Mock normalization to return something
    mock_normalized = MagicMock()
    mock_normalized.text = "Some story text"
    mock_normalized.media_type = "text/plain"

    # Mock the adapter
    mock_adapter = MagicMock()
    mock_adapter.normalize.return_value = mock_normalized
    mock_adapter.name = "text"

    # OpenAI config (provider=openai, dimensions=1536)
    openai_config = EmbeddingConfig(
        provider="openai",
        **{"allowPaidProvider": True},
    )

    with (
        patch("app.services.ingestion_pipeline.select_normalization_adapter", return_value=mock_adapter),
        patch("app.services.ingestion_pipeline.load_embedding_config", return_value=openai_config),
        patch.dict("os.environ", {"STORYTELLER_DATABASE_URL": "postgresql://test/test"}),
    ):
        result = execute_processing_run(session, run)

    # Hard-fail: the run is marked failed with the mismatch error message
    assert result.stage == "failed"
    assert "Cannot re-index" in (result.error_summary or "")
    assert "embedding provider changed" in (result.error_summary or "")


def test_fallback_on_embedding_failure():
    """When index_story() raises EmbeddingError, pipeline falls back to full-text extraction."""
    from app.services.extraction.types import ExtractionEnvelope
    from app.services.ingestion_pipeline import execute_processing_run
    from app.services.indexing.base import EmbeddingError

    mock_normalized = MagicMock()
    mock_normalized.text = "The wizard cast a spell."
    mock_normalized.media_type = "text/plain"

    mock_adapter = MagicMock()
    mock_adapter.normalize.return_value = mock_normalized
    mock_adapter.name = "text"

    project = MagicMock()
    project.active_revision_id = None
    project.source_documents = [MagicMock()]

    run = MagicMock()
    run.project = project
    run.project_id = "test-project-id"

    session = MagicMock()

    captured_story_text = []

    def fake_extract(*, story_text, provider=None, config=None):
        captured_story_text.append(story_text)
        return ExtractionEnvelope.model_validate({"records": []})

    with (
        patch("app.services.ingestion_pipeline.select_normalization_adapter", return_value=mock_adapter),
        patch("app.services.ingestion_pipeline.load_embedding_config", return_value=EmbeddingConfig()),
        patch.dict("os.environ", {"STORYTELLER_DATABASE_URL": "postgresql://test/test"}),
        patch("app.services.ingestion_pipeline.index_story", side_effect=EmbeddingError("connection refused")),
        patch("app.services.ingestion_pipeline.extract_narrative_records", side_effect=fake_extract),
        patch("app.services.ingestion_pipeline.persist_extraction_result"),
        patch("app.services.ingestion_pipeline.mark_run_stage"),
        patch("app.services.ingestion_pipeline._create_processing_revision"),
        patch("app.services.ingestion_pipeline.complete_run"),
    ):
        result = execute_processing_run(session, run)

    assert result.stage == "completed"
    assert len(captured_story_text) == 1
    # Fallback: full text passed, not empty chunks
    assert captured_story_text[0] == "The wizard cast a spell."


def test_reingestion_cleans_old_chunks():
    """drop_revision_index() should DROP the data_story_chunk_<revision_id_underscored> table."""
    from app.services.indexing.service import drop_revision_index

    executed_statements = []

    with patch("sqlalchemy.create_engine") as mock_create_engine:
        mock_engine = MagicMock()
        mock_create_engine.return_value = mock_engine

        mock_conn = MagicMock()
        mock_engine.connect.return_value.__enter__ = lambda s: mock_conn
        mock_engine.connect.return_value.__exit__ = MagicMock(return_value=False)

        mock_conn.execute.side_effect = lambda stmt: executed_statements.append(str(stmt))

        drop_revision_index(db_url="postgresql://localhost/test", revision_id="abc-123-def")

    assert len(executed_statements) == 1
    stmt_text = executed_statements[0]
    # Should reference the table with hyphens replaced by underscores
    assert "data_story_chunk_abc_123_def" in stmt_text
