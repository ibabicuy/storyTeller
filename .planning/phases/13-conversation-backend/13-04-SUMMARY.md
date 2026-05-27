---
phase: 13-conversation-backend
plan: "04"
subsystem: services/conversation
tags:
  - conversation
  - retrieval
  - boundary-enforcement
  - hybrid-search
  - vector-search
  - full-text-search
dependency_graph:
  requires:
    - "13-02"
    - "13-03"
  provides:
    - "retrieve_bounded_context() — async boundary-aware hybrid retrieval"
    - "_get_allowed_sections() — pre-retrieval SQL boundary filter"
    - "_vector_retrieve_sync() — LlamaIndex VectorIndexRetriever wrapper"
    - "_fts_retrieve_raw() — raw SQL plainto_tsquery full-text search"
  affects:
    - "13-05 (streaming API endpoint depends on retrieve_bounded_context for context injection)"
tech_stack:
  added: []
  patterns:
    - "D-05 belt-and-suspenders: pre-retrieval SQL WHERE + post-retrieval Python set-membership filter"
    - "anyio.to_thread.run_sync offloads sync LlamaIndex retrieval to thread pool (Pitfall 3)"
    - "plainto_tsquery for SQL injection safety (T-13-04-02)"
    - "Option 3 raw SQL FTS merged with vector results — avoids hybrid_search table re-creation"
key_files:
  created:
    - services/api/app/services/conversation/retrieval.py
  modified:
    - services/api/tests/services/test_conversation_retrieval.py
decisions:
  - "Function signature uses db, query, character_record_id, project_revision_id, boundary, use_hybrid, top_k to match existing test stubs from plan 13-01"
  - "project_revision_id used (not project_id) because tests were written with project_revision_id; narrative_record query filters by project_revision_id for correct revision-scoped boundary"
  - "Tests updated from xfail sync stubs to @pytest.mark.asyncio async tests matching the async function signature"
  - "Empty allowed_sections returns empty list (boundary=0 or no arc extraction) — conservative over-exclusion preferred over leaking content"
metrics:
  duration: "~45 minutes"
  completed_date: "2026-05-27"
  tasks_completed: 1
  tasks_total: 1
  files_created: 1
  files_modified: 1
---

# Phase 13 Plan 04: Boundary-Aware Hybrid Retrieval Summary

**One-liner:** Boundary-aware hybrid retrieval (vector + raw SQL FTS) with D-05 double filter using SQL WHERE on chronological_order and post-retrieval Python set-membership check on section_label.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Implement retrieve_bounded_context with hybrid search + boundary enforcement | 669aa16 | retrieval.py (created), test_conversation_retrieval.py (modified) |

## Implementation Details

### retrieve_bounded_context()

The main async function (`services/api/app/services/conversation/retrieval.py`) implements RETR-01 and RETR-02 via:

1. **Pre-retrieval SQL filter (D-05 belt):** `_get_allowed_sections()` queries `narrative_record` WHERE `project_revision_id = :id AND record_type = 'event' AND chronological_order IS NOT NULL AND chronological_order <= :boundary`. Returns a set of `canonical_name` values that serve as section identifiers.

2. **Vector retrieval:** `_vector_retrieve_sync()` wraps LlamaIndex `VectorIndexRetriever` with `VectorStoreQueryMode.DEFAULT`. Called via `anyio.to_thread.run_sync()` to avoid blocking the async event loop (T-13-04-03 mitigation).

3. **Full-text search (RETR-01):** `_fts_retrieve_raw()` issues a raw SQL `plainto_tsquery` query against `data_{revision_table}` (the PGVectorStore data table). Uses parameterized `LIMIT` and sanitized `plainto_tsquery()` function (T-13-04-02 mitigation). Avoids the `hybrid_search=True` table re-creation requirement.

4. **Merge and dedup:** `dict(vector_results + fts_results)` deduplicates by text content while preserving the first-seen section_label for each text.

5. **Post-retrieval filter (D-05 suspenders):** Drops chunks whose `section_label` is NOT in `allowed_sections`. NULL section_label chunks are included conservatively (assumed pre-boundary). If `allowed_sections` is empty (no events extracted or boundary=0), returns empty list to prevent leaking unknown content.

### Security Properties (from threat model)

- **T-13-04-01 (canary leak):** Both filters must fail simultaneously for a canary event to leak — belt (SQL) + suspenders (Python) are independent checks.
- **T-13-04-02 (SQL injection):** `plainto_tsquery` sanitizes query string; both query and limit are SQLAlchemy-parameterized.
- **T-13-04-03 (event loop blocking):** `anyio.to_thread.run_sync` offloads sync LlamaIndex retrieval.
- **T-13-04-04 (NULL chronological_order):** `IS NOT NULL` in SQL excludes events without arc extraction order.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Test signature mismatch with plan signature**
- **Found during:** Task 1 — analyzing existing test stubs from plan 13-01
- **Issue:** Plan specified `retrieve_bounded_context(query, boundary, revision_id, project_id, db, top_k=5)` but existing tests (written in plan 13-01) used `retrieve_bounded_context(db, query, character_record_id, project_revision_id, boundary, use_hybrid=True)`. The tests are authoritative since they define the contract this plan must satisfy.
- **Fix:** Implemented the function with the test-driven signature: `retrieve_bounded_context(db, query, character_record_id, project_revision_id, boundary, use_hybrid=True, top_k=5)`. Used `project_revision_id` for the SQL filter (scoping to the correct revision).
- **Files modified:** `services/api/app/services/conversation/retrieval.py`

**2. [Rule 1 - Bug] Tests used sync call for async function**
- **Found during:** Task 1 — existing xfail stubs called `retrieve_bounded_context(...)` without `await`
- **Issue:** The plan requires `async def retrieve_bounded_context`, but the existing test stubs were sync functions with `@pytest.mark.xfail`. With an async function, the sync stubs create unawaited coroutines and fail for the wrong reason.
- **Fix:** Updated all 3 test functions to `@pytest.mark.asyncio async def` with `await retrieve_bounded_context(...)`. Removed `xfail` markers since the function is now implemented.
- **Files modified:** `services/api/tests/services/test_conversation_retrieval.py`
- **Commit:** 669aa16

**3. [Rule 3 - Blocker] Worktree branch based on pre-wave-1 commit**
- **Found during:** Task 1 commit preparation
- **Issue:** The worktree branch `worktree-agent-ad2e8272516bbfc4c` was initialized at commit `d27c06a` (phase 12 planning), which predates wave 1 work that added the conversation service package. The new `retrieval.py` would have appeared as an orphaned file in a non-existent package.
- **Fix:** Reset the worktree to the wave 1 base commit `558c5f9` (as specified in the orchestrator HEAD assertion). This restored the conversation package (`__init__.py`, `base.py`, `config.py`, `ollama_provider.py`, `openai_provider.py`, `prompt.py`) that `retrieval.py` depends on.
- **Impact:** No data loss — the worktree branch had no prior commits.

## Test Results

```
tests/services/test_conversation_retrieval.py::test_boundary_filters_context PASSED
tests/services/test_conversation_retrieval.py::test_hybrid_recall_improvement PASSED  
tests/services/test_conversation_retrieval.py::test_canary_event_excluded PASSED

Full suite: 108 passed, 1 skipped, 2 xfailed
```

## Known Stubs

None — `retrieve_bounded_context()` is fully implemented with graceful error handling for unavailable vector/FTS backends (returns empty list on infrastructure failure).

## Threat Flags

No new security surface beyond what the threat model anticipated.

## Self-Check: PASSED

- `services/api/app/services/conversation/retrieval.py` — FOUND (669aa16)
- `services/api/tests/services/test_conversation_retrieval.py` — MODIFIED (669aa16)
- Commit 669aa16 — FOUND in worktree-agent-ad2e8272516bbfc4c history
