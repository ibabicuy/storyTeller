---
phase: 2
phase_name: "ingestion-orchestration"
project: "storyTeller"
generated: "2026-05-13"
counts:
  decisions: 8
  lessons: 4
  patterns: 3
  surprises: 2
missing_artifacts:
  - "VERIFICATION.md"
  - "UAT.md"
---

# Phase 2 Learnings: ingestion-orchestration

## Decisions

### Separate Processing Run Table
Processing execution state lives in a dedicated processing_run table instead of overloading project or source_document rows.

**Rationale:** Keeps project identity and story content separate from pipeline execution concerns; allows multiple runs without creating duplicate projects.
**Source:** 02-01-PLAN.md, 02-ingestion-orchestration-01-SUMMARY.md

### Active Revision Pointer for Rerun Safety
Project.active_revision_id preserves the last successful output so failed or in-flight reruns do not displace visible project state.

**Rationale:** Users should never see partial or failed extraction results when a rerun is attempted.
**Source:** 02-01-PLAN.md, 02-ingestion-orchestration-01-SUMMARY.md

### 202 Accepted for Project Creation
Project creation now returns queued processing status with 202 Accepted instead of immediate overview payloads.

**Rationale:** Phase 2 requires asynchronous execution visibility from the moment of submission.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md

### Adapter-Based Normalization Pipeline
One backend normalization entrypoint with explicit adapters for text, DOCX/PDF (via Docling), and EPUB (dedicated adapter).

**Rationale:** Keeps the product as one ingestion path while isolating format-specific parser complexity behind stable interfaces.
**Source:** 02-02-PLAN.md, 02-ingestion-orchestration-02-SUMMARY.md

### FastAPI Lifespan Worker
In-process worker tied to FastAPI lifespan rather than BackgroundTasks or a separate worker service.

**Rationale:** Keeps Phase 2 deployment simple (single process) while maintaining proper startup/shutdown lifecycle hooks.
**Source:** 02-02-PLAN.md, 02-ingestion-orchestration-02-SUMMARY.md

### Worker Disabled Under Pytest
The ingestion worker only auto-starts outside pytest so backend tests keep stable queued-state assertions.

**Rationale:** Deterministic test behavior requires that queued runs stay queued until explicitly claimed in test code.
**Source:** 02-ingestion-orchestration-02-SUMMARY.md

### Overview as Ingestion Surface
Project creation stays on the canonical project API and returns overview data with embedded processing status instead of a separate ingestion dashboard.

**Rationale:** Avoids inventing a second UI surface; the project overview becomes the live ingestion monitor.
**Source:** 02-03-PLAN.md, 02-ingestion-orchestration-03-SUMMARY.md

### Compose-Aligned Local Dev Ports
Local development defaults aligned to ports 3001 (web), 8001 (API), 5433 (Postgres) with schema auto-recovery for incompatible dev Postgres state.

**Rationale:** Consistent port assignments reduce "works on my machine" failures and the auto-reset handles stale local volumes.
**Source:** 02-ingestion-orchestration-02-SUMMARY.md, 02-ingestion-orchestration-03-SUMMARY.md

---

## Lessons

### SQLAlchemy Stale Relationships After Enqueue
SQLAlchemy returned stale project relationships immediately after enqueue within the same session. Resolved by reloading queries with populate_existing=True and sorting run history deterministically.

**Context:** Discovered during Plan 01 when run status payloads showed outdated relationship data.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md

### Contract Changes Ripple to Adjacent Tests
Changing project creation from 201 Created to 202 Accepted broke existing Phase 1 tests. Adjacent tests had to be revised to assert the new contract.

**Context:** Plan 01 Task 2 discovered direct regressions in Phase 1 test expectations.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md

### Plan File Lists Can Miss Required Changes
Plan 01 did not list projects.py in files_modified, but API wiring was required to make the new contracts reachable via HTTP routes.

**Context:** Auto-fixed during Plan 01 execution as a blocking deviation.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md

### Compose Auto-Recovery for Dev Schema
STORYTELLER_DEV_AUTO_RESET_SCHEMA=1 was added so the compose API service auto-resets incompatible dev schema instead of crashing on stale local Postgres volumes.

**Context:** Discovered during Plan 02 when local Postgres volume had leftover Phase 1 schema that was incompatible.
**Source:** 02-ingestion-orchestration-02-SUMMARY.md

---

## Patterns

### FOR UPDATE SKIP LOCKED Queue Claims
Worker claims queued runs inside one transaction using PostgreSQL row-level locking to prevent duplicate execution.

**When to use:** Any in-process or multi-worker queue where exactly-once claim semantics are needed without an external message broker.
**Source:** 02-02-PLAN.md, 02-ingestion-orchestration-02-SUMMARY.md

### Status Serialization in Service Layer
Processing status and run history payloads built in a dedicated service (ingestion_status.py) so API handlers stay thin and one authoritative serializer serves all consumers.

**When to use:** Any domain where multiple HTTP handlers or background processes need consistent status/history output.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md

### Reruns Append Records Without Replacing Identity
Reruns create new processing_run records against the same canonical project identity. Run history is preserved in reverse-chronological order.

**When to use:** Any workflow where re-execution must not create duplicate entities or lose previous attempt history.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md

---

## Surprises

### Plan 01 Completed in 5 Minutes
Both backend contract tasks (11 files modified) completed in 5 minutes despite being the foundation for all Phase 2 execution work.

**Impact:** Well-scoped contract-first plans with clear test targets can execute remarkably fast.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md

### Deprecated FastAPI Startup Hook
Existing code used @app.on_event("startup") which is deprecated. Had to replace with lifespan implementation while preserving pytest table-reset behavior.

**Impact:** Minor migration effort, but the lifespan API is cleaner and supports proper async teardown.
**Source:** 02-ingestion-orchestration-01-SUMMARY.md
