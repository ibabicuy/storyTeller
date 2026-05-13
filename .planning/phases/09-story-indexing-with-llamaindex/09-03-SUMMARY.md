---
phase: 09-story-indexing-with-llamaindex
plan: 03
subsystem: backend-api
tags: [fastapi, retrieval, llamaindex, pgvector, index-02, dos-mitigation]
dependency_graph:
  requires:
    - 09-02 (indexing service.py, chunker.py, EmbeddingConfig, EmbeddingProvider)
    - 09-01 (EmbeddingConfig layer, LlamaIndex dependencies)
  provides:
    - retrieval.py: POST /api/projects/{project_id}/retrieval/search endpoint
    - main.py: retrieval_router registered
    - test_retrieval.py: both INDEX-02 endpoint tests passing
  affects:
    - services/api/app/api/retrieval.py
    - services/api/app/main.py
    - services/api/tests/api/test_retrieval.py
tech_stack:
  added: []
  patterns:
    - get_session() generator wrapper in retrieval.py (mirrors projects.py pattern)
    - dependency_overrides[get_session] for test isolation (no real DB/Ollama)
    - top_k clamped via Pydantic field_validator (not 422 — silent clamp to MAX_TOP_K=50)
    - 404 returned for both missing project and missing index (T-09-03-03: info disclosure)
key_files:
  created:
    - services/api/app/api/retrieval.py
  modified:
    - services/api/app/main.py
    - services/api/tests/api/test_retrieval.py
decisions:
  - get_session() generator defined locally in retrieval.py (same pattern as projects.py) rather than importing get_db_session directly, ensuring proper session lifecycle and testable dependency overrides
  - dependency_overrides[get_session] used in tests (not get_db_session) because endpoint depends on the generator wrapper
metrics:
  duration: "~15 minutes"
  completed: "2026-04-20"
  tasks_completed: 3
  files_created: 1
  files_modified: 2
---

# Phase 9 Plan 03: Retrieval HTTP Endpoint Summary

**One-liner:** FastAPI retrieval endpoint POST /api/projects/{project_id}/retrieval/search with top_k clamp DoS mitigation, 404 info-disclosure hardening, LlamaIndex PGVectorStore retrieval, and mocked INDEX-02 test coverage.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create retrieval.py FastAPI router | 567585d | services/api/app/api/retrieval.py |
| 2 | Register retrieval router in app/main.py | e4369a9 | services/api/app/main.py |
| 3 | Fill Wave 0 retrieval test stubs | 557d950 | services/api/tests/api/test_retrieval.py, services/api/app/api/retrieval.py |

## What Was Built

### Task 1: retrieval.py FastAPI router

Created `services/api/app/api/retrieval.py`:
- `RetrievalSearchRequest`: query `max_length=1000` (T-09-03-01 DoS), `top_k` clamped to `MAX_TOP_K=50` via `clamp_top_k` validator (T-09-03-02 DoS)
- `ChunkResult`: text, score, chunk_index, char_offset_start, char_offset_end, section_label
- `RetrievalSearchResponse`: `{"results": [ChunkResult]}`
- `get_session()` generator wrapper mirrors projects.py pattern (correct session lifecycle)
- `search_story()` endpoint: 404 for missing project, 404 for missing `active_revision_id`, 503 for `EmbeddingError`, 500 for unexpected exceptions
- LlamaIndex retrieval stack: `PGVectorStore.from_params` → `VectorStoreIndex.from_vector_store` → `as_retriever(similarity_top_k=body.top_k)` → `retrieve(body.query)`

### Task 2: main.py router registration

Added to `services/api/app/main.py`:
- `from app.api.retrieval import router as retrieval_router`
- `app.include_router(retrieval_router)`

### Task 3: Real test assertions

Replaced both Wave 0 `pytest.skip()` stubs in `test_retrieval.py` with real tests:
- `test_search_endpoint_returns_results`: overrides `get_session`, patches `PGVectorStore.from_params` and `VectorStoreIndex.from_vector_store`, patches `STORYTELLER_DATABASE_URL` env var, verifies 200 response with 2-result body and correct text/score values
- `test_search_endpoint_no_index_returns_404`: overrides `get_session` to return project with `active_revision_id=None`, verifies 404 with "No active revision" detail

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed session dependency to use generator wrapper**
- **Found during:** Task 3
- **Issue:** Initial implementation of `retrieval.py` used `Depends(get_db_session)` directly, but `get_db_session` returns a Session without yielding. FastAPI requires a generator for dependency injection with proper teardown. Additionally, `dependency_overrides` in tests must key on the exact callable used in `Depends()`.
- **Fix:** Added `get_session()` generator wrapper in retrieval.py (identical pattern to `projects.py`), updated `Depends(get_session)`, and tests override `get_session` (not `get_db_session`)
- **Files modified:** services/api/app/api/retrieval.py
- **Commit:** 557d950

## Known Stubs

None — all Wave 0 retrieval stubs have been replaced with real assertions.

## Threat Flags

None — endpoint surface was planned in the threat model (T-09-03-01 through T-09-03-04). All mitigations applied (max_length=1000, top_k clamp, 404 info-disclosure). T-09-03-04 (ownership auth) accepted per plan — no new unplanned surface.

## Self-Check: PASSED

Files verified:
- services/api/app/api/retrieval.py — FOUND
- services/api/app/main.py — FOUND (retrieval_router imported and registered)
- services/api/tests/api/test_retrieval.py — FOUND (2 real tests, both PASSED)

Commits verified:
- 567585d (Task 1: retrieval.py)
- e4369a9 (Task 2: main.py)
- 557d950 (Task 3: test stubs filled)

Test results:
- `pytest tests/api/test_retrieval.py -v` → 2 PASSED
- Full suite: 5 pre-existing curation failures (unrelated to this plan), 56 tests passing
