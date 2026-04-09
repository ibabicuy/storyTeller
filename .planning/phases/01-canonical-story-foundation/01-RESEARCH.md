# Phase 1: Canonical Story Foundation - Research

**Researched:** 2026-04-09
**Domain:** Canonical project persistence and evidence-first narrative data foundation
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

### Project creation flow
- **D-01:** Phase 1 should use a project-first flow, not an upload-first flow.
- **D-02:** Before attaching source material, the user should provide a project title and a short description.

### Evidence model
- **D-03:** The canonical model should start with rich provenance from day one rather than a minimal excerpt-only evidence layer.
- **D-04:** Source evidence should be treated as a first-class part of the foundation model so later extraction, review, and reprocessing phases do not need a schema reset.

### Persistence behavior
- **D-05:** Project state should autosave by default.
- **D-06:** Reopening a project should return the user to a default overview state rather than restoring the last-opened UI state.

### Story-to-project boundary
- **D-07:** Phase 1 should treat one project as one story.

### Claude's Discretion
- Exact field naming and schema shape for provenance records
- Exact autosave timing and implementation approach
- Default overview layout when reopening a project

### Deferred Ideas (OUT OF SCOPE)
None — discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| INGEST-01 | User can create a project by uploading a story file or pasting story text. [VERIFIED: codebase grep] | Use a project-first creation flow with `project` + `source_document` records and a single minimal source intake path in Phase 1; defer broad format support to Phase 2. [VERIFIED: codebase grep] |
| EXTRACT-04 | System stores supporting source evidence for extracted narrative records. [VERIFIED: codebase grep] | Model `source_document`, `source_span`, and `evidence_link` as first-class tables now so later extraction phases attach evidence without schema reset. [VERIFIED: codebase grep] |
| EXTRACT-05 | System preserves project data and extracted records across sessions. [VERIFIED: codebase grep] | Store project state in PostgreSQL with explicit revision metadata and reopen users into a default overview route instead of UI session restore. [VERIFIED: codebase grep] |
</phase_requirements>

## Summary

Phase 1 should establish the smallest durable slice of the product: a named story project, persisted source material, and an evidence model that later extraction phases can build on without migration drama. The roadmap and context are aligned that this phase is about canonical persistence and provenance, not about broad ingestion support, orchestration, or rich exploration UI. [VERIFIED: codebase grep]

The planning implication is important: implement a narrow vertical slice, not the whole eventual platform. Support the project-first flow, store one story per project, persist pasted text plus a minimal file-upload path, and build the canonical relational substrate for source spans and evidence links now. Do not pull Phase 2 concerns such as multi-format parsing breadth, processing-state orchestration, or rerun workflows into this phase. [VERIFIED: codebase grep] [CITED: https://www.postgresql.org/docs/current/] [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html]

**Primary recommendation:** Use `Next.js 16 App Router + FastAPI + Pydantic + SQLAlchemy + Alembic + PostgreSQL` for Phase 1, and scope the schema around `project`, `source_document`, `source_span`, `narrative_record`, `evidence_link`, and `revision` primitives. [CITED: https://nextjs.org/docs/app/getting-started/installation] [CITED: https://fastapi.tiangolo.com/release-notes/] [CITED: https://docs.pydantic.dev/latest/why/] [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html] [CITED: https://alembic.sqlalchemy.org/autogenerate.html] [CITED: https://www.postgresql.org/docs/current/]

## Project Constraints (from AGENTS.md)

- MVP scope must stay focused on story ingestion, exploration, visualization, and manual correction. [VERIFIED: codebase grep]
- v1 is optimized for fans and lore explorers first. [VERIFIED: codebase grep]
- The first roadmap assumes a browser-first web product. [VERIFIED: codebase grep]
- This repo currently has no product implementation code or established app conventions, so Phase 1 can define the initial structure. [VERIFIED: codebase grep]

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Next.js | 16.x | Browser-first app shell, routing, server rendering, and the default overview/project routes. | The current App Router install docs are for the Next.js 16 documentation set and require Node `>=20.9`, which fits the planned browser-first product shape. [CITED: https://nextjs.org/docs/app/getting-started/installation] |
| React | 19.2 | UI runtime for project creation, overview, and autosave-capable editor surfaces. | React’s official versions page currently lists `v19.2`, which matches the existing project research and Next.js 16 direction. [CITED: https://react.dev/versions] |
| TypeScript | 5.9.x | Shared typing across project form payloads, evidence DTOs, and UI state. | The project stack research already locked TypeScript into the recommended stack, and Phase 1 benefits from typed project/evidence contracts immediately. [VERIFIED: codebase grep] |
| FastAPI | 0.135.3 | Backend HTTP API for project creation, project retrieval, source persistence, and autosave. | FastAPI release notes show `0.135.3` on 2026-04-01, and the framework remains the project’s chosen typed Python API layer. [CITED: https://fastapi.tiangolo.com/release-notes/] [VERIFIED: codebase grep] |
| Pydantic | 2.12.x | Canonical request/response and domain validation for evidence-first narrative records. | PyPI shows the stable `2.12` line and FastAPI’s recent releases explicitly require `pydantic >=2.9.0`. [CITED: https://pypi.org/project/pydantic/] [CITED: https://fastapi.tiangolo.com/release-notes/] |
| SQLAlchemy | 2.0.44 | ORM and relational mapping for projects, documents, spans, evidence links, and revisions. | PyPI shows `2.0.44`, and the current SQLAlchemy docs use typed Declarative mappings with `Mapped` and `mapped_column`, which fits a schema-heavy foundation phase. [CITED: https://pypi.org/project/SQLAlchemy/2.0.44/] [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html] |
| Alembic | 1.18.4 | Migration system for canonical schema evolution from the first table forward. | Alembic’s current docs are `1.18.4`, and autogenerate support is the standard way to manage SQLAlchemy-backed schema evolution instead of hand-written SQL drift. [CITED: https://alembic.sqlalchemy.org/autogenerate.html] [CITED: https://pypi.org/project/alembic/1.17.1/] |
| PostgreSQL | 18.3 | Source-of-truth persistence for projects, source documents, evidence, and reopened sessions. | PostgreSQL’s current docs announce `18.3` as the current release, which gives a stable relational system of record for canonical narrative data and revision history. [CITED: https://www.postgresql.org/docs/current/] |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Zod | 4.1.x | Browser-side validation for the project creation form and autosave payloads. | npm shows the current stable 4.1 line; use it to keep client-side validation aligned with typed payloads before requests hit the API. [CITED: https://www.npmjs.com/package/zod] |
| npm | 11.12.1 | Available local package manager fallback for scaffolding the frontend. | `npm` is installed locally, while `pnpm` is not, so Phase 1 can still scaffold and run a Next.js app immediately if the planner does not want a tool-install Wave 0. [VERIFIED: codebase grep] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Normalized evidence tables | JSON blobs on narrative records | Faster initially, but the local pitfalls research explicitly calls opaque JSON canonical state a debt pattern because it is hard to diff, validate, migrate, and edit safely. [VERIFIED: codebase grep] |
| PostgreSQL in Phase 1 | SQLite for initial persistence | SQLite would reduce setup friction, but it weakens alignment with the already-researched canonical store and risks Phase 2+ schema reset work. [VERIFIED: codebase grep] [ASSUMED] |
| Full Phase 2 ingestion stack | Minimal text/file intake in Phase 1 | Pulling Docling, Temporal, and broad file-format support into Phase 1 would violate the roadmap split between Phase 1 and Phase 2. [VERIFIED: codebase grep] |

**Installation:**
```bash
npm create next-app@latest web -- --ts --app
python3 -m venv .venv
. .venv/bin/activate
pip install "fastapi==0.135.3" "pydantic>=2.12,<2.13" "SQLAlchemy==2.0.44" "alembic>=1.18,<1.19" "psycopg[binary]"
```

**Version verification:** `Next.js` docs were last updated on 2026-03-16 and require Node `20.9+`. `FastAPI 0.135.3` was published on 2026-04-01. PostgreSQL docs list `18.3` as current on 2026-02-26. `SQLAlchemy 2.0.44` was uploaded on 2025-10-10. PyPI shows the stable Pydantic `2.12` line. `Alembic 1.18.4` appears in the current PyPI release history dated 2026-02-10. npm shows the stable Zod `4.1` line. [CITED: https://nextjs.org/docs/app/getting-started/installation] [CITED: https://fastapi.tiangolo.com/release-notes/] [CITED: https://www.postgresql.org/docs/current/] [CITED: https://pypi.org/project/SQLAlchemy/2.0.44/] [CITED: https://pypi.org/project/pydantic/] [CITED: https://pypi.org/project/alembic/1.17.1/] [CITED: https://www.npmjs.com/package/zod]

## Architecture Patterns

### Recommended Project Structure

```text
apps/
├── web/                      # Next.js App Router UI for project creation and overview
packages/
├── schemas/                  # Shared TS types/Zod schemas for project/evidence payloads
services/
├── api/
│   ├── app/                  # FastAPI bootstrap
│   ├── domain/               # Project, source, evidence, revision models
│   ├── routes/               # Project/source HTTP endpoints
│   ├── persistence/          # SQLAlchemy models, sessions, repositories
│   └── migrations/           # Alembic env + revisions
```

This structure is consistent with the repo’s current “no app code yet” state and keeps the canonical domain isolated from later extraction/orchestration layers. [VERIFIED: codebase grep] [ASSUMED]

### Pattern 1: Project-First Creation Before Source Attachment

**What:** Create the `project` record first with title and description, then attach the initial source text or uploaded file metadata. [VERIFIED: codebase grep]
**When to use:** Always in Phase 1, because the user explicitly chose a project-first flow with title and description before source material. [VERIFIED: codebase grep]
**Example:**
```typescript
// Adapted from Next.js App Router route/action patterns.
// Source: https://nextjs.org/docs/app/getting-started/installation
type CreateProjectInput = {
  title: string;
  description: string;
  initialSource?: {
    kind: "pasted_text" | "uploaded_file";
    bodyText?: string;
    originalFilename?: string;
    mimeType?: string;
  };
};
```

### Pattern 2: Canonical Record + Evidence Link, Not Embedded Evidence Blobs

**What:** Model the narrative object and its evidence as separate but linked records: `narrative_record` or future typed tables, `source_span`, and `evidence_link`. [VERIFIED: codebase grep] [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html]
**When to use:** For every extracted or user-edited narrative assertion from day one, because the user chose rich provenance as foundational. [VERIFIED: codebase grep]
**Example:**
```python
# Adapted from SQLAlchemy 2.x typed Declarative mapping patterns.
# Source: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html
class Project(Base):
    __tablename__ = "project"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    title: Mapped[str]
    description: Mapped[str | None]
    documents: Mapped[list["SourceDocument"]] = relationship(back_populates="project")


class SourceDocument(Base):
    __tablename__ = "source_document"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id"))
    source_kind: Mapped[str]
    body_text: Mapped[str | None]
    project: Mapped["Project"] = relationship(back_populates="documents")
```

### Pattern 3: Autosave Writes Canonical State, Not Client-Only Draft State

**What:** Persist project metadata and source edits server-side on a short debounce so reopening does not depend on browser storage. [VERIFIED: codebase grep] [ASSUMED]
**When to use:** For title, description, and editable source text in Phase 1. [VERIFIED: codebase grep]
**Example:**
```typescript
// Source inspiration: https://www.npmjs.com/package/zod
const ProjectDraftSchema = z.object({
  title: z.string().min(1),
  description: z.string().max(2000).optional(),
  sourceText: z.string().optional(),
});
```

### Pattern 4: Reopen Into a Deterministic Overview Route

**What:** Reopen a project into `/projects/[id]` overview state, not a restored transient UI snapshot. [VERIFIED: codebase grep]
**When to use:** Always in Phase 1; the user explicitly rejected “restore last-opened UI state.” [VERIFIED: codebase grep]

### Anti-Patterns to Avoid

- **Phase-2-in-Phase-1 scope creep:** Do not implement broad format support, async workflow engines, or extraction pipelines here; roadmap traceability places those in Phase 2 and Phase 3. [VERIFIED: codebase grep]
- **Evidence as inline JSON only:** Do not store evidence solely inside narrative rows as opaque blobs; it undermines diffs, corrections, and later reprocessing. [VERIFIED: codebase grep]
- **Client-only autosave:** Do not treat browser state as persistence for reopened projects. [VERIFIED: codebase grep] [ASSUMED]
- **UI state restoration as persistence:** A default overview route is required; tab/scroll restoration is explicitly out of scope for this phase. [VERIFIED: codebase grep]

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Schema evolution | Manual SQL files and undocumented DB drift | Alembic migrations | Current Alembic docs make autogenerate the standard path for SQLAlchemy-backed schema change management. [CITED: https://alembic.sqlalchemy.org/autogenerate.html] |
| API/data validation | Ad hoc request parsing and dict validation | Pydantic models | Pydantic’s official guidance centers on type-hint-driven validation, which is exactly what a schema-heavy evidence model needs. [CITED: https://docs.pydantic.dev/latest/why/] |
| ORM relationships | Hand-maintained foreign-key glue code | SQLAlchemy typed Declarative mappings | SQLAlchemy’s current ORM docs use `Mapped`, `mapped_column`, and `relationship()` as the standard relational modeling pattern. [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html] |
| Frontend form validation | Custom string checks scattered across components | Zod schemas | Zod provides type-safe schema validation at the client boundary and is current on npm. [CITED: https://www.npmjs.com/package/zod] |
| Persistence fallback | Browser-only local storage for project truth | PostgreSQL-backed canonical project state | Phase 1 requires reopened projects with preserved extracted data across sessions; browser state is not sufficient for canonical persistence. [VERIFIED: codebase grep] |

**Key insight:** The “hard part” in this phase is not CRUD screens; it is choosing storage primitives that later extraction, correction, and reprocessing phases can extend without breaking user data. [VERIFIED: codebase grep] [ASSUMED]

## Common Pitfalls

### Pitfall 1: Solving INGEST-01 by implementing the whole ingestion pipeline

**What goes wrong:** Planning expands into PDF/DOCX/EPUB support, parsing workers, and processing-state orchestration, which belong to later phases and will slow Phase 1 without improving its actual requirement coverage. [VERIFIED: codebase grep]
**Why it happens:** `INGEST-01` mentions upload or paste, and it is easy to conflate that with the broader ingestion requirements mapped to Phase 2. [VERIFIED: codebase grep]
**How to avoid:** Implement a narrow project creation path with pasted text plus a minimal file attachment path, and explicitly defer broad format support and processing orchestration to Phase 2. [VERIFIED: codebase grep]
**Warning signs:** Plans mention Docling, Temporal, retry state, or file-type matrices inside Phase 1 tasks. [VERIFIED: codebase grep] [ASSUMED]

### Pitfall 2: Treating provenance as a later add-on

**What goes wrong:** The schema stores narrative objects first and adds evidence later, forcing a migration when Phase 3 extraction or Phase 4 correction work arrives. [VERIFIED: codebase grep]
**Why it happens:** Builders optimize for seeing a project page quickly instead of designing the evidence substrate first. [VERIFIED: codebase grep]
**How to avoid:** Add `source_document`, `source_span`, and `evidence_link` primitives in the first schema migration even if early narrative data is sparse. [VERIFIED: codebase grep] [ASSUMED]
**Warning signs:** There is no place to store offsets, source kind, extraction run reference, or future review metadata. [VERIFIED: codebase grep] [ASSUMED]

### Pitfall 3: Equating autosave with browser draft persistence

**What goes wrong:** Users appear to have autosave, but reopening from another session or cleared browser state loses project truth. [VERIFIED: codebase grep] [ASSUMED]
**Why it happens:** Client-side drafts are faster to ship than a debounced server mutation path. [ASSUMED]
**How to avoid:** Autosave to the server on a short debounce and treat browser state only as transient UX buffering. [VERIFIED: codebase grep] [ASSUMED]
**Warning signs:** The reopen flow depends on `localStorage`, or no server write happens until a final submit button. [ASSUMED]

## Code Examples

Verified patterns from official sources:

### Typed SQLAlchemy Relationship for Project → Source Documents
```python
# Adapted from SQLAlchemy 2.x relationship examples.
# Source: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html
class Project(Base):
    __tablename__ = "project"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    documents: Mapped[list["SourceDocument"]] = relationship(back_populates="project")


class SourceDocument(Base):
    __tablename__ = "source_document"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id"))
    project: Mapped["Project"] = relationship(back_populates="documents")
```

### Pydantic Schema for Canonical Project Input
```python
# Adapted from Pydantic BaseModel usage.
# Source: https://docs.pydantic.dev/latest/why/
class CreateProjectRequest(BaseModel):
    title: str
    description: str | None = None
    source_kind: Literal["pasted_text", "uploaded_file"] | None = None
    source_text: str | None = None
```

### Alembic-First Schema Evolution
```bash
# Source: https://alembic.sqlalchemy.org/autogenerate.html
alembic revision --autogenerate -m "create canonical story foundation"
alembic upgrade head
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Pages Router or client-only SPA bootstraps | Next.js App Router bootstraps with Node `20.9+` | Current docs updated 2026-03-16 | Phase 1 should start on App Router, not legacy Next setup. [CITED: https://nextjs.org/docs/app/getting-started/installation] |
| Unvalidated Python dict payloads | Pydantic-driven typed schemas | Stable current Pydantic 2 era | Canonical project/evidence payloads should be validated explicitly from the first endpoint. [CITED: https://docs.pydantic.dev/latest/why/] |
| Untyped SQLAlchemy declarative examples | Typed `Mapped[...]` + `mapped_column()` patterns | SQLAlchemy 2.x docs | Use the typed 2.x style so the initial domain model is future-proof. [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html] |

**Deprecated/outdated:**
- Legacy Next.js bootstrap assumptions tied to older Node minima are outdated; the current install docs require Node `20.9+`. [CITED: https://nextjs.org/docs/app/getting-started/installation]
- Planning PostgreSQL-backed canonical state around ad hoc SQL scripts is outdated relative to the standard SQLAlchemy + Alembic workflow. [CITED: https://alembic.sqlalchemy.org/autogenerate.html] [ASSUMED]

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | PostgreSQL should be used in Phase 1 even if local setup friction is higher than SQLite. | Standard Stack | Could add Wave 0 setup work or require a temporary local fallback. |
| A2 | Autosave should write directly to server-backed canonical state with a debounce rather than only persisting browser drafts. | Architecture Patterns | Could change API design and frontend mutation behavior. |
| A3 | A narrow upload path in Phase 1 can be satisfied without implementing the full multi-format ingestion stack. | Summary / Common Pitfalls | If the user expects rich file support immediately, Phase 1 scope would expand materially. |
| A4 | A small monorepo split of `apps/`, `packages/`, and `services/` is the cleanest initial structure for this repo. | Architecture Patterns | If the user prefers a different repo topology, Wave 0 scaffolding tasks would change. |

## Open Questions (RESOLVED)

1. **What is the minimum acceptable “upload a story file” path for Phase 1?**
   Resolution: Phase 1 should provide one real backend-backed file-upload path in addition to pasted text. The minimum acceptable version is a single-file upload that persists the uploaded file itself, or a durable backend storage reference to it, together with `original_filename`, `mime_type`, `byte_size`, and canonical `source_document` linkage. Broad multi-format parsing, progress orchestration, and file-type expansion stay in Phase 2. [VERIFIED: codebase grep] [ASSUMED]
   Planning impact: Plans must include a concrete upload contract and persistence path, not just file metadata capture. [ASSUMED]

2. **Should Phase 1 introduce a generic `narrative_record` table or only the evidence substrate?**
   Resolution: Phase 1 should create a thin generic `narrative_record` registry now. It should remain minimal, acting as a stable anchor for future extracted entities/events and their evidence links without prematurely locking Phase 3 typed record shapes. [VERIFIED: codebase grep] [ASSUMED]
   Planning impact: The migration and persistence plans should keep `narrative_record` as a lightweight forward-compatibility primitive while avoiding Phase 3 extraction behavior in this phase. [ASSUMED]

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Node.js | Next.js 16 scaffold | ✓ | `v25.9.0` | — |
| npm | Frontend scaffold/package install | ✓ | `11.12.1` | — |
| pnpm | Preferred package manager from project stack | ✗ | — | Use `npm` for Phase 1 or install `pnpm` in Wave 0. [VERIFIED: codebase grep] |
| Python | FastAPI/SQLAlchemy backend | ✓ | `3.9.6` | Upgrade to `>=3.10` before adopting the full recommended Python stack. [CITED: https://pypi.org/project/alembic/1.17.1/] [CITED: https://pypi.org/project/temporalio/] |
| uv | Preferred Python package manager from project stack | ✗ | — | Use `venv` + `pip` initially or install `uv` in Wave 0. [VERIFIED: codebase grep] |
| PostgreSQL CLI | Local canonical DB setup | ✗ | — | Provision Postgres via Docker or managed service. [VERIFIED: codebase grep] [ASSUMED] |
| Docker Compose | Local Postgres bring-up | ✓ | `v5.1.1` | — |
| Docker daemon access | Actually running local services | ✗ | Permission denied to local Docker socket | Fix Docker Desktop/socket access or use managed Postgres. [VERIFIED: codebase grep] |

**Missing dependencies with no fallback:**
- A reachable PostgreSQL instance is still required to execute the exact recommended Phase 1 persistence stack. [VERIFIED: codebase grep] [ASSUMED]

**Missing dependencies with fallback:**
- `pnpm` missing: use `npm` temporarily. [VERIFIED: codebase grep]
- `uv` missing: use `venv` + `pip` temporarily. [VERIFIED: codebase grep]
- Python too old for the broader planned Python stack: upgrade to 3.10+ before later phases that add newer tooling. [CITED: https://pypi.org/project/alembic/1.17.1/] [CITED: https://pypi.org/project/temporalio/]

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | None detected in repo; Wave 0 should add `pytest` for backend and Playwright for browser verification. [VERIFIED: codebase grep] [VERIFIED: codebase grep] |
| Config file | none — see Wave 0. [VERIFIED: codebase grep] |
| Quick run command | `pytest -q` for backend once scaffolded. [ASSUMED] |
| Full suite command | `pytest -q && npm exec playwright test` once scaffolded. [ASSUMED] |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| INGEST-01 | User can create a project from title/description plus pasted text or minimal file upload. [VERIFIED: codebase grep] | e2e + API integration | `npm exec playwright test tests/e2e/project-create.spec.ts` and `pytest tests/api/test_projects.py -q` [ASSUMED] | ❌ Wave 0 |
| EXTRACT-04 | Narrative records can retain linked evidence rows and source spans. [VERIFIED: codebase grep] | backend integration | `pytest tests/domain/test_evidence_links.py -q` [ASSUMED] | ❌ Wave 0 |
| EXTRACT-05 | Reopened project returns the same saved project/source data. [VERIFIED: codebase grep] | e2e + backend integration | `pytest tests/api/test_project_reopen.py -q` and `npm exec playwright test tests/e2e/project-reopen.spec.ts` [ASSUMED] | ❌ Wave 0 |

### Sampling Rate

- **Per task commit:** `pytest -q` once backend tests exist. [ASSUMED]
- **Per wave merge:** `pytest -q && npm exec playwright test` once both layers exist. [ASSUMED]
- **Phase gate:** Full suite green before `/gsd-verify-work`. [VERIFIED: codebase grep]

### Wave 0 Gaps

- [ ] `services/api/tests/conftest.py` — DB/session fixtures for canonical persistence tests. [ASSUMED]
- [ ] `services/api/tests/api/test_projects.py` — covers `INGEST-01` and `EXTRACT-05`. [ASSUMED]
- [ ] `services/api/tests/domain/test_evidence_links.py` — covers `EXTRACT-04`. [ASSUMED]
- [ ] `apps/web/tests/e2e/project-create.spec.ts` — covers the project-first creation flow. [ASSUMED]
- [ ] `apps/web/tests/e2e/project-reopen.spec.ts` — covers reopen into overview state. [ASSUMED]
- [ ] Framework install: `pip install pytest` and `npm install -D playwright`. [ASSUMED]

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | Phase 1 requirements do not mention authentication flows directly. [VERIFIED: codebase grep] |
| V3 Session Management | no | Reopen behavior in this phase is about persisted project data, not session restoration semantics. [VERIFIED: codebase grep] |
| V4 Access Control | yes | Enforce server-side project scoping on every project/source read and write, even if the first cut is single-user or stub-auth. [ASSUMED] |
| V5 Input Validation | yes | Validate request payloads with Pydantic server-side and Zod client-side. [CITED: https://docs.pydantic.dev/latest/why/] [CITED: https://www.npmjs.com/package/zod] |
| V6 Cryptography | no | Phase 1 does not require custom cryptographic features; use standard database and transport security later as infrastructure is introduced. [VERIFIED: codebase grep] [ASSUMED] |

### Known Threat Patterns for Phase 1 Stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Project ID enumeration or cross-project reads | Information Disclosure | Apply server-side ownership/scoping checks for every project/document query. [ASSUMED] |
| Malformed source payloads causing persistence corruption | Tampering | Strict schema validation and DB constraints on project/source/evidence tables. [CITED: https://docs.pydantic.dev/latest/why/] [CITED: https://www.postgresql.org/docs/current/] |
| Logging raw story text indiscriminately | Information Disclosure | Avoid full raw-text logging in request/exception telemetry. [VERIFIED: codebase grep] [ASSUMED] |
| Unsafely trusting uploaded file metadata | Tampering | Treat file metadata as untrusted input and store normalized server-side values. [ASSUMED] |

## Sources

### Primary (HIGH confidence)

- [VERIFIED: codebase grep] `.planning/phases/01-canonical-story-foundation/01-CONTEXT.md` - locked Phase 1 decisions and discretion areas.
- [VERIFIED: codebase grep] `.planning/REQUIREMENTS.md` - requirement text for `INGEST-01`, `EXTRACT-04`, and `EXTRACT-05`.
- [VERIFIED: codebase grep] `.planning/ROADMAP.md` - phase boundary, success criteria, and phase ordering.
- [VERIFIED: codebase grep] `.planning/research/STACK.md` - project-approved stack direction and later-phase tools to defer.
- [VERIFIED: codebase grep] `.planning/research/ARCHITECTURE.md` - canonical-record-plus-projections pattern and suggested build order.
- [VERIFIED: codebase grep] `.planning/research/PITFALLS.md` - evidence/provenance and schema debt pitfalls.
- [VERIFIED: codebase grep] `AGENTS.md` - project constraints and workflow guidance.
- [CITED: https://nextjs.org/docs/app/getting-started/installation] - current Next.js App Router install guidance and Node minimum.
- [CITED: https://react.dev/versions] - current React version page.
- [CITED: https://fastapi.tiangolo.com/release-notes/] - current FastAPI release status and Pydantic floor.
- [CITED: https://docs.pydantic.dev/latest/why/] - Pydantic validation rationale.
- [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html] - current SQLAlchemy typed relationship patterns.
- [CITED: https://alembic.sqlalchemy.org/autogenerate.html] - Alembic autogenerate workflow.
- [CITED: https://www.postgresql.org/docs/current/] - current PostgreSQL documentation set.
### Secondary (MEDIUM confidence)

- [CITED: https://pypi.org/project/pydantic/] - current stable Pydantic release listing.
- [CITED: https://pypi.org/project/SQLAlchemy/2.0.44/] - SQLAlchemy version verification.
- [CITED: https://pypi.org/project/alembic/1.17.1/] - Alembic release history showing 1.18.4 current and Python requirement context.
- [CITED: https://www.npmjs.com/package/zod] - Zod version verification.
- [CITED: https://pypi.org/project/temporalio/] - Python version requirement context for later planned tooling.

### Tertiary (LOW confidence)

- None. All core planning claims were either verified from project artifacts or cited from current official docs/package indexes. [VERIFIED: codebase grep]

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - The phase stack is mostly constrained by local project research plus current official docs for Next.js, FastAPI, SQLAlchemy, Alembic, Pydantic, and PostgreSQL. [VERIFIED: codebase grep] [CITED: https://nextjs.org/docs/app/getting-started/installation] [CITED: https://fastapi.tiangolo.com/release-notes/] [CITED: https://docs.sqlalchemy.org/en/21/orm/basic_relationships.html] [CITED: https://alembic.sqlalchemy.org/autogenerate.html] [CITED: https://www.postgresql.org/docs/current/]
- Architecture: HIGH - The phase boundary and local architecture research strongly agree that canonical persistence and provenance come before orchestration and broader extraction. [VERIFIED: codebase grep]
- Pitfalls: HIGH - The main risks are directly traceable to the local roadmap split and the existing pitfalls research on evidence-first modeling. [VERIFIED: codebase grep]

**Research date:** 2026-04-09
**Valid until:** 2026-05-09
