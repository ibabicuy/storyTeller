---
phase: 12-arc-exploration-ui
plan: 02
subsystem: api, ui
tags: [pydantic, typescript, fastapi, timeline, chronological-order, arc-api-client]

# Dependency graph
requires:
  - phase: 12-arc-exploration-ui
    plan: 01
    provides: Failing TDD test stubs asserting chronologicalOrder on ExplorationTimelineItemResponse
  - phase: 11-arc-crud-api
    provides: NarrativeRecord.chronological_order DB column and 7 arc CRUD endpoints with Pydantic schemas
provides:
  - chronologicalOrder field serialized in timeline API response
  - ArcListItemResponse, ArcResponse, ArcEventResponse TypeScript interfaces
  - 7 arc API client functions (listArcs, getArc, createArc, updateArc, deleteArc, addEventToArc, removeEventFromArc)
  - chronologicalOrder field on ExplorationTimelineItemResponse TypeScript interface
affects: [12-03, 12-04, 12-05]

# Tech tracking
tech-stack:
  added: []
  patterns: [tdd-green-gate-backend-schema-extension, frontend-api-client-module-pattern]

key-files:
  created: []
  modified:
    - services/api/app/repositories/project_curation.py
    - services/api/app/services/project_exploration.py
    - services/api/app/schemas/projects.py
    - apps/web/src/lib/api/contracts.ts
    - apps/web/src/lib/api/projects.ts

key-decisions:
  - "Added chronological_order to CuratedRecordView dataclass and populated from NarrativeRecord.chronological_order in _build_view -- keeps the field read-only from DB extraction"
  - "Used origin union type 'extracted' | 'manual' in TypeScript interfaces matching the DB CHECK constraint"

patterns-established:
  - "Arc API client functions follow same requestJson + projectsEndpoint pattern as existing exploration functions"
  - "deleteArc uses raw fetch with 204 no-content handling instead of requestJson since DELETE returns no body"

requirements-completed: [ARC-02, ARC-07]

# Metrics
duration: 3min
completed: 2026-05-18
---

# Phase 12 Plan 02: Contracts and Backend Schema Extension Summary

**chronologicalOrder wired end-to-end in timeline API plus 3 arc TypeScript interfaces and 7 API client functions for downstream UI plans**

## Performance

- **Duration:** 3 min
- **Started:** 2026-05-18T09:08:36Z
- **Completed:** 2026-05-18T09:12:24Z
- **Tasks:** 2
- **Files modified:** 5

## Accomplishments
- Extended backend timeline response with chronologicalOrder field from NarrativeRecord through CuratedRecordView to ExplorationTimelineItemResponse -- Plan 01 TDD stubs now pass (GREEN gate)
- Added ArcEventResponse, ArcResponse, ArcListItemResponse TypeScript interfaces to contracts.ts matching backend Pydantic schemas
- Added all 7 arc API client functions to projects.ts: listArcs, getArc, createArc, updateArc, deleteArc, addEventToArc, removeEventFromArc
- Full API test suite (42 tests) and pnpm build both pass clean

## Task Commits

Each task was committed atomically:

1. **Task 1: Extend backend timeline schema with chronologicalOrder** - `c863663` (feat)
2. **Task 2: Add arc TypeScript contracts and API client functions** - `9c9b6d5` (feat)

## Files Created/Modified
- `services/api/app/repositories/project_curation.py` - Added chronological_order field to CuratedRecordView dataclass and populated in _build_view
- `services/api/app/services/project_exploration.py` - Wired chronologicalOrder in _build_timeline_item response constructor
- `services/api/app/schemas/projects.py` - Added chronological_order field to ExplorationTimelineItemResponse Pydantic model
- `apps/web/src/lib/api/contracts.ts` - Added chronologicalOrder to ExplorationTimelineItemResponse, added ArcEventResponse, ArcResponse, ArcListItemResponse interfaces
- `apps/web/src/lib/api/projects.ts` - Added 7 arc API client functions with proper imports

## Decisions Made
- Added chronological_order to CuratedRecordView and populated from NarrativeRecord rather than changing _build_timeline_item to accept the raw ORM object -- minimal change, consistent with existing dataclass pattern
- Used `"extracted" | "manual"` union type for origin in TypeScript interfaces -- matches DB CHECK constraint and is more type-safe than bare string

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## TDD Gate Compliance
- RED gate: `test(12-01)` commit `d628f47` -- 2 tests FAIL (ValidationError + KeyError) [Plan 01]
- GREEN gate: `feat(12-02)` commit `c863663` -- 2 tests PASS (chronologicalOrder now in schema and wired)
- REFACTOR gate: Not needed -- implementation was minimal and clean

## Next Phase Readiness
- Plans 03, 04, and 05 can now build against the arc TypeScript contracts and API client functions
- Timeline components can use chronologicalOrder for the order toggle feature
- All arc CRUD operations available via type-safe client functions

---
*Phase: 12-arc-exploration-ui*
*Completed: 2026-05-18*
