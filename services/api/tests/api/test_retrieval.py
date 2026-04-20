"""Tests for POST /api/projects/{project_id}/retrieval/search (INDEX-02)."""
from __future__ import annotations

from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest


def _make_node_score(text: str, score: float = 0.85, chunk_index: int = 0):
    """Build a fake NodeWithScore for mock retriever return values."""
    node = MagicMock()
    node.text = text
    node.metadata = {
        "chunk_index": chunk_index,
        "char_offset_start": 0,
        "char_offset_end": len(text),
        "section_label": None,
    }
    ns = MagicMock()
    ns.node = node
    ns.score = score
    return ns


def test_search_endpoint_returns_results(api_client):
    """POST /api/projects/{id}/retrieval/search returns 200 with results list."""
    from app.main import app
    from app.api.retrieval import get_session

    fake_project = MagicMock()
    fake_project.active_revision_id = uuid4()
    mock_session = MagicMock()
    mock_session.get.return_value = fake_project

    def override_session():
        yield mock_session

    with (
        patch("app.api.retrieval.PGVectorStore.from_params") as mock_store,
        patch("app.api.retrieval.VectorStoreIndex.from_vector_store") as mock_idx,
        patch.dict("os.environ", {"STORYTELLER_DATABASE_URL": "postgresql://test/db"}),
    ):
        mock_store.return_value = MagicMock()
        mock_retriever = MagicMock()
        mock_retriever.retrieve.return_value = [
            _make_node_score("Frodo was a hobbit.", 0.9, 0),
            _make_node_score("He lived in the Shire.", 0.8, 1),
        ]
        mock_idx.return_value.as_retriever.return_value = mock_retriever

        app.dependency_overrides[get_session] = override_session
        try:
            response = api_client.post(
                f"/api/projects/{uuid4()}/retrieval/search",
                json={"query": "Who is Frodo?", "top_k": 2},
            )
        finally:
            app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert "results" in body
    assert len(body["results"]) == 2
    assert body["results"][0]["text"] == "Frodo was a hobbit."
    assert body["results"][0]["score"] == pytest.approx(0.9)


def test_search_endpoint_no_index_returns_404(api_client):
    """POST /api/projects/{id}/retrieval/search returns 404 when no active revision."""
    from app.main import app
    from app.api.retrieval import get_session

    fake_project = MagicMock()
    fake_project.active_revision_id = None  # No active revision
    mock_session = MagicMock()
    mock_session.get.return_value = fake_project

    def override_session():
        yield mock_session

    app.dependency_overrides[get_session] = override_session
    try:
        response = api_client.post(
            f"/api/projects/{uuid4()}/retrieval/search",
            json={"query": "Who is Frodo?"},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 404
    assert "No active revision" in response.json()["detail"]
