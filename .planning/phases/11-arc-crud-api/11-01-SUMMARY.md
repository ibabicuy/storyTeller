---
phase: 11-arc-crud-api
plan: 01
subsystem: testing
tags: [pytest, fastapi, testclient, arc, crud, tdd]

# Dependency graph
requires:
  - phase: 10-arc-schema
    provides: StoryArc and StoryArcEvent SQLAlchemy models with FK cascade behavior
provides:
  - 10 named pytest integration test stubs covering ARC-04, ARC-05, ARC-06 acceptance contract
  - RED-state test file that Wave 1 implementation can drive to GREEN
affects:
  - 11-02-PLAN (arc router + repository implementation — tests define the contract)
  - 11-03-PLAN (schema/validation — tests define camelCase field names expected)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - TDD RED phase: write integration test stubs before any implementation
    - Seed pattern: create project via API, then seed DB directly via get_db_session()
    - Arc test helper: _create_project() helper returns projectId for arc endpoint construction

key-files:
  created:
    - services/api/tests/api/test_project_arcs.py
  modified: []

key-decisions:
  - "Two 404-asserting tests (test_arc_not_found_returns_404, test_project_not_found_returns_404) pass in RED state because FastAPI returns 404 for unknown routes — this is correct and acceptable per plan acceptance criteria (FAILED or PASSED, not ERROR)"
  - "Test stubs use direct DB seeding via get_db_session() for fixture data rather than API-only flows, matching existing test patterns"

patterns-established:
  - "Arc test pattern: _create_project() via POST /api/projects, then direct DB seeding, then API call under test"
  - "StoryArc seeding: StoryArc(project_id=..., name=..., origin='manual') — origin must be explicit (default is 'extracted')"

requirements-completed: [ARC-04, ARC-05, ARC-06]

# Metrics
duration: 8min
completed: 2026-05-08
---

# Phase 11 Plan 01: Arc CRUD API Test Stubs Summary

**10 pytest integration test stubs defining the Arc CRUD API acceptance contract, in RED state with zero import errors**

## Performance

- **Duration:** ~8 min
- **Started:** 2026-05-08T13:19:00Z
- **Completed:** 2026-05-08T13:27:09Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments

- Created `services/api/tests/api/test_project_arcs.py` with exactly 10 test functions named per VALIDATION.md map
- All 10 tests collect without import or syntax errors (confirmed: no ERROR entries in pytest output)
- 8 tests FAIL (endpoint not implemented), 2 tests PASS (404 assertions match FastAPI default for unknown routes)
- Tests cover full arc lifecycle: create, list, add event, remove event, duplicate guard, rename, delete, multi-arc membership, 404 error cases

## Task Commits

1. **Task 1: Write 10 failing test stubs for arc CRUD API** - `8bda0eb` (test)

## Files Created/Modified

- `services/api/tests/api/test_project_arcs.py` - 10 pytest integration test stubs for arc CRUD API (251 lines)

## Decisions Made

None - followed plan as specified. The plan provided the exact test function bodies to implement; these were copied verbatim.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

The worktree does not have its own `.venv` under `services/api/`. pytest was available via the `festive-hamilton` worktree's venv at `/Users/ivanbabicsmereka/workspace/storyTeller/.claude/worktrees/festive-hamilton/services/api/.venv/bin/pytest`. Tests were run from that venv path pointing at the test file in this worktree. This is a worktree environment detail, not a code issue.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Wave 1 (11-02) can now implement the arc router, repository, and schemas against this test contract
- All 10 test names are stable and match VALIDATION.md exactly — Wave 1 must not rename or remove any test
- The 2 passing tests (404 cases) will remain passing after Wave 1 implementation; the 8 failing tests must go GREEN

---
*Phase: 11-arc-crud-api*
*Completed: 2026-05-08*
