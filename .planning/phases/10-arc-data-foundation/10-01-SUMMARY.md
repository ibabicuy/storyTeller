---
phase: 10-arc-data-foundation
plan: 01
subsystem: api-tests
tags: [tdd, wave-0, arc-extraction, test-stubs]
requires: []
provides: [test-stubs-arc-extraction]
affects: [services/api/tests/services/test_arc_extraction.py]
tech-stack:
  added: []
  patterns: [pytest-skipif-guard, try-except-import-guard, module-level-setup-function]
key-files:
  created:
    - services/api/tests/services/test_arc_extraction.py
  modified: []
decisions:
  - Use try/except ImportError guard with _arc_module_available flag so pytest can collect before arc_extraction module exists
  - Use @pytest.mark.skipif(not _arc_module_available) so tests skip rather than error in RED phase
  - get_arc_extraction_strategy imported alongside extract_and_persist_arcs in the try block (required for test_llm_grouper_gated_by_env_flag)
  - No @pytest.mark.integration markers because pyproject.toml defines no custom markers
metrics:
  duration_minutes: 8
  completed_date: "2026-05-07"
  tasks_completed: 1
  tasks_total: 1
  files_created: 1
  files_modified: 0
---

# Phase 10 Plan 01: Arc Extraction Test Stubs (Wave 0 — RED) Summary

**One-liner:** 7 pytest test stubs for arc extraction (ARC-01, ARC-03, ARC-08) guarded by try/except import so they skip cleanly before the module exists.

## What Was Built

Created `services/api/tests/services/test_arc_extraction.py` — the Wave 0 Nyquist obligation test file for Phase 10. Contains 7 test stub functions that define the behavioral contract for arc extraction. All tests skip when `app.services.arc_extraction` does not exist and will run (and pass) after Plans 02 and 03 implement the module.

The file mirrors the project test conventions: module-level `setup_function()` calling `reset_all_tables()`, `get_db_session()` with `finally: session.close()`, and the `CreateProjectInput` pattern from `test_ingestion_pipeline.py`.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Write test stubs for arc extraction (Wave 0 — RED) | 291caab | services/api/tests/services/test_arc_extraction.py |

## Verification

- `grep -c "^def test_" ...test_arc_extraction.py` returns `7`
- All 7 required test names present
- `pytest --collect-only` exits 0, collects 7 items, no ImportError
- All 7 tests `SKIPPED` (not errored) before arc_extraction module exists

## Test Coverage Map

| Test | Requirement | Type |
|------|-------------|------|
| test_heuristic_grouper_produces_arc_rows | ARC-01 | integration |
| test_chronological_order_populated_for_all_events | ARC-08 | integration |
| test_no_null_chronological_order_after_processing | ARC-08 | integration |
| test_event_can_belong_to_multiple_arcs | ARC-03 | unit |
| test_reprocessing_preserves_manual_arcs | SC-4 / ARC-01 | integration |
| test_llm_grouper_gated_by_env_flag | ARC-01 | unit |
| test_arc_extraction_failure_does_not_fail_run | ARC-01 | integration |

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Functionality] Added get_arc_extraction_strategy to try/except import block**
- **Found during:** Task 1
- **Issue:** The plan's import block for the try/except block listed `extract_and_persist_arcs`, `HeuristicArcGrouper`, `LLMArcGrouper` — but `test_llm_grouper_gated_by_env_flag` calls `get_arc_extraction_strategy()` which was not in the import list.
- **Fix:** Added `get_arc_extraction_strategy` to the try/except import block alongside the other exports.
- **Files modified:** services/api/tests/services/test_arc_extraction.py
- **Commit:** 291caab

## Known Stubs

None — this plan's entire output is intentionally test stubs. The stubs are the deliverable (Wave 0 Nyquist obligation). They will be filled out by Plans 02 and 03.

## Threat Flags

None — test code only; no new network endpoints, auth paths, or file access patterns introduced.

## Self-Check: PASSED

- services/api/tests/services/test_arc_extraction.py: FOUND
- Commit 291caab: FOUND
- 7 test functions collected by pytest: VERIFIED
- All 7 skip cleanly (SKIPPED, not ERROR): VERIFIED
