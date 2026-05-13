---
phase: 10-arc-data-foundation
plan: 03
subsystem: api-services
tags: [arc-extraction, ingestion-pipeline, alembic-migration, heuristic-grouper, llm-grouper]
dependency-graph:
  requires: [10-02]
  provides: [arc-extraction-service, pipeline-arc-hook, migration-0003-applied]
  affects: [ingestion_pipeline.py, arc_extraction.py]
tech-stack:
  added: []
  patterns: [urllib-http-pattern, pydantic-dos-guard, non-fatal-try-except, heuristic-fixed-window-grouping]
key-files:
  created:
    - services/api/app/services/arc_extraction.py
  modified:
    - services/api/app/services/ingestion_pipeline.py
decisions:
  - "Used urllib.request for Ollama HTTP calls in LLMArcGrouper — mirrors OllamaExtractionProvider pattern exactly; no new dependencies"
  - "Heuristic window of 5 events per arc; last group absorbs remainder if < 3 events to avoid 1-2 event arc stubs"
  - "chronological_order fallback loop assigns insertion-order index to every event not covered by any arc — no NULLs guaranteed"
  - "Non-fatal arc extraction: try/except wrapping in ingestion_pipeline.py with noqa:BLE001; run always completes"
metrics:
  duration: ~25min
  completed: 2026-05-08
  tasks: 3
  files: 2
---

# Phase 10 Plan 03: Arc Extraction Service and Pipeline Integration Summary

**One-liner:** Arc extraction service with heuristic and LLM groupers, wired non-fatally into ingestion pipeline, with migration 0003 applied to PostgreSQL.

## What Was Built

Three deliverables in this plan:

1. **`services/api/app/services/arc_extraction.py`** — new service providing:
   - `HeuristicArcGrouper`: fixed-window grouping (WINDOW=5, absorbs remainder < 3 events); assigns `chronological_order` as 1-based insertion index to every event
   - `LLMArcGrouper`: uses `urllib.request` to call Ollama `/api/generate`; validates response with Pydantic `_LLMArcResponse` model enforcing `len(arcs) <= MAX_ARCS (100)` DoS guard; falls back to insertion-order index for events not covered by LLM map
   - `get_arc_extraction_strategy()`: returns `"llm"` when `STORYTELLER_ARC_EXTRACTION=llm`, else `"heuristic"`
   - `extract_and_persist_arcs(session, project_id, revision_id)`: deletes only `origin='extracted'` arcs (never manual), queries events by revision, runs grouper, updates `chronological_order` on all events (guaranteed no NULLs), inserts `StoryArc` + `StoryArcEvent` rows

2. **`services/api/app/services/ingestion_pipeline.py`** — added arc extraction step:
   - Import: `from app.services.arc_extraction import extract_and_persist_arcs`
   - Non-fatal step inserted after `persist_extraction_result()`, before `complete_run()`
   - Wrapped in `try/except Exception` with `# noqa: BLE001`; logs warning on failure; run always reaches `"completed"` stage

3. **Alembic migration `0003_arc_data_foundation` applied** to Docker Compose PostgreSQL:
   - `story_arc` table created with CHECK constraint `origin in ('extracted', 'manual')`
   - `story_arc_event` join table created with composite PK
   - `chronological_order INTEGER` column added to `narrative_record` with index

## Verification Results

```
tests/services/test_arc_extraction.py::test_heuristic_grouper_produces_arc_rows    PASSED
tests/services/test_arc_extraction.py::test_chronological_order_populated_for_all_events  PASSED
tests/services/test_arc_extraction.py::test_no_null_chronological_order_after_processing  PASSED
tests/services/test_arc_extraction.py::test_event_can_belong_to_multiple_arcs      PASSED
tests/services/test_arc_extraction.py::test_reprocessing_preserves_manual_arcs     PASSED
tests/services/test_arc_extraction.py::test_llm_grouper_gated_by_env_flag          PASSED
tests/services/test_arc_extraction.py::test_arc_extraction_failure_does_not_fail_run  PASSED

7 passed in 1.43s
```

Migration state: `0003_arc_data_foundation (head)` confirmed via `alembic current`.

## Commits

| Task | Commit | Description |
|------|--------|-------------|
| Task 1 | `ad70614` | feat(10-03): implement arc_extraction.py with heuristic and LLM groupers |
| Task 2 | `8473862` | feat(10-03): wire extract_and_persist_arcs into ingestion pipeline |
| Task 3 | (no commit) | Migration applied directly to Docker Compose PostgreSQL |

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Worktree missing plan 10-02 model changes on disk**
- **Found during:** Task 1 import verification
- **Issue:** The worktree was reset to `e3fb6d7` (HEAD of festive-hamilton) via `git reset --soft`, but the working tree files on disk were from the original branch state before 10-02 changes. `models.py` lacked `StoryArc`, `StoryArcEvent`, and `chronological_order`.
- **Fix:** Ran `git checkout HEAD -- services/api/app/db/models.py services/api/app/services/ingestion_pipeline.py services/api/alembic/versions/` to restore working tree files from the HEAD commit.
- **Files restored:** `models.py`, `ingestion_pipeline.py`, `alembic/versions/0003_arc_data_foundation.py`

**2. [Rule 3 - Blocking] Missing test file on disk**
- **Found during:** Test run verification
- **Issue:** `tests/services/test_arc_extraction.py` was in HEAD (from plan 10-01) but not present on disk in the worktree.
- **Fix:** Extracted file from HEAD: `git show HEAD:services/api/tests/services/test_arc_extraction.py > ...`

**3. [Rule 3 - Blocking] Docker Compose alembic.ini uses 127.0.0.1:5433, not docker internal hostname**
- **Found during:** Task 3 migration
- **Issue:** Running `alembic upgrade head` inside the container used `alembic.ini`'s `sqlalchemy.url = postgresql+psycopg://...@127.0.0.1:5433/...` which fails inside Docker network; postgres is at `postgres:5432`.
- **Fix:** Used Python API to override URL: `cfg.set_main_option('sqlalchemy.url', 'postgresql+psycopg://...@postgres:5432/...')` before calling `command.upgrade(cfg, 'head')`.

## Security Scan

All threats from the plan's `<threat_model>` are addressed:

| Threat ID | Mitigation | Status |
|-----------|-----------|--------|
| T-10-03-01 | Event content passed as data in prompt string; LLM output Pydantic-validated before DB write | Implemented |
| T-10-03-02 | `_LLMArcResponse.max_arc_count` validator raises `ValidationError` if `len(arcs) > 100` | Implemented |
| T-10-03-03 | All DB writes via SQLAlchemy ORM `session.add(...)` — parameterized | Implemented |
| T-10-03-04 | DELETE clause includes `.where(StoryArc.origin == "extracted")`; verified by test | Implemented |
| T-10-03-05 | `urllib.request.urlopen(req, timeout=120)` — hard 120s timeout | Implemented |

## Known Stubs

None — all data flows are wired end-to-end.

## Self-Check: PASSED

- [x] `services/api/app/services/arc_extraction.py` exists
- [x] `services/api/app/services/ingestion_pipeline.py` contains `extract_and_persist_arcs`
- [x] Commits `ad70614` and `8473862` exist in git log
- [x] All 7 test stubs pass against live PostgreSQL
- [x] `alembic current` shows `0003_arc_data_foundation (head)`
- [x] `story_arc` and `story_arc_event` tables exist in PostgreSQL
- [x] `narrative_record.chronological_order` column exists with index
