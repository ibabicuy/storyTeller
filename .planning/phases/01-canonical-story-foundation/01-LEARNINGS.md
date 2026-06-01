---
phase: 1
phase_name: "canonical-story-foundation"
project: "storyTeller"
generated: "2026-05-13"
counts:
  decisions: 8
  lessons: 4
  patterns: 4
  surprises: 2
missing_artifacts:
  - "VERIFICATION.md"
  - "UAT.md"
---

# Phase 1 Learnings: canonical-story-foundation

## Decisions

### Narrow Phase 1 Infrastructure
Kept the scaffold limited to PostgreSQL and omitted later-phase services like Neo4j, Temporal, or extraction workers.

**Rationale:** Phase 1 only needs project persistence; adding unneeded services would create setup overhead and scope creep before the core model is proven.
**Source:** 01-01-PLAN.md, 01-canonical-story-foundation-01-SUMMARY.md

### CamelCase External API with Backend Aliasing
Standardized the external Phase 1 API on camelCase across web and backend boundaries. Backend schemas stay snake_case internally but validate and serialize camelCase wire fields explicitly using Pydantic aliasing.

**Rationale:** One canonical wire format prevents cross-plan contract drift between the Next.js frontend and FastAPI backend.
**Source:** 01-02-PLAN.md, 01-canonical-story-foundation-02-SUMMARY.md

### Real Uploaded-File Persistence
Treated uploaded-file creation as a real persisted Phase 1 path with backend-managed storage, not a metadata-only placeholder contract.

**Rationale:** A metadata-only placeholder would defer real upload behavior to a later phase and risk contract changes when actual storage lands.
**Source:** 01-02-PLAN.md, 01-canonical-story-foundation-03-SUMMARY.md

### Centralized Overview Response Shaping
Overview payloads shaped in one service layer so create, upload, autosave, and reopen paths all return the same stable contract.

**Rationale:** Multiple independent payload constructors would drift and produce inconsistent reopen behavior.
**Source:** 01-03-PLAN.md, 01-canonical-story-foundation-03-SUMMARY.md

### Project-First Creation Flow
Both pasted text and single-file upload stay on one browser form with project metadata entered first.

**Rationale:** Keeps v1 creation simple and aligns with the project-first product decision (D-01, D-02).
**Source:** 01-04-PLAN.md, 01-canonical-story-foundation-04-SUMMARY.md

### Backend CORS for Local Development
Added CORS support for the local web origin instead of hiding API calls behind mock browser state.

**Rationale:** Real browser-to-API calls during development catch integration bugs early.
**Source:** 01-canonical-story-foundation-04-SUMMARY.md

### Deterministic Reopen from Backend
Reopening a project always fetches the overview from the backend route instead of restoring transient UI state like tabs, scroll positions, or selections.

**Rationale:** Transient state restoration is fragile and creates false expectations about session continuity.
**Source:** 01-05-PLAN.md, 01-canonical-story-foundation-05-SUMMARY.md

### Autosave Scoped to Description Edits First
Scoped autosave to description edits so the persisted revision flow exists without inventing Phase 1 source rehydration.

**Rationale:** Full source-text autosave would require rehydration logic not yet needed; description-only keeps the scope minimal.
**Source:** 01-canonical-story-foundation-05-SUMMARY.md

---

## Lessons

### Alembic Scaffold Requires Template Support Files
The plan named alembic.ini and env.py, but a usable Alembic scaffold also needs script.py.mako and a tracked versions/ directory.

**Context:** Discovered during Task 2 of Plan 01 when the Alembic setup was incomplete without the template file.
**Source:** 01-canonical-story-foundation-01-SUMMARY.md

### Python Version Requirement Gap
Local execution was blocked because the machine only had Python 3.9.6 while the backend requires >=3.11. Resolved by installing Homebrew python@3.12 and uv, rebuilding the venv.

**Context:** First attempt to run backend code during Plan 03 backend implementation.
**Source:** 01-canonical-story-foundation-03-SUMMARY.md

### Playwright Regex Precision Matters
The original create Playwright regex matched /projects/new too early instead of waiting for a real project detail route. Upload create spec also had an off-by-one byte expectation.

**Context:** Both issues surfaced during Plan 04 browser verification and required spec tightening.
**Source:** 01-canonical-story-foundation-04-SUMMARY.md

### Malformed JSON Needs Explicit 422 Handling
The new backend endpoint handling needed a follow-up fix so malformed JSON create payloads return FastAPI 422 validation responses instead of surfacing a raw Pydantic exception.

**Context:** Discovered during Plan 03 backend API implementation.
**Source:** 01-canonical-story-foundation-03-SUMMARY.md

---

## Patterns

### Failing-First Test Suite
Define test expectations before implementation; downstream plans turn tests green rather than rewriting expectations. Covers both backend pytest and browser Playwright specs.

**When to use:** Any multi-plan phase where contracts, schemas, or behavior need to be locked before implementation begins.
**Source:** 01-02-PLAN.md, 01-canonical-story-foundation-02-SUMMARY.md

### Root Scripts Coordinate Workspace
One monorepo entrypoint provides root commands for web:dev, web:test, api:test, db:migrate, and validate paths.

**When to use:** Any monorepo with multiple services/apps that need consistent developer workflow entry points.
**Source:** 01-canonical-story-foundation-01-SUMMARY.md

### Migration-First Database Setup
All canonical schema work flows through Alembic migrations rather than ad hoc SQL setup or manual drift.

**When to use:** Every phase that introduces or modifies database tables.
**Source:** 01-canonical-story-foundation-01-SUMMARY.md

### Browser Cache Only for Navigation Shortcuts
Recent project metadata cached locally for reopen navigation links, but never as the source of truth. Backend overview is always canonical.

**When to use:** Any client-side convenience cache that could be mistaken for authoritative project state.
**Source:** 01-canonical-story-foundation-04-SUMMARY.md

---

## Surprises

### Contract Work Took Much Longer Than Scaffold
Plan 01 (infrastructure scaffold) completed in 5 minutes. Plan 02 (contracts, migration, and failing-first tests) took 85 minutes despite being the same number of tasks.

**Impact:** Planning should budget more time for contract/test definition work than raw scaffolding, even though scaffolding feels like "more work."
**Source:** 01-canonical-story-foundation-01-SUMMARY.md, 01-canonical-story-foundation-02-SUMMARY.md

### Upload Byte Expectation Off-By-One
The upload create Playwright spec had an off-by-one byte expectation for the fixture content that didn't match actual payload size.

**Impact:** Minor test fix, but highlights that automated fixtures for binary/file content need exact byte verification during authoring.
**Source:** 01-canonical-story-foundation-04-SUMMARY.md
