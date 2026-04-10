---
phase: 02-ingestion-orchestration
plan: 01
subsystem: api
tags: [fastapi, sqlalchemy, sqlite, processing-runs, ingestion]
requires:
  - phase: 01-canonical-story-foundation
    provides: canonical project, source document, and revision persistence for one-story-per-project flows
provides:
  - durable processing_run persistence separate from project identity rows
  - queued submission and rerun API contracts with run history payloads
  - rerun-safe active revision preservation on failure
affects: [phase-02-plan-02, phase-02-plan-03, worker-loop, web-polling]
tech-stack:
  added: []
  patterns: [separate processing_run execution state, service-based status serialization, atomic active revision promotion]
key-files:
  created:
    - services/api/app/repositories/processing_runs.py
    - services/api/app/services/ingestion_status.py
    - services/api/tests/api/test_ingestion_submission.py
    - services/api/tests/api/test_processing_status.py
    - services/api/tests/api/test_processing_reruns.py
  modified:
    - services/api/app/api/projects.py
    - services/api/app/db/models.py
    - services/api/app/repositories/projects.py
    - services/api/app/schemas/projects.py
    - services/api/tests/api/test_projects.py
    - services/api/tests/api/test_project_reopen.py
key-decisions:
  - "Processing execution state lives in a dedicated processing_run table instead of overloading project or source_document rows."
  - "Project creation now returns queued processing status with 202 Accepted, while project overview remains a separate read contract."
  - "The project keeps an active_revision pointer so failed or in-flight reruns do not displace the last successful output."
patterns-established:
  - "Status and run history payloads are built in app/services/ingestion_status.py so API handlers stay thin."
  - "Reruns append run records against the same canonical project identity and preserve run history in reverse-chronological order."
requirements-completed: [INGEST-02, INGEST-03, INGEST-04]
duration: 5min
completed: 2026-04-10
---

# Phase 02 Plan 01: Ingestion Orchestration Summary

**Durable processing runs with queued project submission, rerun history, and last-success-safe status payloads**

## Performance

- **Duration:** 5 min
- **Started:** 2026-04-10T12:39:53Z
- **Completed:** 2026-04-10T12:44:54Z
- **Tasks:** 2
- **Files modified:** 11

## Accomplishments
- Added RED-to-GREEN backend coverage for queued submissions, discrete processing stages, failure summaries, and rerun safety.
- Introduced a dedicated `processing_run` persistence model plus repository helpers for enqueue, claim, stage updates, fail, and complete flows.
- Exposed reusable processing status payload shaping and API routes for queued submission, reruns, and polling-based status reads.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add RED-to-GREEN backend coverage for multi-format submission, status stages, and rerun safety** - `76e82ec` (test)
2. **Task 2: Implement durable processing-run persistence and rerun-safe status shaping** - `6120628` (feat)

**Plan metadata:** Created in the final docs commit after summary/state updates.

## Files Created/Modified
- `services/api/app/db/models.py` - adds `ProcessingRun` and the project active revision pointer used for rerun-safe promotion.
- `services/api/app/repositories/processing_runs.py` - centralizes enqueue, claim, stage, failure, completion, and run listing helpers.
- `services/api/app/services/ingestion_status.py` - serializes current run and run history into camelCase API payloads.
- `services/api/app/api/projects.py` - returns `202 Accepted` queued-processing responses and adds rerun/status endpoints.
- `services/api/tests/api/test_ingestion_submission.py` - locks initial submission enqueue behavior for pasted text and uploaded files.
- `services/api/tests/api/test_processing_status.py` - locks discrete stages and safe failure summaries.
- `services/api/tests/api/test_processing_reruns.py` - locks duplicate-project avoidance and last-success preservation during reruns.

## Decisions Made
- Used `Project.active_revision_id` as the active-output pointer for Phase 02 because it preserves the last successful visible state without inventing extraction-batch tables early.
- Kept HTTP handlers thin by shaping processing status in a service layer, which gives later worker and overview code one authoritative serializer.
- Returned queued-ingestion payloads from project creation instead of immediate overview payloads because Phase 02 requires asynchronous execution visibility from the moment of submission.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Added API wiring omitted from the plan file list**
- **Found during:** Task 2 (Implement durable processing-run persistence and rerun-safe status shaping)
- **Issue:** The planned repository/model changes were insufficient on their own because the new queued submission, rerun, and status contracts needed HTTP routes to be reachable.
- **Fix:** Updated `services/api/app/api/projects.py` to return queued processing payloads for project creation and to expose `/processing-status` and `/processing-runs` endpoints.
- **Files modified:** `services/api/app/api/projects.py`
- **Verification:** `./.venv/bin/python -m pytest tests/api/test_ingestion_submission.py tests/api/test_processing_status.py tests/api/test_processing_reruns.py -q`
- **Committed in:** `6120628`

**2. [Rule 1 - Bug] Updated adjacent project API tests broken by the new async submission contract**
- **Found during:** Task 2 (Implement durable processing-run persistence and rerun-safe status shaping)
- **Issue:** Existing project creation and reopen tests still asserted the old `201 Created` overview response, so the plan’s intended contract change produced direct regressions.
- **Fix:** Revised adjacent tests to assert `202 Accepted` queued status payloads and to keep reopen assertions anchored on the overview endpoint.
- **Files modified:** `services/api/tests/api/test_projects.py`, `services/api/tests/api/test_project_reopen.py`
- **Verification:** `./.venv/bin/python -m pytest tests/api/test_ingestion_submission.py tests/api/test_processing_status.py tests/api/test_processing_reruns.py tests/api/test_projects.py tests/api/test_project_reopen.py -q`
- **Committed in:** `6120628`

---

**Total deviations:** 2 auto-fixed (1 blocking, 1 bug)
**Impact on plan:** Both changes were required for correctness and test continuity. No architectural scope expansion beyond the plan’s intended Phase 02 contract.

## Issues Encountered
- SQLAlchemy returned stale project relationships immediately after enqueue within the same session. Resolved by reloading project queries with `populate_existing=True` and sorting run history deterministically in the status service.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Backend contracts for queued ingestion, status polling, and rerun-safe activation are now locked for worker-loop and normalization work in Plan 02.
- The remaining visible warning is FastAPI’s existing deprecated startup hook in `services/api/app/main.py`; it did not block this plan because the user already had unrelated edits in that file.

## Self-Check: PASSED

---
*Phase: 02-ingestion-orchestration*
*Completed: 2026-04-10*
