---
phase: 05-exploration-ui
plan: 01
subsystem: api
tags: [fastapi, sqlalchemy, exploration, search, timeline, spoiler]
requires:
  - phase: 04-manual-curation
    provides: canonical-preferred narrative record overlays with evidence-linked detail payloads
provides:
  - shared backend exploration contracts for characters, timeline, and search
  - active-revision, canonical-preferred exploration read shaping
  - repository, service, and API tests for shared filters and spoiler boundaries
affects: [exploration-ui, api, ui, character-atlas, timeline]
tech-stack:
  added: [project exploration repository, exploration service layer, exploration API tests]
  patterns: [shared exploration read layer, spoiler-aware backend filtering]
key-files:
  created:
    - services/api/app/repositories/project_exploration.py
    - services/api/app/services/project_exploration.py
    - services/api/tests/api/test_project_exploration.py
    - services/api/tests/repositories/test_project_exploration.py
    - services/api/tests/services/test_project_exploration.py
  modified:
    - services/api/app/api/projects.py
    - services/api/app/schemas/projects.py
key-decisions:
  - "Phase 5 exploration reads reuse the canonical-preferred curation layer instead of inventing a second source-of-truth."
  - "Spoiler boundaries are enforced in the backend exploration read path before records are returned."
patterns-established:
  - "Shared exploration read layer: one query/filter model powers characters, timeline, and search."
  - "Search results report broad matched fields instead of collapsing to a single match type."
requirements-completed: [CHAR-01, TIME-01, TIME-03, TIME-04, EXP-01, EXP-02, EXP-04]
duration: 24min
completed: 2026-04-13
---

# Phase 5: Exploration UI Summary

**Backend exploration contracts for character browsing, timeline browsing, search, and spoiler-aware filtering layered over active-revision canonical project data**

## Performance

- **Duration:** 24 min
- **Started:** 2026-04-13T08:34:00Z
- **Completed:** 2026-04-13T08:58:00Z
- **Tasks:** 1
- **Files modified:** 11

## Accomplishments
- Added a dedicated backend exploration repository and service layer for characters, timeline items, and project-wide search.
- Exposed exploration endpoints for character cards, character detail, timeline reads, and shared search queries.
- Added repository, service, and API coverage for active-revision scope, canonical precedence, alias search, and spoiler-boundary filtering.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add shared exploration read contracts and endpoints** - `45eff8d` (feat)

## Files Created/Modified
- `services/api/app/repositories/project_exploration.py` - wraps canonical-preferred exploration reads on top of the curation layer.
- `services/api/app/services/project_exploration.py` - shapes character, timeline, search, and filter payloads.
- `services/api/app/schemas/projects.py` - adds shared exploration query and response contracts.
- `services/api/app/api/projects.py` - adds exploration routes for characters, timeline, and search.
- `services/api/tests/api/test_project_exploration.py` - verifies API contracts and spoiler filtering behavior.
- `services/api/tests/repositories/test_project_exploration.py` - verifies repository-level exploration reads.
- `services/api/tests/services/test_project_exploration.py` - verifies service-layer shaping and filtering behavior.
- `services/api/tests/__init__.py` and package `__init__.py` files - make duplicate test basenames collect cleanly under pytest packages.

## Decisions Made
- Reused curated-record precedence for Phase 5 exploration so character and event exploration reads stay aligned with corrected project data.
- Let search surface multiple `matchedOn` fields for the same record instead of forcing a single "best" match.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Fixed pytest collection conflicts for duplicate exploration test basenames**
- **Found during:** Task 1 (Add shared exploration read contracts and endpoints)
- **Issue:** Three new test files used the same basename in different directories, and pytest collected them as one flat module namespace.
- **Fix:** Added package `__init__.py` files under `services/api/tests/` and its `api`, `repositories`, and `services` subdirectories so collection becomes package-scoped.
- **Files modified:** `services/api/tests/__init__.py`, `services/api/tests/api/__init__.py`, `services/api/tests/repositories/__init__.py`, `services/api/tests/services/__init__.py`
- **Verification:** `cd services/api && .venv/bin/python -m pytest tests/api/test_project_exploration.py tests/services/test_project_exploration.py tests/repositories/test_project_exploration.py -q`
- **Committed in:** `45eff8d` (part of task commit)

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** No scope creep. The deviation was required to make the planned test coverage runnable.

## Issues Encountered

- A transient `.git/index.lock` blocked the first commit attempt. Retrying after the stale lock cleared was sufficient.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- The frontend now has stable backend contracts for character atlas data, character detail, timeline items, search, and shared exploration filters.
- Waves 2-4 can build on these endpoints, but the current worktree already contains uncommitted frontend edits in `apps/web/src/lib/api/projects.ts`, so web-phase execution should account for that local overlap carefully.

---
*Phase: 05-exploration-ui*
*Completed: 2026-04-13*
