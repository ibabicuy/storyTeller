---
phase: 01-canonical-story-foundation
plan: 02
subsystem: api
tags: [contracts, pydantic, alembic, playwright, pytest, upload]
requires:
  - phase: 01-canonical-story-foundation
    provides: workspace, migration, and browser-test tooling scaffold
provides:
  - Canonical camelCase Phase 1 wire contracts
  - Upload-aware initial canonical schema migration
  - Failing-first backend and browser tests for create, upload, reopen, and evidence behavior
affects: [canonical-story-foundation, api, database, testing, web]
tech-stack:
  added: [Pydantic alias-aware schemas, Alembic canonical migration, pytest fixtures, Playwright RED specs]
  patterns: [camelCase external API contract, upload metadata persistence contract, failing-first cross-layer verification]
key-files:
  created:
    - apps/web/src/lib/api/contracts.ts
    - services/api/app/schemas/projects.py
    - services/api/alembic/versions/0001_canonical_story_foundation.py
    - services/api/tests/conftest.py
    - services/api/tests/api/test_projects.py
    - services/api/tests/api/test_project_reopen.py
    - services/api/tests/domain/test_evidence_links.py
    - apps/web/tests/e2e/project-create.spec.ts
    - apps/web/tests/e2e/project-reopen.spec.ts
  modified: []
key-decisions:
  - "Standardized the external Phase 1 API on camelCase across web and backend boundaries"
  - "Locked a real single-file upload contract into the migration and tests instead of metadata-only placeholders"
patterns-established:
  - "Backend schemas may stay snake_case internally, but must validate and serialize camelCase wire fields explicitly"
  - "Phase behavior is specified first through failing-first pytest and Playwright coverage before implementation lands"
requirements-completed: [INGEST-01, EXTRACT-04, EXTRACT-05]
duration: 85min
completed: 2026-04-09
---

# Phase 01: Canonical Story Foundation Summary

**CamelCase project contracts, upload-aware canonical migration, and failing-first create/reopen/evidence tests for Phase 1**

## Performance

- **Duration:** 1h 25m
- **Started:** 2026-04-09T17:51:03Z
- **Completed:** 2026-04-09T19:16:02Z
- **Tasks:** 2
- **Files modified:** 9

## Accomplishments
- Added the shared Phase 1 API contracts for pasted-text and uploaded-file project creation plus reopen payloads.
- Created the first canonical migration with upload metadata fields and evidence/provenance tables.
- Added failing-first pytest and Playwright coverage that pins down create, upload, reopen, and evidence-link expectations before implementation.

## Task Commits

Each task was committed atomically:

1. **Task 1: Define the canonical wire contracts and upload-aware migration** - `3f395a8` (feat)
2. **Task 2: Add failing-first backend and browser tests for text, upload, and reopen flows** - `c6c259d` (test)

## Files Created/Modified
- `apps/web/src/lib/api/contracts.ts` - Shared camelCase request and response contracts
- `services/api/app/schemas/projects.py` - Alias-aware Pydantic schemas and upload form parsing
- `services/api/alembic/versions/0001_canonical_story_foundation.py` - Initial canonical schema migration with upload and provenance fields
- `services/api/tests/conftest.py` - API test fixtures
- `services/api/tests/api/test_projects.py` - RED tests for pasted-text and uploaded-file creation
- `services/api/tests/api/test_project_reopen.py` - RED tests for reopen-to-overview behavior
- `services/api/tests/domain/test_evidence_links.py` - RED tests for evidence-link constraints
- `apps/web/tests/e2e/project-create.spec.ts` - Browser create-flow expectations
- `apps/web/tests/e2e/project-reopen.spec.ts` - Browser reopen-flow expectations

## Decisions Made
- Chose one external API shape in camelCase and forced backend schema aliasing to match it.
- Treated uploaded-file creation as a real persisted Phase 1 path, not a placeholder metadata-only contract.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

- Task 2 paused before commit when the elevated git request was interrupted; recovered by verifying the written test files and committing them explicitly.
- A lingering Playwright process was suspected by the executor during the RED run, but it did not block writing the test artifacts or completing the plan.

## User Setup Required

None - no external service configuration required beyond the local tooling already scaffolded in Plan 01.

## Next Phase Readiness

- Ready for Plan `01-03`, which can implement backend persistence and file storage against the locked contracts and migration.
- The test suite for this plan is intentionally failing-first; downstream implementation must turn these tests green rather than rewrite their expectations.

---
*Phase: 01-canonical-story-foundation*
*Completed: 2026-04-09*
