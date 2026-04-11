---
phase: 03-reviewable-extraction
plan: 03
subsystem: api
tags: [fastapi, extraction, api, active-revision, serialization, testing]
requires:
  - phase: 02-ingestion-orchestration
    provides: active revision visibility and rerun-safe processing semantics
  - phase: 03-reviewable-extraction
    provides: revision-scoped narrative record persistence and active-revision repository helpers
provides:
  - active-revision list endpoints for characters, events, and combined locations/organizations
  - shared narrative record serialization with camelCase payloads and evidence counts
  - rerun-safety coverage proving failed reruns do not leak staged extraction data
affects: [reviewable-extraction, api, project-records, exploration-ui]
tech-stack:
  added: []
  patterns: [thin FastAPI handlers, shared serializer service, active-revision scoped record reads]
key-files:
  created:
    - services/api/app/services/project_records.py
  modified:
    - services/api/app/api/projects.py
    - services/api/app/schemas/projects.py
    - services/api/app/repositories/narrative_records.py
    - services/api/tests/api/test_project_record_lists.py
    - services/api/tests/api/test_processing_reruns.py
key-decisions:
  - "The list endpoints return a shared item shape and rely on recordType instead of separate payload variants."
  - "The /locations endpoint intentionally combines location and organization records in one ordered response."
  - "All reviewable record reads scope through project.active_revision_id so failed reruns stay invisible."
patterns-established:
  - "Endpoint handlers stay thin and delegate record shaping to project_records.py."
  - "Record list tests seed multiple revisions directly and assert visibility only from the active revision."
requirements-completed: [EXTRACT-01, EXTRACT-02, EXTRACT-03]
duration: 17min
completed: 2026-04-11
---

# Phase 03: reviewable-extraction Summary

**Reviewable extraction data is now available through active-revision character, event, and combined location/organization endpoints with stable camelCase payloads**

## Performance

- **Duration:** 17 min
- **Started:** 2026-04-11T13:38:00Z
- **Completed:** 2026-04-11T13:55:36Z
- **Tasks:** 1
- **Files modified:** 6

## Accomplishments
- Added shared record-list serialization and three FastAPI endpoints for characters, events, and combined locations/organizations.
- Scoped record reads through `project.active_revision_id` so endpoint output stays pinned to the last successful revision.
- Extended API tests to cover endpoint payload shape, per-type filtering, combined location/organization responses, and failed-rerun visibility.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add active-revision record list endpoints for characters, events, and locations/organizations** - `f979239` (test)
2. **Task 1: Add active-revision record list endpoints for characters, events, and locations/organizations** - `c965b21` (feat)

## Files Created/Modified
- `services/api/app/services/project_records.py` - Shared builders for reviewable narrative record payloads.
- `services/api/app/api/projects.py` - Added `/characters`, `/events`, and `/locations` handlers scoped through the active revision.
- `services/api/app/schemas/projects.py` - Added an explicit list-response alias alongside the shared item schema.
- `services/api/app/repositories/narrative_records.py` - Reused the active-revision record query helper for API reads.
- `services/api/tests/api/test_project_record_lists.py` - Endpoint tests for filtering, payload shape, and combined location/organization results.
- `services/api/tests/api/test_processing_reruns.py` - Rerun-safety test ensuring failed reruns do not change record list visibility.

## Decisions Made
- Returned plain arrays of `NarrativeRecordListItemResponse` objects instead of wrapping them in an extra envelope because the phase only needs lightweight review lists.
- Kept ordering consistent by relying on repository-level canonical-name sorting for all review endpoints.

## Deviations from Plan

None - plan executed exactly as written.

---

**Total deviations:** 0 auto-fixed (0 bug, 0 missing critical, 0 blocking)
**Impact on plan:** No scope creep. The work stayed in the planned API read surface and rerun-safety verification boundary.

## Issues Encountered
- The first implementation pass missed the `NarrativeRecordListItemResponse` import in `projects.py`, which prevented the API app from loading. Adding the import resolved the issue immediately.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Phase 03 now has an end-to-end reviewable extraction path from ingestion through stable read APIs.
- Downstream correction and exploration work can build directly on `project_records.py` and the three active-revision endpoints.

## Self-Check: PASSED

---
*Phase: 03-reviewable-extraction*
*Completed: 2026-04-11*
