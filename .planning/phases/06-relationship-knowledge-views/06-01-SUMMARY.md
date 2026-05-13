---
phase: 06-relationship-knowledge-views
plan: 01
subsystem: api
tags: [fastapi, pydantic, typescript, exploration, relationships, knowledge-facts]

# Dependency graph
requires:
  - phase: 05-exploration-ui
    provides: exploration character/timeline endpoints and TypeScript contracts
provides:
  - "GET /projects/{id}/exploration/relationships endpoint with filter support"
  - "Structured relationships array on ExplorationCharacterDetailResponse"
  - "Knowledge facts assembly from summary, roles, and relationship attributes"
  - "Target record ID resolution via case-insensitive name/alias matching"
  - "ExplorationRelationshipItem, ExplorationKnowledgeFact TypeScript types"
  - "getProjectExplorationRelationships frontend API function"
affects: [06-02-relationship-knowledge-views]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Relationship target resolution via case-insensitive canonical name and alias matching"
    - "Knowledge fact assembly from multiple attribute sources with deduplication"

key-files:
  created: []
  modified:
    - "services/api/app/schemas/projects.py"
    - "services/api/app/services/project_exploration.py"
    - "services/api/app/api/projects.py"
    - "services/api/tests/services/test_project_exploration.py"
    - "apps/web/src/lib/api/contracts.ts"
    - "apps/web/src/lib/api/projects.ts"

key-decisions:
  - "Evidence count on relationships reflects all evidence attached to the source character record (per research assumption A3)"
  - "Unresolvable relationship targets get empty string target_record_id with default character type"
  - "Knowledge facts assemble from summary, roles, and relationship descriptions with text-based deduplication"

patterns-established:
  - "Relationship item pattern: source/target record IDs with resolved canonical names"
  - "Knowledge fact pattern: deterministic fact IDs from record_id + index"

requirements-completed: [REL-01, REL-02, KNOW-01]

# Metrics
duration: 5min
completed: 2026-04-13
---

# Phase 06 Plan 01: Relationship and Knowledge API Summary

**Structured relationship list endpoint with target ID resolution and knowledge fact assembly from character attributes**

## Performance

- **Duration:** 5 min
- **Started:** 2026-04-13T14:43:20Z
- **Completed:** 2026-04-13T14:48:45Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments
- Backend exploration API extended with structured relationship data including resolved target record IDs
- Character detail response now includes relationships array and knowledgeFacts array
- Project-wide relationship list endpoint with shared filter support (character, section, spoilerBoundary)
- TypeScript contracts and API function ready for Plan 02 frontend consumption
- 6 new tests covering relationship listing, target resolution, knowledge facts, filters, and edge cases

## Task Commits

Each task was committed atomically:

1. **Task 1 RED: Failing tests** - `95ec18d` (test)
2. **Task 1 GREEN: Schemas and service functions** - `5527d16` (feat)
3. **Task 2: FastAPI endpoint and TypeScript contracts** - `6fcdb0e` (feat)

## Files Created/Modified
- `services/api/app/schemas/projects.py` - Added ExplorationRelationshipItem, ExplorationKnowledgeFact, ExplorationRelationshipListResponse schemas; extended ExplorationCharacterDetailResponse
- `services/api/app/services/project_exploration.py` - Added _resolve_target_record_id, _build_relationship_items, _build_knowledge_facts, list_project_exploration_relationships, list_project_exploration_relationships_response
- `services/api/app/api/projects.py` - Added GET /exploration/relationships endpoint
- `services/api/tests/services/test_project_exploration.py` - Added 6 new test functions for relationships and knowledge facts
- `apps/web/src/lib/api/contracts.ts` - Added ExplorationRelationshipItem, ExplorationRelationshipListResponse, ExplorationKnowledgeFact interfaces; extended ExplorationCharacterDetailResponse
- `apps/web/src/lib/api/projects.ts` - Added getProjectExplorationRelationships API function

## Decisions Made
- Evidence count on relationship items reflects all evidence for the source character (not per-relationship evidence), consistent with research assumption A3
- Unresolvable relationship targets receive empty string targetRecordId and default "character" type, allowing the frontend to still display the target name
- Knowledge facts are assembled from three sources: summary, roles, and relationship descriptions, with string-based deduplication

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
- 5 pre-existing test failures in curation tests (unrelated to this plan's changes) - confirmed by running tests before and after changes with identical failure set

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All API endpoints ready for Plan 02 frontend components (Relationships tab, character detail relationship/knowledge sections)
- TypeScript types and API function aligned with backend response shapes
- No blockers for Plan 02 execution

## Self-Check: PASSED

All 7 files verified present. All 3 task commits verified in git log.

---
*Phase: 06-relationship-knowledge-views*
*Completed: 2026-04-13*
