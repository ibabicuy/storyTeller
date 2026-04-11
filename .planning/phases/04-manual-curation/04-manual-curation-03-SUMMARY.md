---
phase: 04-manual-curation
plan: 03
subsystem: api
tags: [fastapi, sqlalchemy, curation, merge, relationships]
requires:
  - phase: 04-manual-curation
    provides: canonical curation mutation layer for characters and events
provides:
  - duplicate-character merge lineage and alias dedupe behavior
  - stable-ID relationship update and removal routes for character curation
  - API tests for destructive curation flows
affects: [manual-curation, api, ui]
tech-stack:
  added: [merge request contract, relationship update/delete contracts]
  patterns: [stable relationship IDs, lineage-preserving merge]
key-files:
  created:
    - services/api/tests/api/test_project_curation_merge.py
    - services/api/tests/api/test_project_curation_relationships.py
  modified:
    - services/api/app/repositories/project_curation.py
    - services/api/app/services/project_curation.py
    - services/api/app/schemas/projects.py
    - services/api/app/api/projects.py
key-decisions:
  - "Character relationship entries are normalized to a stable `{id, targetName, relationshipType, summary}` shape."
  - "Duplicate merge keeps the loser row as `merged` with lineage instead of deleting it."
patterns-established:
  - "Destructive curation actions return refreshed detail payloads after completion."
  - "Relationship edits/removals address entries by stable ID, not array position."
requirements-completed: [CURATE-03, CURATE-04]
duration: 12min
completed: 2026-04-11
---

# Phase 4: Manual Curation Summary

**Duplicate-character merge lineage and stable-ID relationship correction APIs built on top of the curated record layer**

## Performance

- **Duration:** 12 min
- **Started:** 2026-04-11T19:50:00Z
- **Completed:** 2026-04-11T20:02:00Z
- **Tasks:** 1
- **Files modified:** 6

## Accomplishments
- Added merge behavior that keeps a surviving canonical character and marks the loser as merged with lineage.
- Normalized relationship payloads to a stable ID-based shape for safe edits and removals.
- Added API routes and tests for character merge, relationship update, and relationship deletion.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add explicit character merge and relationship edit/remove mutations** - `597cfa2` (feat)

## Files Created/Modified
- `services/api/app/repositories/project_curation.py` - adds merge and relationship mutation helpers plus normalization.
- `services/api/app/services/project_curation.py` - exposes merge and relationship operations as refreshed detail responses.
- `services/api/app/schemas/projects.py` - adds merge and relationship mutation request contracts.
- `services/api/app/api/projects.py` - exposes merge and relationship edit/remove routes.
- `services/api/tests/api/test_project_curation_merge.py` - verifies merge lineage and alias dedupe.
- `services/api/tests/api/test_project_curation_relationships.py` - verifies stable-ID relationship edit/remove behavior.

## Decisions Made
- Used deterministic UUID5-derived relationship IDs so relationship entries stay addressable even when sourced from extracted baseline data.
- Kept merge as a lineage-preserving state transition rather than deleting the losing character record.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- The web UI can now rely on stable relationship IDs and explicit destructive routes.
- Phase 4’s backend contract surface is complete enough for the curation workspace to wire up directly.

---
*Phase: 04-manual-curation*
*Completed: 2026-04-11*
