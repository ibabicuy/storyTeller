---
phase: 11-arc-crud-api
plan: 02
subsystem: api
tags: [pydantic, sqlalchemy, repository, arc, crud, schemas]

# Dependency graph
requires:
  - phase: 10-arc-data-foundation
    provides: StoryArc and StoryArcEvent SQLAlchemy models with FK cascade behavior
  - phase: 11-01
    provides: 10 integration test stubs defining arc API acceptance contract

provides:
  - Pydantic v2 request/response schemas for all 7 arc CRUD operations (schemas/arcs.py)
  - SQLAlchemy 2.0 repository functions for arc CRUD with project-scoped queries (repositories/arcs.py)
  - ArcEventAlreadyMember and ArcEventNotFound exception classes for structured error propagation

affects:
  - 11-03-PLAN (arc router — imports schemas and repository functions defined here)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - CamelModel inheritance with Field(validation_alias, serialization_alias) for camelCase JSON
    - Repository commits internally (session.flush() + session.commit()); router never commits
    - selectinload(StoryArc.arc_events).selectinload(StoryArcEvent.event) for eager loading detail
    - selectinload(StoryArc.arc_events) only for list (eventCount from len(arc.arc_events))
    - IntegrityError on flush caught, session.rollback(), re-raise as ArcEventAlreadyMember
    - ORM session.delete(arc) for arc deletion so cascade="all, delete-orphan" fires on arc_events

key-files:
  created:
    - services/api/app/schemas/arcs.py
    - services/api/app/repositories/arcs.py
  modified: []

key-decisions:
  - "ArcUpdateRequest uses fields_set: set[str] parameter (caller passes request.model_fields_set) to distinguish field-not-provided from field-explicitly-set-to-None for description clearing"
  - "get_arc uses double selectinload (arc_events then event) to eagerly load NarrativeRecord fields needed for ArcEventResponse serialization, preventing DetachedInstanceError"
  - "ORM session.delete(arc) used (not raw DELETE statement) so SQLAlchemy ORM cascade=all,delete-orphan fires on arc_events relationship"
  - "add_event_to_arc raises ArcEventNotFound (not ValueError) when event not found in project, matching the named exception pattern"

# Metrics
duration: 12min
completed: 2026-05-08
---

# Phase 11 Plan 02: Arc Schemas and Repository Summary

**Pydantic v2 schemas (6 classes) and SQLAlchemy 2.0 repository (7 functions + 2 exceptions) for arc CRUD with project-scoped queries and structured error propagation**

## Performance

- **Duration:** ~12 min
- **Started:** 2026-05-08T13:30:00Z
- **Completed:** 2026-05-08T13:42:00Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Created `services/api/app/schemas/arcs.py` with 6 Pydantic v2 schema classes inheriting CamelModel
- All 6 schema classes importable with correct camelCase aliases via validation_alias/serialization_alias
- ArcCreateRequest and ArcUpdateRequest enforce name min_length=1, max_length=200 (empty string returns 422)
- Created `services/api/app/repositories/arcs.py` with 7 repository functions and 2 exception classes
- All arc DB lookups include `WHERE StoryArc.project_id == project_id` (no IDOR, T-11-01 mitigated)
- IntegrityError on duplicate event membership caught and re-raised as ArcEventAlreadyMember (T-11-02 mitigated)
- Name length validation via Pydantic Field enforced at parse time (T-11-03 mitigated)
- ORM parameterized queries throughout, no raw string interpolation (T-11-04 accepted/verified)
- Overall verification: `All imports OK` + `Name validation OK: ValidationError` as expected

## Task Commits

1. **Task 1: Create arc schemas (arcs.py)** - `9e37820`
2. **Task 2: Create arc repository (repositories/arcs.py)** - `f09eea4`

## Files Created/Modified

- `services/api/app/schemas/arcs.py` - 6 Pydantic v2 arc schema classes (51 lines)
- `services/api/app/repositories/arcs.py` - 7 repository functions + 2 exception classes (152 lines)

## Decisions Made

- `ArcUpdateRequest.fields_set` parameter approach chosen — caller passes `request.model_fields_set` to allow distinguishing "description not provided" (leave unchanged) vs "description explicitly set to None" (clear field). This is consistent with how the plan specified partial-update semantics.
- `get_arc` uses `selectinload(StoryArc.arc_events).selectinload(StoryArcEvent.event)` — chained selectinload loads the NarrativeRecord `canonical_name` and `chronological_order` fields eagerly, preventing DetachedInstanceError during serialization in the router.
- `ORM session.delete(arc)` used for arc deletion (not raw `DELETE` statement) so the SQLAlchemy relationship `cascade="all, delete-orphan"` fires and removes `StoryArcEvent` rows.
- `add_event_to_arc` raises `ArcEventNotFound` (not `ValueError`) when the event is not found in the project, providing a named exception the router can catch and map to HTTP 404.

## Deviations from Plan

None - plan executed exactly as written. The exact implementation from the plan's `<action>` blocks was used verbatim.

## Threat Surface Scan

No new network endpoints, auth paths, file access patterns, or schema changes introduced. This plan is a pure data layer (no HTTP surface). All threat mitigations from the plan's `<threat_model>` were applied:

| Threat | Mitigation | Status |
|--------|-----------|--------|
| T-11-01: IDOR via arc_id without project filter | WHERE StoryArc.project_id == project_id in all 5+ arc lookups | Applied |
| T-11-02: IntegrityError as 500 on duplicate membership | try/except IntegrityError → ArcEventAlreadyMember | Applied |
| T-11-03: Unbounded arc name input | Field(min_length=1, max_length=200) in both name fields | Applied |
| T-11-04: SQL injection | SQLAlchemy ORM parameterizes all values | Verified (pattern used throughout) |

## Known Stubs

None. Both files contain complete, wired implementations. No hardcoded empty values, placeholder text, or unwired components.

## Self-Check: PASSED

- `services/api/app/schemas/arcs.py` exists: FOUND
- `services/api/app/repositories/arcs.py` exists: FOUND
- Task 1 commit `9e37820`: FOUND
- Task 2 commit `f09eea4`: FOUND
- Python import verification: PASSED (`All imports OK`)
- Name validation verification: PASSED (`Name validation OK: ValidationError`)

---
*Phase: 11-arc-crud-api*
*Completed: 2026-05-08*
