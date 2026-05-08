---
phase: 11-arc-crud-api
verified: 2026-05-08T00:00:00Z
status: passed
score: 4/4
overrides_applied: 0
re_verification: false
---

# Phase 11: Arc CRUD API — Verification Report

**Phase Goal:** Users can manage arcs programmatically — the full API surface for arc and event-membership operations is available and tested
**Verified:** 2026-05-08
**Status:** PASSED
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths (Roadmap Success Criteria)

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | A new named arc can be created for a project via API and retrieved in subsequent list calls | VERIFIED | `test_create_arc_returns_201_with_manual_origin` and `test_created_arc_appears_in_list` both pass; POST returns 201 with `origin='manual'`; GET list returns the arc by name |
| 2 | An event can be added to an arc and removed from it without affecting other arc memberships for that event | VERIFIED | `test_add_event_to_arc_returns_event_in_arc` and `test_remove_event_from_arc_leaves_other_memberships` both pass; remove returns 200 with remaining event intact; `test_event_can_belong_to_multiple_arcs_via_api` confirms multi-arc membership |
| 3 | An arc can be renamed and the new name is reflected in all subsequent reads | VERIFIED | `test_rename_arc_reflected_in_subsequent_reads` passes; PATCH 200 with new name; GET confirms new name persisted |
| 4 | An arc can be deleted and all its event-membership rows are removed with it | VERIFIED | `test_delete_arc_removes_event_memberships` passes; DELETE returns 204; subsequent GET returns 404; ORM cascade via `session.delete(arc)` ensures arc_events rows removed |

**Score:** 4/4 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `services/api/tests/api/test_project_arcs.py` | 10 named test stubs for arc CRUD API | VERIFIED | 10 test functions present (confirmed by `grep -c "^def test_"` = 10); all 10 PASS; file is 252 lines |
| `services/api/app/schemas/arcs.py` | Pydantic v2 request/response models for arc CRUD | VERIFIED | 6 classes (`grep -c "^class Arc"` = 6); all importable; camelCase aliases via validation_alias/serialization_alias; name length enforced with `min_length=1, max_length=200` |
| `services/api/app/repositories/arcs.py` | DB repository functions for arc CRUD | VERIFIED | 7 functions (`grep -c "^def "` = 7) + 2 exception classes; all importable; `StoryArc.project_id` filter appears 5 times; no bare `session.get(StoryArc, ...)`; IntegrityError caught and re-raised as `ArcEventAlreadyMember` |
| `services/api/app/api/arcs.py` | FastAPI router with 7 arc endpoints | VERIFIED | 7 route decorators confirmed; router exports `router` object; POST /arcs returns 201; DELETE /arcs/{arc_id} returns 204 with no body; 409 on duplicate event membership; no `session.commit()` in router |
| `services/api/app/main.py` | Router registration for arcs | VERIFIED | `from app.api.arcs import router as arcs_router` at line 9; `app.include_router(arcs_router)` at line 50; existing `projects_router` and `retrieval_router` preserved |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `tests/api/test_project_arcs.py` | `/api/projects/{project_id}/arcs` | `api_client.post/get/patch/delete` calls | WIRED | All 10 tests call real endpoints; confirmed by pattern match and test execution |
| `repositories/arcs.py` | `app.db.models.StoryArc` | `select(StoryArc).where(StoryArc.project_id == project_id)` | WIRED | `StoryArc.project_id` appears 5 times; every arc lookup is project-scoped |
| `repositories/arcs.py` | `sqlalchemy.exc.IntegrityError` | `try/except IntegrityError → raise ArcEventAlreadyMember` | WIRED | `IntegrityError` imported and caught in `add_event_to_arc`; re-raised as `ArcEventAlreadyMember` |
| `api/arcs.py` | `repositories/arcs.py` | `from app.repositories.arcs import create_arc, get_arc, ...` | WIRED | All 7 repository functions and 2 exception classes imported and used |
| `api/arcs.py` | `schemas/arcs.py` | `from app.schemas.arcs import ArcResponse, ...` | WIRED | All 5 schema classes imported; `_serialize_arc` and `_serialize_arc_list_item` use `model_validate` + `model_dump(by_alias=True)` |
| `main.py` | `api/arcs.py` | `app.include_router(arcs_router)` | WIRED | Import and include_router confirmed at lines 9 and 50 of main.py |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|----------|--------------|--------|--------------------|--------|
| `api/arcs.py` list endpoint | `arcs` from `list_arcs()` | `select(StoryArc).where(project_id=...)` DB query | Yes — SQLAlchemy SELECT with project filter | FLOWING |
| `api/arcs.py` create endpoint | `arc` from `create_arc()` | `session.add(StoryArc(...)); session.flush(); session.commit()` then `get_arc()` re-fetch | Yes — DB insert then SELECT | FLOWING |
| `api/arcs.py` get endpoint | `arc` from `get_arc()` | `select(StoryArc).where(id=arc_id, project_id=project_id)` with `selectinload` chain | Yes — DB SELECT with eager loading | FLOWING |
| `api/arcs.py` add_event endpoint | `arc` from `add_event_to_arc()` | `StoryArcEvent` insert guarded by IntegrityError; returns full arc via `get_arc()` | Yes — DB insert then re-fetch | FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| All 10 arc API tests pass | `.venv/bin/pytest tests/api/test_project_arcs.py -v` | `10 passed in 0.68s` | PASS |
| Full test suite no regressions | `.venv/bin/pytest --tb=no -q` | `80 passed in 1.49s` | PASS |
| Router has exactly 7 routes | `python -c "from app.api.arcs import router; print(len(router.routes))"` | `Router OK: 7 routes` | PASS |
| All schemas and repo functions importable | import check script | `All imports OK` | PASS |
| Name validation enforced | `ArcCreateRequest(name='')` raises exception | `Name validation OK: ValidationError` | PASS |

### Requirements Coverage

| Requirement | Source Plans | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| ARC-04 | 11-01, 11-02, 11-03 | User can create a named arc manually | SATISFIED | POST `/arcs` creates arc with `origin='manual'`; `test_create_arc_returns_201_with_manual_origin` and `test_created_arc_appears_in_list` pass |
| ARC-05 | 11-01, 11-02, 11-03 | User can add or remove events from any arc | SATISFIED | POST `/arcs/{arc_id}/events` (200) and DELETE `/arcs/{arc_id}/events/{event_id}` (200); membership isolation verified; duplicate returns 409 |
| ARC-06 | 11-01, 11-02, 11-03 | User can rename or delete an arc | SATISFIED | PATCH `/arcs/{arc_id}` (200); DELETE `/arcs/{arc_id}` (204 with cascade); both verified by passing tests |

**Orphaned requirements check:** REQUIREMENTS.md maps ARC-04, ARC-05, ARC-06 to Phase 11. All three are claimed by all three plans in this phase. No orphaned requirements.

### Anti-Patterns Found

| File | Pattern | Severity | Impact |
|------|---------|----------|--------|
| — | — | — | None found |

No TODO/FIXME/HACK comments, no empty implementations, no placeholder returns, no hardcoded empty data, no `session.commit()` in the router, no bare `session.get(StoryArc, arc_id)` bypassing project scope filter.

### Human Verification Required

None. All success criteria are programmatically verifiable and have been verified by the test suite and structural inspection.

### Gaps Summary

No gaps. All 4 roadmap success criteria are verified. All 5 artifacts exist, are substantive, wired, and carry real data. All 6 key links are active. All 3 requirements (ARC-04, ARC-05, ARC-06) are satisfied. The full test suite (80 tests) passes with no regressions.

---

_Verified: 2026-05-08T00:00:00Z_
_Verifier: Claude (gsd-verifier)_
