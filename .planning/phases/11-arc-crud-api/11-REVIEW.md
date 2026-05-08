---
phase: 11-arc-crud-api
reviewed: 2026-05-08T00:00:00Z
depth: standard
files_reviewed: 5
files_reviewed_list:
  - services/api/app/api/arcs.py
  - services/api/app/main.py
  - services/api/app/repositories/arcs.py
  - services/api/app/schemas/arcs.py
  - services/api/tests/api/test_project_arcs.py
findings:
  critical: 0
  warning: 3
  info: 3
  total: 6
status: issues_found
---

# Phase 11: Code Review Report

**Reviewed:** 2026-05-08T00:00:00Z
**Depth:** standard
**Files Reviewed:** 5
**Status:** issues_found

## Summary

This phase introduces a full arc CRUD API including event-membership management. The implementation is generally clean: repository functions are well-scoped, the schema layer uses proper Pydantic validators, and the router correctly enforces project ownership before every arc operation. Test coverage hits the primary happy paths and key error cases (duplicate membership, not-found).

Three warnings were found: one logic bug where an invalid UUID in the request body produces a misleading 404 error, one silent no-op when a PATCH sends `name: null`, and one missing `status_code` declaration on the remove-event endpoint. Three info-level items cover duplicated session dependency code, a type annotation mismatch on `ArcEventAddRequest.event_id`, and `# type: ignore` suppression in the repository.

---

## Warnings

### WR-01: Invalid UUID in event body returns misleading "Arc not found" 404

**File:** `services/api/app/api/arcs.py:179-184`

**Issue:** `body.event_id` is declared as `str` in the schema. The endpoint manually calls `UUID(body.event_id)` and wraps it in a bare `except ValueError` that re-raises as HTTP 404 with the message "Arc not found". A client that sends a malformed UUID string (e.g. `{"eventId": "not-a-uuid"}`) receives a 404 with the wrong detail — the arc exists fine, the input was invalid. The correct status for malformed input is 422.

**Fix:** Declare `event_id` as `UUID` directly in `ArcEventAddRequest`, letting Pydantic validate and return 422 automatically. Then remove the `UUID()` cast and the `ValueError` catch in the endpoint:

```python
# schemas/arcs.py
class ArcEventAddRequest(CamelModel):
    event_id: UUID = Field(validation_alias="eventId", serialization_alias="eventId")
```

```python
# api/arcs.py — remove the ValueError catch entirely
arc = add_event_to_arc(
    session,
    project_id=project_id,
    arc_id=arc_id,
    event_id=body.event_id,  # already a UUID
)
```

---

### WR-02: PATCH with `name: null` is silently ignored

**File:** `services/api/app/repositories/arcs.py:72`

**Issue:** `ArcUpdateRequest` permits `name: str | None = Field(default=None, min_length=1)`. Pydantic does not apply `min_length` when the value is `None`, so `{"name": null}` passes schema validation. In the repository, line 72 guards with `if "name" in fields_set and name is not None`, meaning the field is in `fields_set` but the update is silently skipped. The client receives a 200 with the unchanged arc name — no indication that the payload was ignored.

**Fix:** Either (a) reject `null` at the schema level so Pydantic emits a 422, or (b) document the intentional silent-skip in a code comment. Option (a) is safer:

```python
# schemas/arcs.py
class ArcUpdateRequest(CamelModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
```

Since an arc name cannot be unset (required at creation), option (a) is already the intent — but the guard in the repository should be removed and the schema should enforce `name` as non-null if provided. The cleanest fix:

```python
# repository — remove the `and name is not None` condition since schema ensures it
if "name" in fields_set:
    arc.name = name  # name is guaranteed non-None by schema
```

---

### WR-03: `remove_event_from_arc_endpoint` has no `status_code` declaration

**File:** `services/api/app/api/arcs.py:197-220`

**Issue:** The DELETE `/arcs/{arc_id}/events/{event_id}` endpoint returns the full arc body at HTTP 200 (FastAPI default). This is intentional (returns the updated arc), but the decorator does not declare `status_code`, leaving the OpenAPI schema to show the default 200. The sibling `add_event_to_arc_endpoint` (line 166) has the same pattern. Both are inconsistent with the delete-arc endpoint, which does declare `status_code=204`.

More importantly, returning a body on a DELETE is unusual and undocumented. If this is the intended contract, the response model should be explicitly declared. If 204 (no body) is the intent, the implementation needs to change.

**Fix:** Add an explicit `status_code` and response model to make the contract clear:

```python
@router.delete(
    "/{project_id}/arcs/{arc_id}/events/{event_id}",
    status_code=status.HTTP_200_OK,
    response_model=ArcResponse,
)
```

Apply the same correction to `add_event_to_arc_endpoint` at line 166.

---

## Info

### IN-01: `get_session` dependency duplicated from projects router

**File:** `services/api/app/api/arcs.py:34-39`

**Issue:** The `get_session` generator function (lines 34-39) is a copy of the same pattern used in the projects router. This creates two maintenance points for the same logic. If session teardown behavior changes (e.g., rollback on exception), both copies must be updated.

**Fix:** Extract the session dependency to a shared location (e.g., `app/db/deps.py`) and import it in both routers:

```python
# app/db/deps.py
from app.db.session import get_db_session
from sqlalchemy.orm import Session

def get_session() -> Session:
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()
```

---

### IN-02: `ArcEventAddRequest.event_id` typed as `str` instead of `UUID`

**File:** `services/api/app/schemas/arcs.py:19`

**Issue:** `event_id: str` bypasses Pydantic's UUID validation. All other ID fields in the codebase use `UUID` at the type level. This field being `str` is the root cause of WR-01 above, but even if WR-01 is fixed by other means, the type annotation is still inconsistent with the rest of the schema layer.

**Fix:** See WR-01 fix — change field type to `UUID`.

---

### IN-03: `# type: ignore[return-value]` suppression in repository

**File:** `services/api/app/repositories/arcs.py:57, 126, 152`

**Issue:** Three calls to `get_arc(...)` are annotated with `# type: ignore[return-value]` because `get_arc` returns `StoryArc | None` but the caller expects `StoryArc`. The callers know the arc must exist (they just inserted or fetched it), but mypy cannot infer this. Suppressing the error hides type-safety.

**Fix:** Assert non-None before returning, which both satisfies mypy and provides a runtime safety net against unexpected DB state:

```python
# Example for create_arc (line 57)
arc = get_arc(session, project_id=project_id, arc_id=arc.id)
assert arc is not None, "Arc was just created but could not be re-fetched"
return arc
```

---

_Reviewed: 2026-05-08T00:00:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
