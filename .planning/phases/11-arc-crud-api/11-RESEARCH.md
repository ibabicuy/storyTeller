# Phase 11: Arc CRUD API - Research

**Researched:** 2026-05-08
**Domain:** FastAPI router authoring, Pydantic v2 schema design, SQLAlchemy 2.0 repository CRUD, project-scoped resource API patterns
**Confidence:** HIGH

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| ARC-04 | User can create a named arc manually | POST /api/projects/{project_id}/arcs endpoint; StoryArc model with origin='manual'; verified models exist [VERIFIED: models.py] |
| ARC-05 | User can add or remove events from any arc | POST /api/projects/{project_id}/arcs/{arc_id}/events + DELETE /api/projects/{project_id}/arcs/{arc_id}/events/{event_id}; StoryArcEvent composite PK pattern [VERIFIED: models.py] |
| ARC-06 | User can rename or delete an arc | PATCH /api/projects/{project_id}/arcs/{arc_id} (rename/description); DELETE /api/projects/{project_id}/arcs/{arc_id}; cascade delete of story_arc_event enforced by FK [VERIFIED: models.py] |

</phase_requirements>

---

## Summary

Phase 11 adds a CRUD API surface for story arcs and their event memberships. The codebase has a clear, consistent pattern for project-scoped API endpoints: a single `APIRouter` in `services/api/app/api/`, Pydantic v2 schemas in `services/api/app/schemas/`, and repository functions in `services/api/app/repositories/`. The existing `projects.py` router is large (690 lines) but well-organized; Phase 11 should follow the same structure while introducing a dedicated arc router file registered in `main.py`.

The schema (Phase 10) is fully in place: `story_arc` and `story_arc_event` tables exist with the correct FK cascade behaviors. SQLAlchemy models `StoryArc` and `StoryArcEvent` are live. The only work is adding the API layer (router, schemas, repository functions, tests) with no migration needed.

The two key edge-case decisions that must be locked before planning: (1) what HTTP status the API returns when an event is added to an arc it already belongs to (409 Conflict vs. silent 200 upsert), and (2) whether DELETE on an arc returns 204 No Content or 200 with the deleted arc. The codebase uses 200 for DELETE on relationships (returns updated parent resource), which is the precedent to follow.

**Primary recommendation:** Add `services/api/app/api/arcs.py` as a new router, `services/api/app/repositories/arcs.py` as a new repository, and `services/api/app/schemas/arcs.py` (or extend `projects.py`). Register the router in `main.py`. Test in `tests/api/test_project_arcs.py`.

---

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| FastAPI | pinned (transitive) | HTTP routing, dependency injection, OpenAPI | Already the project web framework [VERIFIED: main.py] |
| Pydantic v2 | pinned (transitive via FastAPI) | Request/response schema validation, camelCase aliasing | Used across all existing schemas [VERIFIED: schemas/projects.py] |
| SQLAlchemy | 2.0.49 | ORM queries, `select()`, `delete()` | Existing project ORM [VERIFIED: pyproject.toml] |
| pytest | 8.4.x | API integration tests via `TestClient` | Existing test framework [VERIFIED: tests/conftest.py] |
| FastAPI TestClient | (bundled with starlette) | In-process HTTP test client with automatic lifespan | Used in all existing API tests [VERIFIED: conftest.py] |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `from __future__ import annotations` | built-in | PEP 563 deferred evaluation (project standard) | All new .py files [VERIFIED: every existing .py file] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Dedicated `arcs.py` router | Adding endpoints to `projects.py` | `projects.py` is already 690 lines; a new file is cleaner and matches the `retrieval.py` precedent of splitting routers |
| Flat schemas in `projects.py` | Dedicated `schemas/arcs.py` | Schemas for arcs (ArcResponse, ArcCreateRequest, etc.) are arc-domain only — separate file keeps schema module focused |

**Installation:** No new packages required. All dependencies already in pyproject.toml.

---

## Architecture Patterns

### Existing Codebase Layout (verified)

```
services/api/app/
  api/
    projects.py          # 690-line router: /api/projects/** — the pattern to follow
    retrieval.py         # 165-line router: /api/projects/{id}/retrieval/search
  schemas/
    projects.py          # All request/response Pydantic models for projects.py
  repositories/
    projects.py          # CRUD DB functions for Project
    narrative_records.py # CRUD DB functions for NarrativeRecord
    project_curation.py  # CRUD DB functions for curated records
    project_exploration.py
    processing_runs.py
  services/
    arc_extraction.py    # Already exists (Phase 10); provides StoryArc/StoryArcEvent access
  db/
    models.py            # StoryArc, StoryArcEvent models verified here
  main.py                # Two routers registered: projects_router, retrieval_router
tests/api/
  test_project_curation_mutations.py  # Pattern: create project via API, seed DB, call endpoint
  test_project_curation_relationships.py  # DELETE pattern
```

### Pattern 1: Router Declaration and Registration
**What:** `APIRouter(prefix="/api/projects", tags=["projects"])` in a file under `app/api/`; registered in `main.py` with `app.include_router(...)`.
**When to use:** The arc router should use the same prefix since all arc endpoints are nested under project resources.
**Example:**

```python
# Source: services/api/app/api/projects.py (VERIFIED)
router = APIRouter(prefix="/api/projects", tags=["projects"])

# Source: services/api/app/main.py (VERIFIED)
from app.api.arcs import router as arcs_router
app.include_router(arcs_router)
```

### Pattern 2: Session Dependency
**What:** A local `get_session()` generator function using `get_db_session()` is defined in each router file and injected via `Depends(get_session)`.
**When to use:** Every endpoint that needs DB access.
**Example:**

```python
# Source: services/api/app/api/projects.py (VERIFIED)
from app.db.session import get_db_session

def get_session() -> Session:
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()

@router.get("/{project_id}/arcs")
def list_arcs(project_id: UUID, session: Session = Depends(get_session)):
    ...
```

### Pattern 3: Project-Scoped Resource Endpoints
**What:** All project-scoped resources use `/{project_id}` in the path. Project existence is verified before operating on child resources — returns 404 if project not found. The verification uses a helper (e.g., `_list_project_records_or_404`).
**When to use:** Every arc endpoint.
**Example:**

```python
# Source: services/api/app/api/projects.py lines 195-208 (VERIFIED)
def _check_project_or_404(project_id: UUID, session: Session) -> None:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
```

### Pattern 4: Pydantic CamelModel (project standard)
**What:** All request/response schemas inherit from `CamelModel` which sets `populate_by_name=True, extra="forbid"` and uses `Field(validation_alias="camelCase", serialization_alias="camelCase")` for camelCase JSON field names.
**When to use:** Every new Arc schema class.
**Example:**

```python
# Source: services/api/app/schemas/projects.py (VERIFIED)
class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

# New arc schemas follow this:
class ArcCreateRequest(CamelModel):
    name: str
    description: str | None = None

class ArcResponse(CamelModel):
    arc_id: str = Field(validation_alias="arcId", serialization_alias="arcId")
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    name: str
    description: str | None = None
    origin: str        # 'extracted' | 'manual'
    created_at: str = Field(validation_alias="createdAt", serialization_alias="createdAt")
    updated_at: str = Field(validation_alias="updatedAt", serialization_alias="updatedAt")
    event_ids: list[str] = Field(
        default_factory=list,
        validation_alias="eventIds",
        serialization_alias="eventIds",
    )
```

### Pattern 5: HTTP Status Codes in Use
**What:** Project observes specific HTTP status codes:
- `202 Accepted` — async ops (processing runs); NOT used for arc CRUD (arc ops are synchronous)
- `201 Created` — for POST that creates a resource (see `evidence-links` stub)
- `200 OK` — for GET, PATCH, DELETE that return data
- `204 No Content` — not used in existing codebase; DELETE returns 200 with data
- `404 Not Found` — project or resource missing
- `409 Conflict` — not used yet; needs decision for duplicate event-arc membership
**Example:**

```python
# Source: services/api/app/api/projects.py (VERIFIED)
@router.post("/{project_id}/evidence-links", status_code=status.HTTP_201_CREATED)  # 201 for create
@router.delete("/{project_id}/curation/characters/{record_id}/relationships/{relationship_id}",
    response_model=CuratedRecordDetailResponse)  # 200 with body for delete
```

**Recommendation for arc DELETE:** Return `204 No Content` (no body) — arcs are top-level resources being fully deleted, unlike relationships where the pattern returns the updated parent. This is cleaner and more RESTful for full-resource deletion. Use `Response(status_code=204)` pattern.

**Recommendation for duplicate event membership POST:** Return `409 Conflict` with a descriptive detail message. This is explicit and avoids hiding a no-op. Implementing as a pure INSERT that fails on the composite PK uniqueness constraint and catching `IntegrityError` is the simplest approach.

### Pattern 6: Repository Function Signatures
**What:** Repository functions are pure functions (not methods): they take `session: Session` as first arg, then keyword args. They return ORM objects or `None`. They do NOT commit — only `session.add()` + `session.flush()`. The calling endpoint or a wrapper commits.
**When to use:** All arc repository functions.
**Example:**

```python
# Source: services/api/app/repositories/projects.py (VERIFIED)
def create_project(session: Session, payload: CreateProjectInput) -> Project:
    ...
    session.add(project)
    session.flush()
    ...
    session.commit()
    return get_project(session, project.id)

# Note: projects.py commits in the repo; project_curation.py also commits internally.
# Arc repository should commit in each function (matching existing pattern).
```

### Pattern 7: SQLAlchemy 2.0 Query Style
**What:** All queries use `select()` + `session.execute().scalars()`. Never use `session.query()` (legacy 1.x style). Eager loading uses `selectinload()`.
**When to use:** All arc repository queries.
**Example:**

```python
# Source: services/api/app/repositories/projects.py (VERIFIED)
from sqlalchemy import select
from sqlalchemy.orm import selectinload

statement = (
    select(StoryArc)
    .options(selectinload(StoryArc.arc_events))
    .where(StoryArc.project_id == project_id)
    .order_by(StoryArc.created_at.asc())
)
arcs = list(session.execute(statement).scalars().all())
```

### Pattern 8: Test Structure for API Tests
**What:** Tests use `api_client` fixture from `conftest.py` (FastAPI `TestClient`). Tests call `api_client.post("/api/projects", ...)` to create a project, then direct DB seeding via `get_db_session()` for fixtures, then call the endpoint being tested.
**When to use:** All arc API tests.
**Example:**

```python
# Source: tests/api/test_project_curation_mutations.py (VERIFIED)
def test_something(api_client) -> None:
    created = _create_project(api_client)  # POST /api/projects
    project_id = UUID(created["projectId"])

    session = get_db_session()
    try:
        # seed data directly
        arc = StoryArc(project_id=project_id, name="Arc 1", origin="manual")
        session.add(arc)
        session.commit()
    finally:
        session.close()

    response = api_client.post(f"/api/projects/{project_id}/arcs/{arc.id}/events", ...)
    assert response.status_code == 201
```

### Anti-Patterns to Avoid
- **Committing in the router:** Router endpoints must not call `session.commit()` directly — commit belongs in the repository function (existing pattern).
- **Returning ORM objects directly:** Endpoints return `model.model_dump(by_alias=True)` or Pydantic `response_model=` — never raw SQLAlchemy objects.
- **`session.query()` style:** Use `select()` + `session.execute().scalars()` — the project uses SQLAlchemy 2.0 style exclusively [VERIFIED: all repositories].
- **Lazy loading after session close:** Load relationships eagerly with `selectinload` at query time; don't rely on lazy loads post-session.
- **Snake_case JSON fields in responses:** All JSON must use camelCase. Use `Field(validation_alias=..., serialization_alias=...)` on every non-trivially-named field.
- **Putting inline schemas in the router file:** The project pattern is `schemas/projects.py` for schema definitions, not inline in the router — follow this separation.

---

## API Surface Design

The following endpoint surface covers ARC-04, ARC-05, and ARC-06:

```
GET    /api/projects/{project_id}/arcs                              # list all arcs for project
POST   /api/projects/{project_id}/arcs                              # create a manual arc (ARC-04)
GET    /api/projects/{project_id}/arcs/{arc_id}                     # get single arc with events
PATCH  /api/projects/{project_id}/arcs/{arc_id}                     # rename/update arc (ARC-06)
DELETE /api/projects/{project_id}/arcs/{arc_id}                     # delete arc + cascade (ARC-06)
POST   /api/projects/{project_id}/arcs/{arc_id}/events              # add event to arc (ARC-05)
DELETE /api/projects/{project_id}/arcs/{arc_id}/events/{event_id}   # remove event from arc (ARC-05)
```

**URL design rationale:** Project-scoped (`/api/projects/{project_id}/arcs`) matches all existing endpoints. Event membership is a sub-resource of the arc (`/arcs/{arc_id}/events`). This mirrors the nested relationship pattern in `/{project_id}/curation/characters/{record_id}/relationships/{relationship_id}` [VERIFIED: projects.py].

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Cascade delete of story_arc_event | Manual DELETE loop | DB FK cascade (`ondelete="CASCADE"`) | Already configured on `story_arc_event.arc_id` FK; SQLAlchemy relationship `cascade="all, delete-orphan"` also set [VERIFIED: models.py] |
| Duplicate membership detection | Custom query + flag | Catch `IntegrityError` from composite PK violation | Composite PK `(arc_id, event_id)` guarantees uniqueness at DB level — just let the INSERT fail and translate to 409 |
| Project ownership validation | Complex auth check | `get_project(session, project_id)` + 404 | No auth layer yet (same as all existing endpoints); project existence check is sufficient |
| JSON serialization of arc fields | Custom serializer | `model.model_dump(by_alias=True)` | All existing endpoints use Pydantic's built-in alias serialization |

**Key insight:** The DB schema from Phase 10 already enforces all integrity constraints. The API layer is thin mapping code: validate input, call repository, serialize response.

---

## Cascade Behavior — Verified

From `services/api/app/db/models.py` (VERIFIED):

```python
class StoryArc(Base, TimestampMixin):
    arc_events: Mapped[list["StoryArcEvent"]] = relationship(
        back_populates="arc",
        cascade="all, delete-orphan",  # <-- ORM-level cascade
    )

class StoryArcEvent(Base):
    arc_id: Mapped[UUID] = mapped_column(
        ForeignKey("story_arc.id", ondelete="CASCADE"), primary_key=True  # <-- DB-level cascade
    )
    event_id: Mapped[UUID] = mapped_column(
        ForeignKey("narrative_record.id", ondelete="CASCADE"), primary_key=True
    )
```

**Confirmed:** Deleting a `StoryArc` row cascades to all `StoryArcEvent` rows at both the ORM and DB levels. No manual cleanup required in the delete arc repository function.

**Confirmed:** Deleting a `NarrativeRecord` (event) cascades to `StoryArcEvent` rows for that event. So "deleting an event that's in an arc" is automatically handled — the event's arc memberships vanish without needing a separate operation.

---

## Edge Case Analysis

### Re-adding an event already in an arc (duplicate membership)
**Recommendation:** Return `409 Conflict`.
- The `story_arc_event` table has a composite PK `(arc_id, event_id)` — any INSERT with an existing pair raises `sqlalchemy.exc.IntegrityError`.
- Catch `IntegrityError` in the repository and surface it as a custom exception, or catch it in the router and raise `HTTPException(status_code=409, detail="Event already in arc")`.
- Do NOT silently upsert — the caller should know the operation was a no-op.

### Deleting an event that is in one or more arcs
**No special handling needed.** The `story_arc_event.event_id` FK has `ondelete="CASCADE"`. When a `NarrativeRecord` (event) is deleted (via an existing event deletion endpoint if one is added in a later phase), the `story_arc_event` rows referencing it are automatically removed. The arc remains intact with one fewer event.

### Deleting an arc with no events
**Works correctly.** `CASCADE` on zero child rows is a no-op. No special case needed.

### PATCH with no changes
**Works correctly.** An empty PATCH body should return the current arc unchanged. Repository should accept `name: str | None` and `description: str | None = UNSET` (use sentinel or Pydantic's `model_fields_set`) to distinguish "field not provided" from "field explicitly set to None".

### Arc belonging to wrong project
**Must validate.** When fetching an arc by `arc_id`, include `WHERE story_arc.project_id = project_id` to prevent cross-project access. Do not rely on the arc_id being opaque.

---

## Common Pitfalls

### Pitfall 1: Missing project_id Filter on Arc Lookup
**What goes wrong:** `session.get(StoryArc, arc_id)` returns the arc regardless of project. A user can access or mutate arcs from another project.
**Why it happens:** Using `session.get()` (PK lookup only) instead of a `WHERE project_id = ?` query.
**How to avoid:** Always query with `select(StoryArc).where(StoryArc.id == arc_id).where(StoryArc.project_id == project_id)`.
**Warning signs:** Test that arc_id from project A cannot be accessed via project B's URL — should 404.

### Pitfall 2: IntegrityError Not Translated to 409
**What goes wrong:** Posting a duplicate event-arc membership crashes the endpoint with a 500 Internal Server Error.
**Why it happens:** The composite PK violation from the DB bubbles up as `sqlalchemy.exc.IntegrityError`, which FastAPI converts to 500.
**How to avoid:** In the repository (or router), wrap the INSERT in a try/except for `sqlalchemy.exc.IntegrityError` and re-raise as an application-level signal. The router catches it and returns `HTTPException(status_code=409)`.
**Warning signs:** Test: add same event to same arc twice — second call must return 409, not 500.

### Pitfall 3: Arc events Not Eagerly Loaded in Response
**What goes wrong:** The `ArcResponse` includes `event_ids`, but when the `StoryArc` object is returned from the repository, accessing `arc.arc_events` after session close triggers `DetachedInstanceError`.
**Why it happens:** SQLAlchemy lazy-loads relationships by default; if the session is closed before the data is accessed during serialization, the ORM can't load the relationship.
**How to avoid:** Use `selectinload(StoryArc.arc_events)` in the list/get query. Collect `event_ids` in the repository before closing session.
**Warning signs:** `MissingGreenlet` or `DetachedInstanceError` in serialization.

### Pitfall 4: Rename Sends Empty string as Name
**What goes wrong:** A PATCH with `{"name": ""}` sets the arc name to an empty string.
**Why it happens:** No validation on name length in the Pydantic model.
**How to avoid:** Add `Field(min_length=1, max_length=200)` to `name` in `ArcUpdateRequest`. Mirror the length limit from the LLM arc name validator (200 chars) [VERIFIED: arc_extraction.py `_LLMArcItem.name_max_length`].
**Warning signs:** Test that PATCH with `{"name": ""}` returns 422.

### Pitfall 5: Deleting an Extracted Arc
**What goes wrong:** A user deletes a `origin='extracted'` arc via the API, then re-processes — the arc comes back. User thinks they deleted it permanently.
**Why it happens:** Re-extraction only deletes `origin='extracted'` arcs and re-creates them. Manual deletion via API is not re-extraction-safe.
**How to avoid:** This is a product decision (not a bug), but the API should not block deletion of extracted arcs — the user is allowed to delete any arc. Document in API response that origin='extracted' arcs may be recreated on reprocessing. No code change needed, just awareness.
**Warning signs:** N/A — this is acceptable behavior.

### Pitfall 6: session.commit() Outside Repository
**What goes wrong:** The router endpoint calls `session.commit()` directly, breaking the pattern.
**Why it happens:** Forgetting that repository functions are expected to commit in this codebase (see `create_project`, `autosave_project`).
**How to avoid:** Commit inside repository functions. Router never calls `session.commit()`.
**Warning signs:** Code review: grep router file for `session.commit()`.

---

## Code Examples

### Arc repository — create arc

```python
# Source: pattern derived from create_project in repositories/projects.py (VERIFIED pattern)
from uuid import uuid4, UUID
from sqlalchemy.orm import Session
from app.db.models import StoryArc

def create_arc(
    session: Session,
    *,
    project_id: UUID,
    name: str,
    description: str | None,
) -> StoryArc:
    arc = StoryArc(
        id=uuid4(),
        project_id=project_id,
        name=name,
        description=description,
        origin="manual",  # API-created arcs are always manual
    )
    session.add(arc)
    session.flush()
    session.commit()
    return get_arc(session, project_id=project_id, arc_id=arc.id)
```

### Arc repository — list arcs with event_ids

```python
# Source: SQLAlchemy 2.0 selectinload pattern from repositories/projects.py (VERIFIED)
from sqlalchemy import select
from sqlalchemy.orm import selectinload

def list_arcs(session: Session, *, project_id: UUID) -> list[StoryArc]:
    return list(
        session.execute(
            select(StoryArc)
            .options(selectinload(StoryArc.arc_events))
            .where(StoryArc.project_id == project_id)
            .order_by(StoryArc.created_at.asc())
        ).scalars().all()
    )
```

### Arc repository — add event to arc (with 409 guard)

```python
# Source: pattern derived from models.py composite PK and IntegrityError handling
from sqlalchemy.exc import IntegrityError
from app.db.models import StoryArcEvent, NarrativeRecord

class ArcEventAlreadyMember(Exception):
    pass

class ArcEventNotFound(Exception):
    pass

def add_event_to_arc(
    session: Session,
    *,
    project_id: UUID,
    arc_id: UUID,
    event_id: UUID,
) -> StoryArc:
    # Verify arc belongs to project
    arc = _get_arc_or_none(session, project_id=project_id, arc_id=arc_id)
    if arc is None:
        raise ValueError("Arc not found")

    # Verify event belongs to project and is record_type='event'
    event = session.execute(
        select(NarrativeRecord)
        .where(NarrativeRecord.id == event_id)
        .where(NarrativeRecord.project_id == project_id)
        .where(NarrativeRecord.record_type == "event")
    ).scalar_one_or_none()
    if event is None:
        raise ArcEventNotFound("Event not found in project")

    membership = StoryArcEvent(arc_id=arc_id, event_id=event_id)
    session.add(membership)
    try:
        session.flush()
    except IntegrityError:
        session.rollback()
        raise ArcEventAlreadyMember("Event is already a member of this arc")
    session.commit()
    return get_arc(session, project_id=project_id, arc_id=arc_id)
```

### Router — arc delete endpoint

```python
# Source: HTTP status pattern from projects.py (VERIFIED); 204 is recommended for full-resource delete
from fastapi import Response

@router.delete("/{project_id}/arcs/{arc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_arc_endpoint(
    project_id: UUID,
    arc_id: UUID,
    session: Session = Depends(get_session),
) -> Response:
    _check_project_or_404(project_id, session)
    deleted = delete_arc(session, project_id=project_id, arc_id=arc_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
```

### Test — full arc lifecycle

```python
# Source: pattern from test_project_curation_mutations.py (VERIFIED)
def test_arc_create_and_list(api_client) -> None:
    created = _create_project(api_client)
    project_id = created["projectId"]

    response = api_client.post(
        f"/api/projects/{project_id}/arcs",
        json={"name": "The Fellowship's Journey", "description": "From Bag End to Rivendell."},
    )
    assert response.status_code == 201
    arc = response.json()
    assert arc["name"] == "The Fellowship's Journey"
    assert arc["origin"] == "manual"
    assert arc["arcId"] is not None

    list_response = api_client.get(f"/api/projects/{project_id}/arcs")
    assert list_response.status_code == 200
    assert any(a["arcId"] == arc["arcId"] for a in list_response.json())
```

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Cascade delete of arc events | Manual DELETE loop over `story_arc_event` | FK `ondelete="CASCADE"` + ORM `cascade="all, delete-orphan"` | Already configured in Phase 10 models [VERIFIED: models.py] |
| Duplicate membership check | Pre-flight SELECT before INSERT | Composite PK `IntegrityError` catch | DB enforces uniqueness; pre-flight SELECT has TOCTOU race; catch is canonical pattern |
| Cross-project arc access control | Auth middleware | `WHERE project_id = ?` in all arc queries | No auth layer yet; project-scoping via query is sufficient and matches all existing endpoints |
| Arc name length validation | Custom validator in router | Pydantic `Field(min_length=1, max_length=200)` | Matches existing `_LLMArcItem` validator; single declaration in schema |

---

## Pagination Patterns

**Existing pattern in codebase:** No pagination on any existing list endpoint. `list_projects`, `list_project_records`, etc. all return full lists. [VERIFIED: projects.py, narrative_records.py]

**Recommendation for Phase 11:** No pagination. Arc counts are bounded by story content (typically 5–100 per project). Returning all arcs in a single list response matches the existing project pattern and is sufficient for Phase 12's UI needs.

**If pagination becomes necessary (future):** Follow the `ExplorationQueryParams` model pattern — add query params as a `Depends()` dataclass.

---

## Schema Design

### New Pydantic models needed

```python
# Location: services/api/app/schemas/arcs.py (new file) or extend schemas/projects.py

class ArcCreateRequest(CamelModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None

class ArcUpdateRequest(CamelModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None  # None = clear description

class ArcEventAddRequest(CamelModel):
    event_id: str = Field(validation_alias="eventId", serialization_alias="eventId")

class ArcEventResponse(CamelModel):
    event_id: str = Field(validation_alias="eventId", serialization_alias="eventId")
    canonical_name: str = Field(validation_alias="canonicalName", serialization_alias="canonicalName")
    chronological_order: int | None = Field(
        default=None,
        validation_alias="chronologicalOrder",
        serialization_alias="chronologicalOrder",
    )

class ArcResponse(CamelModel):
    arc_id: str = Field(validation_alias="arcId", serialization_alias="arcId")
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    name: str
    description: str | None = None
    origin: str        # 'extracted' | 'manual'
    created_at: str = Field(validation_alias="createdAt", serialization_alias="createdAt")
    updated_at: str = Field(validation_alias="updatedAt", serialization_alias="updatedAt")
    events: list[ArcEventResponse] = Field(default_factory=list)

class ArcListItemResponse(CamelModel):
    arc_id: str = Field(validation_alias="arcId", serialization_alias="arcId")
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    name: str
    description: str | None = None
    origin: str
    event_count: int = Field(validation_alias="eventCount", serialization_alias="eventCount")
    created_at: str = Field(validation_alias="createdAt", serialization_alias="createdAt")
    updated_at: str = Field(validation_alias="updatedAt", serialization_alias="updatedAt")
```

**Decision on event representation:** `ArcResponse` (detail) includes full event objects with `canonical_name` and `chronological_order` so Phase 12 UI can render arc event lists without a second API call. `ArcListItemResponse` includes only `event_count` to keep the list response lightweight.

---

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 8.4.x |
| Config file | `services/api/pyproject.toml` (`[tool.pytest.ini_options]`) |
| Quick run command | `cd services/api && .venv/bin/pytest tests/api/test_project_arcs.py -x` |
| Full suite command | `cd services/api && .venv/bin/pytest` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| ARC-04 | POST /arcs creates a manual arc with given name | integration | `pytest tests/api/test_project_arcs.py::test_create_arc_returns_201_with_manual_origin -x` | Wave 0 |
| ARC-04 | Created arc appears in GET /arcs list | integration | `pytest tests/api/test_project_arcs.py::test_created_arc_appears_in_list -x` | Wave 0 |
| ARC-05 | POST /arcs/{arc_id}/events adds event to arc | integration | `pytest tests/api/test_project_arcs.py::test_add_event_to_arc_returns_event_in_arc -x` | Wave 0 |
| ARC-05 | DELETE /arcs/{arc_id}/events/{event_id} removes event without affecting other memberships | integration | `pytest tests/api/test_project_arcs.py::test_remove_event_from_arc_leaves_other_memberships -x` | Wave 0 |
| ARC-05 | Adding event already in arc returns 409 | integration | `pytest tests/api/test_project_arcs.py::test_add_duplicate_event_returns_409 -x` | Wave 0 |
| ARC-06 | PATCH /arcs/{arc_id} renames arc | integration | `pytest tests/api/test_project_arcs.py::test_rename_arc_reflected_in_subsequent_reads -x` | Wave 0 |
| ARC-06 | DELETE /arcs/{arc_id} removes arc and all event memberships | integration | `pytest tests/api/test_project_arcs.py::test_delete_arc_removes_event_memberships -x` | Wave 0 |
| SC-2 | Event can belong to multiple arcs (membership not exclusive) | integration | `pytest tests/api/test_project_arcs.py::test_event_can_belong_to_multiple_arcs_via_api -x` | Wave 0 |
| SC-4 | Arc not found returns 404 | integration | `pytest tests/api/test_project_arcs.py::test_arc_not_found_returns_404 -x` | Wave 0 |
| SC-4 | Project not found returns 404 | integration | `pytest tests/api/test_project_arcs.py::test_project_not_found_returns_404 -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `cd services/api && .venv/bin/pytest tests/api/test_project_arcs.py -x`
- **Per wave merge:** `cd services/api && .venv/bin/pytest`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `tests/api/test_project_arcs.py` — all 10 test stubs listed above
- [ ] `tests/api/__init__.py` — already exists [VERIFIED: test file list]

---

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | No auth layer yet — same accepted risk as all Phase 1–10 endpoints |
| V3 Session Management | no | — |
| V4 Access Control | partial | Project-scoping via `WHERE project_id = ?` in all arc queries — prevents cross-project access without auth |
| V5 Input Validation | yes | Pydantic `Field(min_length=1, max_length=200)` on arc name; description has no hard length limit (reasonable: Text column, no DoS concern at this scale) |
| V6 Cryptography | no | — |

### Known Threat Patterns for this Stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Cross-project arc access (IDOR) | Elevation of Privilege | `WHERE story_arc.project_id = project_id` in every arc query; 404 returned (not 403) to avoid information disclosure [VERIFIED: existing endpoint pattern] |
| Unbounded arc name input | Denial of Service (slow writes) | `max_length=200` on `name` field in Pydantic schema |
| SQL injection via arc name/description | Tampering | SQLAlchemy ORM parameterizes all queries; no raw string interpolation |
| Mass event membership creation | Denial of Service | No explicit guard needed at Phase 11 scale; composite PK prevents exact duplicates; no batch endpoint |

---

## Environment Availability

Step 2.6 — External dependencies for Phase 11:

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| PostgreSQL | Integration tests (TestClient triggers `reset_all_tables`) | Runtime via Docker Compose | 18 (pgvector image) | SQLite (used automatically when STORYTELLER_DATABASE_URL not set) |
| pytest (venv) | Test execution | Available via `.venv/bin/pytest` | 8.4.x | — |

**Missing dependencies with no fallback:** None. Phase 11 adds only API layer code — no new external services.

**Note:** The SQLite fallback covers unit tests without Docker. The `reset_all_tables()` function handles both SQLite (model drop/create) and PostgreSQL (schema drop/create) [VERIFIED: session.py].

---

## Open Questions (RESOLVED)

1. **ArcUpdateRequest: should empty description clear the field or be a no-op?**
   - What we know: `description` is nullable in the model. PATCH is partial-update semantics.
   - What's unclear: If a PATCH sends `{"description": null}`, should it clear the description to NULL or ignore the field?
   - Recommendation: Use Pydantic `model_fields_set` to distinguish "not provided" from "explicitly null". If `description` is in `model_fields_set`, apply the value (including null). If not provided, leave unchanged. This is consistent with how `CuratedRecordUpdateRequest` handles nullable fields (all fields default to `None` and are only applied if not None — but that pattern never explicitly clears).
   - **RESOLVED:** Use `model_fields_set` — `{"description": null}` explicitly clears description to NULL; omitting the field leaves it unchanged.

2. **Arc event response in POST /events: return the arc or just 201?**
   - What we know: Existing POST endpoints return the full created/updated resource. `evidence-links` returns empty 201. The project precedent is to return data on mutations.
   - Recommendation: Return the full updated `ArcResponse` (with events) on POST /events and DELETE /events, similar to how relationship mutations return the full character detail. Status 200 for these sub-resource mutations.
   - **RESOLVED:** Return full `ArcResponse` at HTTP 200 for both POST and DELETE on `/events` sub-resource.

3. **Should the arc list response include event_ids or event count only?**
   - Recommendation: List endpoint returns `ArcListItemResponse` with `event_count` only (lightweight). Detail endpoint (`GET /arcs/{arc_id}`) returns `ArcResponse` with full event objects. Phase 12 UI can use the list for the arc sidebar and the detail for the arc panel.
   - **RESOLVED:** List endpoint returns `ArcListItemResponse` with `eventCount` only. Detail endpoint returns `ArcResponse` with full event objects (canonical_name + chronological_order).

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | All existing endpoints return 200 for DELETE of sub-resources (relationships); arc DELETE of top-level resource should return 204 | HTTP Status Codes section | Low — if project convention later standardizes on 204, a simple status code change; no data loss risk |
| A2 | No pagination needed for arc list — arc counts are bounded (5–100 per project) | Pagination Patterns section | Low — Phase 12 UI drives actual requirements; if arc counts unexpectedly grow, adding query params is backward-compatible |
| A3 | `ArcResponse` should include full event objects (name + chronological_order) rather than just IDs | Schema Design section | Medium — Phase 12 may only need IDs; but over-fetching at this scale is harmless and avoids a second API call |

---

## Sources

### Primary (HIGH confidence)
- `services/api/app/api/projects.py` — full router pattern, endpoint signatures, HTTP status codes, `get_session()` pattern, project-scoped resource pattern
- `services/api/app/main.py` — router registration pattern
- `services/api/app/schemas/projects.py` — `CamelModel` pattern, `Field(validation_alias=..., serialization_alias=...)` convention, all existing schema classes
- `services/api/app/db/models.py` — `StoryArc`, `StoryArcEvent` cascade behavior, composite PK, relationship definitions
- `services/api/app/repositories/projects.py` — repository function signatures, commit placement, `selectinload` usage
- `services/api/tests/conftest.py` — `api_client` fixture definition
- `services/api/tests/api/test_project_curation_mutations.py` — test structure: create project, seed DB, call endpoint
- `services/api/tests/api/test_project_curation_relationships.py` — DELETE test pattern
- `services/api/app/services/arc_extraction.py` — `MAX_ARCS=100`, name length validator (200 chars) — calibration reference
- `services/api/app/db/session.py` — `reset_all_tables()`, SQLite fallback behavior

### Secondary (MEDIUM confidence)
- `.planning/REQUIREMENTS.md` — ARC-04, ARC-05, ARC-06 definitions
- `.planning/ROADMAP.md` — Phase 11 success criteria and dependency chain
- `.planning/STATE.md` — Decisions: origin field semantics, manual vs extracted arc safety

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all libraries verified in existing files; no new dependencies
- Architecture patterns: HIGH — all patterns observed directly in the codebase; router structure, schema conventions, repository pattern all verified
- Edge case handling: HIGH — cascade behavior verified in models.py; IntegrityError pattern is standard SQLAlchemy
- Schema field names: MEDIUM — camelCase names for arc-specific fields (arcId, eventId, etc.) are consistent with existing patterns but are net-new field names not yet in the codebase

**Research date:** 2026-05-08
**Valid until:** 2026-06-08 (stable stack; FastAPI/SQLAlchemy/Pydantic APIs are stable; no external dependencies to drift)
