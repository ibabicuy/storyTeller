---
phase: 11-arc-crud-api
plan: 03
subsystem: api
tags: [fastapi, router, arc, crud, endpoints]

# Dependency graph
requires:
  - phase: 11-02
    provides: schemas/arcs.py and repositories/arcs.py — imported directly by the new router
  - phase: 11-01
    provides: 10 test stubs in test_project_arcs.py — all must go green in this plan

provides:
  - FastAPI arc router with 7 endpoints registered in main.py (ARC-04, ARC-05, ARC-06)
  - Full arc CRUD API surface: create, list, get, update, delete arc; add/remove events from arcs

affects:
  - main.py — arcs_router imported and registered alongside projects_router and retrieval_router

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Router is a thin mapping layer — no session.commit() in router; repository commits internally
    - _serialize_arc uses selectinload-aware get_arc (detail); _serialize_arc_list_item uses list_arcs (lightweight, eventCount only)
    - delete_arc_endpoint returns Response(status_code=204) with no body for full-resource deletion
    - ArcEventAlreadyMember caught and mapped to HTTP 409 Conflict to prevent 500 on duplicate membership
    - _check_project_or_404 helper enforces project existence before any arc operation

key-files:
  created:
    - services/api/app/api/arcs.py
  modified:
    - services/api/app/main.py

key-decisions:
  - "Router prefix /api/projects shared with projects router — FastAPI deduplicates by route specificity, no conflict"
  - "Tags arcs (not projects) to keep OpenAPI grouped separately from project endpoints"
  - "_serialize_arc builds camelCase dict for model_validate then model_dump(by_alias=True) — consistent with schema aliasing pattern"
  - "arcs_router registered after retrieval_router in main.py, preserving existing router registration order"

# Metrics
duration: 15min
completed: 2026-05-08
---

# Phase 11 Plan 03: Arc Router and main.py Registration Summary

**FastAPI arc router (7 endpoints) registered in main.py; all 10 test stubs pass green; full suite (80 tests) clean**

## Performance

- **Duration:** ~15 min
- **Completed:** 2026-05-08
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Created `services/api/app/api/arcs.py` with 7 endpoints covering full arc CRUD (ARC-04, ARC-05, ARC-06)
- GET /arcs returns lightweight ArcListItemResponse (eventCount only, no event objects)
- POST /arcs returns full ArcResponse at 201 Created; origin always 'manual'
- GET /arcs/{arc_id} returns ArcResponse with full event list (canonical_name, chronological_order)
- PATCH /arcs/{arc_id} returns ArcResponse with updated fields; uses model_fields_set for partial update semantics
- DELETE /arcs/{arc_id} returns 204 No Content with empty body; cascade handles arc_event cleanup
- POST /arcs/{arc_id}/events returns full ArcResponse at 200; 409 on duplicate membership
- DELETE /arcs/{arc_id}/events/{event_id} returns full ArcResponse at 200 with remaining events
- Registered arcs_router in main.py with import and include_router call
- All 10 tests in test_project_arcs.py pass green (10/10)
- Full pytest suite: 80 passed, 0 failed (no regressions to existing tests)
- 7 arc routes confirmed via route inspection of the FastAPI app

## Task Commits

1. **Task 1: Create arc router (api/arcs.py) with 7 endpoints** - `06b938a`
2. **Task 2: Register arc router in main.py and run full test suite** - `f175c37`

## Files Created/Modified

- `services/api/app/api/arcs.py` — 7-endpoint arc router with serialization helpers and session dependency (220 lines)
- `services/api/app/main.py` — added arcs_router import and include_router call (2-line change)

## Decisions Made

- Router prefix `/api/projects` shared with projects_router — FastAPI resolves route specificity correctly; this mirrors how retrieval.py is also scoped under `/api/projects/{project_id}`.
- Tags set to `["arcs"]` (not `"projects"`) to keep OpenAPI grouped separately.
- `arcs_router` registered after `retrieval_router` in main.py, preserving existing order and matching plan requirements.

## Deviations from Plan

None — plan executed exactly as written. The exact router implementation from the plan's `<action>` block was used verbatim, including all helper functions, serialization helpers, and status codes.

The worktree environment required restoring `services/` files from HEAD (the soft reset left the working tree behind the commit), then re-creating the arc router file. This was a worktree setup detail, not a code deviation.

## Threat Surface Scan

The 7 new HTTP endpoints added to the FastAPI app are network surface. All threat mitigations from the plan's `<threat_model>` were verified in the implementation:

| Threat | Mitigation | Status |
|--------|-----------|--------|
| T-11-01: IDOR cross-project arc access | project_id passed to all repository calls; repository filters by project_id | Verified |
| T-11-02: IntegrityError as 500 on duplicate event membership | except ArcEventAlreadyMember → HTTPException(409) | Verified |
| T-11-03: Unbounded arc name input | Pydantic Field(min_length=1, max_length=200) in schemas (applied in Plan 02) | Verified |
| T-11-04: SQL injection via arc name/description | SQLAlchemy ORM parameterizes; no raw SQL in router | Verified |

No new endpoints, auth paths, file access patterns, or schema changes beyond what the plan specifies.

## Known Stubs

None. Both files contain complete, wired implementations. All 7 endpoints call real repository functions and return real serialized responses.

## Self-Check: PASSED

- `services/api/app/api/arcs.py` exists: FOUND
- `services/api/app/main.py` has arcs_router: FOUND
- Task 1 commit `06b938a`: FOUND
- Task 2 commit `f175c37`: FOUND
- Arc router import check: PASSED (Router OK: 7 routes)
- 10/10 arc tests: PASSED
- Full suite 80 tests: PASSED (0 failed)

---
*Phase: 11-arc-crud-api*
*Completed: 2026-05-08*
