---
phase: 04-manual-curation
plan: 02
subsystem: api
tags: [fastapi, sqlalchemy, curation, mutations, persistence]
requires:
  - phase: 04-manual-curation
    provides: canonical curation read layer and detail contracts
provides:
  - canonical PATCH endpoints for character and event curation
  - repository/service support for curated upserts without mutating extracted rows
  - mutation tests covering persistence and reopen-safe reads
affects: [manual-curation, api, ui]
tech-stack:
  added: [curation update request contract, mutation service helpers]
  patterns: [source-record preservation during canonical writes]
key-files:
  created:
    - services/api/tests/api/test_project_curation_mutations.py
    - services/api/tests/services/test_project_curation.py
  modified:
    - services/api/app/repositories/project_curation.py
    - services/api/app/services/project_curation.py
    - services/api/app/schemas/projects.py
    - services/api/app/api/projects.py
key-decisions:
  - "Curation PATCH handlers now accept either source-record IDs or curated-record IDs to keep client flows simple."
  - "Canonical updates always preserve the extracted source row and upsert through the curated layer."
patterns-established:
  - "PATCH curation endpoints return the refreshed detail payload after save."
  - "Curated writes are project-scoped and record-type-scoped rather than generic JSON passthrough."
requirements-completed: [CURATE-01, CURATE-02, CURATE-05]
duration: 10min
completed: 2026-04-11
---

# Phase 4: Manual Curation Summary

**Canonical character and event correction mutations that preserve extracted source records and return refreshed detail payloads**

## Performance

- **Duration:** 10 min
- **Started:** 2026-04-11T19:40:00Z
- **Completed:** 2026-04-11T19:50:00Z
- **Tasks:** 1
- **Files modified:** 6

## Accomplishments
- Added PATCH endpoints for character and event curation records.
- Implemented curated upsert logic that preserves extracted `NarrativeRecord` rows.
- Added service and API tests confirming canonical edits persist and survive follow-up reads.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add autosave-friendly character and event correction mutations** - `c80d460` (feat)

## Files Created/Modified
- `services/api/app/repositories/project_curation.py` - adds canonical update support on top of the curation layer.
- `services/api/app/services/project_curation.py` - returns refreshed detail payloads after canonical updates.
- `services/api/app/schemas/projects.py` - adds the curation update request schema.
- `services/api/app/api/projects.py` - exposes character/event curation PATCH routes.
- `services/api/tests/services/test_project_curation.py` - verifies source records remain unchanged.
- `services/api/tests/api/test_project_curation_mutations.py` - verifies persisted canonical mutation behavior.

## Decisions Made
- Let update routes accept the same record ID flow as the read routes so the later UI can save through whichever identifier it is already holding.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Merge and scoped relationship mutation work can now extend the same curated upsert layer.
- The UI now has stable read and write contracts for character/event editing.

---
*Phase: 04-manual-curation*
*Completed: 2026-04-11*
