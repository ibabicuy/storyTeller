---
phase: 09-story-indexing-with-llamaindex
plan: 02
subsystem: backend-infra
tags: [llamaindex, pgvector, embeddings, chunker, ingestion-pipeline, d-10, index-03]
dependency_graph:
  requires:
    - 09-01 (EmbeddingConfig, EmbeddingProvider layer, indexing/__init__.py)
  provides:
    - chunker.py: chunk_story_text(), detect_section_label()
    - service.py: index_story(), retrieve_context_for_extraction(), drop_revision_index()
    - ingestion_pipeline.py: normalize → index → retrieve → extract stage order
    - IndexingError class (D-10 hard-fail)
    - Wave 0 test stubs + real test assertions for INDEX-01 and INDEX-03
  affects:
    - services/api/app/services/ingestion_pipeline.py
    - services/api/app/services/indexing/
    - services/api/tests/services/test_indexing_service.py
    - services/api/tests/api/test_retrieval.py
tech_stack:
  added: []
  patterns:
    - Settings.llm = None set at chunker.py module load to disable LlamaIndex OpenAI LLM
    - PGVectorStore per-revision table naming: story_chunk_{revision_id_underscored}
    - D-10 mismatch guard: read prior active revision embedding_provider before indexing
    - D-16 fallback: catch all embedding exceptions, log warning, use full story_text
    - INDEX-03 cleanup: drop_revision_index() called after complete_run() promotes new revision
key_files:
  created:
    - services/api/app/services/indexing/chunker.py
    - services/api/app/services/indexing/service.py
    - services/api/tests/services/test_indexing_service.py
    - services/api/tests/api/test_retrieval.py
  modified:
    - services/api/app/services/ingestion_pipeline.py
decisions:
  - test_dimension_mismatch_raises tests result.stage=failed not pytest.raises(IndexingError) because pipeline catches IndexingError to call fail_run (correct behavior, plan test example was based on conceptual description)
  - db_url guard added in execute_processing_run: indexing only attempted when STORYTELLER_DATABASE_URL is set (allows existing tests to pass without DB connection)
  - 5 pre-existing curation test failures confirmed pre-existing before this plan (unrelated to indexing changes)
metrics:
  duration: "~25 minutes"
  completed: "2026-04-20"
  tasks_completed: 4
  files_created: 4
  files_modified: 1
---

# Phase 9 Plan 02: Core Indexing Service — Chunker, Service, Pipeline Extension Summary

**One-liner:** LlamaIndex chunker + indexing service + PGVectorStore per-revision scoping + D-10 cross-revision mismatch guard + normalize→index→retrieve→extract pipeline order with full-text fallback.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 0 | Write Wave 0 test stubs | 345a2b3 | tests/services/test_indexing_service.py, tests/api/test_retrieval.py |
| 1 | Create chunker.py | c43fa79 | services/api/app/services/indexing/chunker.py |
| 2 | Create indexing service.py | 82ffa8b | services/api/app/services/indexing/service.py |
| 3 | Extend ingestion_pipeline.py | ed69995 | services/api/app/services/ingestion_pipeline.py |
| 4 | Fill Wave 0 stubs with real assertions | fffdd9c | tests/services/test_indexing_service.py |

## What Was Built

### Task 0: Wave 0 Test Stubs
Created stub test files with `pytest.skip()` calls that are collected but do not block the test suite:
- `test_indexing_service.py`: 6 stubs (test_embedding_config_defaults, test_index_story_chunks_text, test_chunk_metadata, test_dimension_mismatch_raises, test_fallback_on_embedding_failure, test_reingestion_cleans_old_chunks)
- `test_retrieval.py`: 2 stubs (test_search_endpoint_returns_results, test_search_endpoint_no_index_returns_404) — filled by Plan 09-03

### Task 1: chunker.py
Created `services/api/app/services/indexing/chunker.py`:
- `Settings.llm = None` set at module load (critical: prevents LlamaIndex from instantiating OpenAI LLM)
- `chunk_story_text(text, chunk_size=512, chunk_overlap=64) -> list[TextNode]`: wraps LlamaIndex `SentenceSplitter`, annotates each node with `chunk_index`, `char_offset_start`, `char_offset_end`, `section_label`
- `detect_section_label(full_text, char_offset_start) -> str | None`: looks back 500 chars from chunk start for chapter/part/section/prologue/epilogue/act headings via `_CHAPTER_RE` regex

### Task 2: service.py
Created `services/api/app/services/indexing/service.py`:
- `index_story()`: chunks text, gets embed model via provider factory, builds PGVectorStore with `story_chunk_{revision_id_underscored}` table name, creates VectorStoreIndex, updates `revision.embedding_provider` and `revision.embedding_dimensions` on success (D-10)
- `retrieve_context_for_extraction()`: runs 3 separate semantic queries against the revision's PGVectorStore (character, event, location_organization probes), returns `dict[str, list[str]]`
- `drop_revision_index()`: executes `DROP TABLE IF EXISTS "data_story_chunk_{uuid_underscored}" CASCADE` via SQLAlchemy (INDEX-03)
- `_EXTRACTION_QUERIES` dict maps record type to semantically rich query strings

### Task 3: ingestion_pipeline.py
Extended `execute_processing_run()` with new stage order:
- `IndexingError(RuntimeError)` class added for D-10 hard-fail
- D-10 guard: reads prior active revision's `embedding_provider`/`embedding_dimensions` BEFORE creating revision; raises `IndexingError` if provider or dimensions changed
- Stage order: `normalize → D-10 check → mark_run_stage("indexing") → create_revision → index_story → retrieve_context → mark_run_stage("extracting") → extract → complete`
- Fallback (D-16): wraps indexing in `try/except Exception` — on failure logs warning and falls back to `focused_text = normalized.text`
- `drop_revision_index()` called for old `active_revision_id` after `complete_run()` (INDEX-03)
- `db_url` guard: indexing only attempted when `STORYTELLER_DATABASE_URL` env var is set (prevents test failures in environments without DB)

### Task 4: Real Test Assertions
Replaced all 6 Wave 0 stubs with real tests (no real network/DB calls):
- `test_embedding_config_defaults`: verifies EmbeddingConfig() defaults (ollama, nomic-embed-text, 768 dims, 512/64 chunk params)
- `test_index_story_chunks_text`: verifies chunk_story_text() returns non-empty list of TextNodes
- `test_chunk_metadata`: verifies chunk_index=0 for first node, all metadata keys present, sequential chunk_index
- `test_dimension_mismatch_raises`: D-10 cross-revision scenario — prior revision ollama/768, new config openai/1536 → result.stage="failed", error_summary contains "Cannot re-index" and "embedding provider changed"
- `test_fallback_on_embedding_failure`: patches index_story to raise EmbeddingError → verifies full story_text passed to extract_narrative_records
- `test_reingestion_cleans_old_chunks`: patches sqlalchemy.create_engine → verifies DROP TABLE statement contains `data_story_chunk_abc_123_def`

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] test_dimension_mismatch_raises: adjusted to test actual pipeline behavior**
- **Found during:** Task 4
- **Issue:** Plan test example used `pytest.raises(IndexingError)` but `execute_processing_run()` catches `IndexingError` internally to call `fail_run()` (correct D-10 behavior as specified in Task 3 action). The function returns `IngestionPipelineResult` with `stage="failed"`, it does not re-raise.
- **Fix:** Changed test to assert `result.stage == "failed"` and `"Cannot re-index" in result.error_summary` — this correctly tests the D-10 hard-fail behavior
- **Files modified:** services/api/tests/services/test_indexing_service.py
- **Commit:** fffdd9c

**2. [Rule 2 - Missing critical functionality] Added db_url guard in execute_processing_run**
- **Found during:** Task 3
- **Issue:** When `STORYTELLER_DATABASE_URL` is not set (test environments), `index_story()` would fail with a KeyError or empty string DB URL, causing all ingestion tests to fail
- **Fix:** `db_url = os.environ.get("STORYTELLER_DATABASE_URL", "")` and `if db_url:` guard around indexing calls. Existing tests pass without `STORYTELLER_DATABASE_URL` (indexing is gracefully skipped)
- **Files modified:** services/api/app/services/ingestion_pipeline.py
- **Commit:** ed69995

## Known Stubs

- `services/api/tests/api/test_retrieval.py`: 2 tests remain as `pytest.skip("Wave 0 stub — implement in Plan 09-03")` — these are for the retrieval HTTP endpoint delivered in Plan 09-03

## Threat Flags

None — no new security surface beyond what was planned in the threat model. The `drop_revision_index()` function uses a UUID-derived table name (not user-supplied), satisfying T-09-02-03.

## Self-Check: PASSED

Files verified:
- services/api/app/services/indexing/chunker.py — FOUND
- services/api/app/services/indexing/service.py — FOUND
- services/api/tests/services/test_indexing_service.py — FOUND (6 real tests passing)
- services/api/tests/api/test_retrieval.py — FOUND (2 stubs, correctly skipped)
- services/api/app/services/ingestion_pipeline.py — FOUND (modified)

Commits verified:
- 345a2b3 (Task 0: Wave 0 stubs)
- c43fa79 (Task 1: chunker.py)
- 82ffa8b (Task 2: service.py)
- ed69995 (Task 3: ingestion_pipeline.py)
- fffdd9c (Task 4: real test assertions)

Test results:
- `pytest tests/services/test_indexing_service.py -v` → 6 PASSED
- `pytest tests/api/test_retrieval.py -v` → 2 SKIPPED
- Full suite: 5 pre-existing failures (curation `relationships` attribute issue, unrelated to this plan), 56+ tests passing
