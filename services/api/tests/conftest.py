from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


def _load_api_app() -> FastAPI:
    try:
        from app.main import app
    except ModuleNotFoundError as exc:
        pytest.fail(
            "Expected FastAPI app at services/api/app/main.py exposing `app` for Phase 1 project flows."
        )
    except ImportError as exc:
        pytest.fail(f"FastAPI app import failed: {exc}")

    return app


@pytest.fixture()
def api_client() -> Iterator[TestClient]:
    app = _load_api_app()

    with TestClient(app) as client:
        yield client
