---
phase: 12-arc-exploration-ui
plan: 01
subsystem: testing
tags: [pytest, pydantic, tdd, nyquist, timeline, chronological-order]

# Dependency graph
requires:
  - phase: 11-arc-crud-api
    provides: NarrativeRecord.chronological_order DB column (Phase 10) and arc CRUD endpoints
provides:
  - Failing test stub asserting chronologicalOrder on ExplorationTimelineItemResponse
  - TDD RED gate for Plan 02 schema extension
affects: [12-02, 12-03]

# Tech tracking
tech-stack:
  added: []
  patterns: [nyquist-test-stub-before-schema-extension]

key-files:
  created: []
  modified:
    - services/api/tests/api/test_project_exploration.py

key-decisions:
  - "Test 1 uses Pydantic ValidationError (extra_forbidden) as failure signal rather than KeyError -- validates schema contract at model level"
  - "Test 2 sets chronological_order directly on ORM object after _seed_record since helper does not accept that parameter"

patterns-established:
  - "Nyquist stub pattern: write schema-contract + API-integration failing tests before extending Pydantic response models"

requirements-completed: [ARC-07]

# Metrics
duration: 2min
completed: 2026-05-18
---

# Phase 12 Plan 01: Nyquist Test Stub Summary

**Failing pytest tests asserting chronologicalOrder on ExplorationTimelineItemResponse schema and timeline API endpoint**

## Performance

- **Duration:** 2 min
- **Started:** 2026-05-18T09:04:02Z
- **Completed:** 2026-05-18T09:06:00Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments
- Added schema contract test that constructs ExplorationTimelineItemResponse with chronologicalOrder and asserts serialization -- fails with ValidationError (extra_forbidden)
- Added API integration test that seeds NarrativeRecord with chronological_order=3 and asserts timeline endpoint returns it -- fails with KeyError
- Confirmed all 5 existing tests remain green; only the 2 new tests are red

## Task Commits

Each task was committed atomically:

1. **Task 1: Add failing test stub for chronologicalOrder in timeline response** - `d628f47` (test)

## Files Created/Modified
- `services/api/tests/api/test_project_exploration.py` - Added import of ExplorationTimelineItemResponse, two new failing test functions asserting chronologicalOrder presence

## Decisions Made
- Used Pydantic model construction (not dict) for Test 1 to validate the schema contract directly, catching the extra_forbidden error cleanly
- Set `record.chronological_order = 3` on the ORM object after `_seed_record` returns, since the helper does not accept that parameter

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## TDD Gate Compliance
- RED gate: `test(12-01)` commit `d628f47` -- 2 tests FAIL (ValidationError + KeyError)
- GREEN gate: Deferred to Plan 02 (adds chronologicalOrder field to schema)
- REFACTOR gate: N/A for this plan

## Next Phase Readiness
- Plan 02 can proceed to add `chronologicalOrder` to `ExplorationTimelineItemResponse` and wire it in the timeline API endpoint
- Tests provide clear pass/fail signal: Plan 02 is done when both tests turn green

---
*Phase: 12-arc-exploration-ui*
*Completed: 2026-05-18*
