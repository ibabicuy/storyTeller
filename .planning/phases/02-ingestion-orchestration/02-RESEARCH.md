# Phase 02: ingestion-orchestration - Research

**Researched:** 2026-04-10
**Domain:** Durable ingestion orchestration on top of the existing FastAPI/PostgreSQL project foundation
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
### Input handling path
- **D-01:** Phase 2 should accept PDF, DOCX, EPUB, TXT, and pasted text through a single backend normalization pipeline.
- **D-02:** Support for all listed formats should be treated as a real best-effort Phase 2 capability, not a TXT-only core with provisional placeholders for richer formats.

### Processing model
- **D-03:** Ingestion should run asynchronously as background jobs rather than inline request/response work.
- **D-04:** The first execution boundary should use database-backed job records with an in-process worker loop inside the app rather than a separate worker service.

### Status visibility
- **D-05:** Users should see ingestion progress through polling-based status updates from the backend.
- **D-06:** Status should expose discrete pipeline stages such as `queued`, `normalizing`, `extracting`, `completed`, and `failed` rather than a single coarse running state.

### Reprocess semantics
- **D-07:** Reprocessing an existing project should create a new processing run, replace the active extracted output only after success, and retain run history.
- **D-08:** While a rerun is in progress, the project should keep showing the last successful output instead of blanking or switching to partial in-progress data.

### Failure handling
- **D-09:** If a run fails, the project and failed run record should be preserved, along with the last successful output when one exists.
- **D-10:** Users should see the failed stage plus a short error summary, not raw parser internals and not a generic failure with no context.

### Claude's Discretion
- Exact status field names and API payload shapes for processing runs
- Specific parser libraries or adapters chosen per document format
- Polling cadence and retry backoff behavior
- Exact representation of run history in the canonical model

### Deferred Ideas (OUT OF SCOPE)
- Separate worker service deployment
- Live push status updates with websockets or SSE
- Side-by-side comparison of multiple extraction outputs from different runs
- Rich raw parser error surfaces for end users
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| INGEST-02 | User can submit PDF, DOCX, EPUB, TXT, and pasted text as story inputs. | Single normalization interface, Docling-backed adapters for binary docs, EPUB/TXT adapters, MIME/extension allowlist, and durable source persistence. |
| INGEST-03 | User can see processing status for an uploaded story from ingestion through extraction completion. | `processing_run` model, discrete stage states, polling endpoint shape, worker stage transitions, and frontend polling pattern. |
| INGEST-04 | User can re-run story processing for an existing project without creating a duplicate project. | Separate run history from project identity, transactional activation of successful output only, and rerun-safe status semantics that preserve prior successful data. |
</phase_requirements>

## Summary

Phase 02 should add a Postgres-backed processing-run layer to the existing `Project` plus `SourceDocument` foundation instead of overloading `source_status` or creating a second ingestion root. [VERIFIED: codebase] The repo already persists one canonical source document per project, stores uploaded files on the backend, and exposes a stable overview route, so the orchestration layer should hang off that model as `processing_run` records plus run-linked revisions or extraction artifacts. [VERIFIED: codebase]

The correct first execution model is a database queue consumed by a single in-process worker loop started from FastAPI lifespan. [VERIFIED: phase context] FastAPI lifespan is the current startup/shutdown mechanism, and FastAPI background tasks are only request-attached post-response callbacks, which is weaker than the durability this phase needs. [CITED: https://fastapi.tiangolo.com/advanced/events/] [CITED: https://fastapi.tiangolo.com/tutorial/background-tasks/] Postgres row locking with `FOR UPDATE SKIP LOCKED` is explicitly suitable for queue-like consumers and avoids double-claiming work when multiple app processes exist later. [CITED: https://www.postgresql.org/docs/current/sql-select.html] SQLAlchemy exposes this through `with_for_update(skip_locked=True)`. [CITED: https://docs.sqlalchemy.org/en/21/orm/queryguide.html]

Format handling should be adapter-based behind one normalization interface. [VERIFIED: phase context] Docling is a strong fit for PDF and DOCX because its unified `DoclingDocument` carries structure and provenance, but the official package metadata only advertises PDF, DOCX, HTML, and Markdown-family formats; EPUB is not clearly documented there, so EPUB should use a dedicated adapter now rather than assuming Docling support. [CITED: https://pypi.org/project/docling/] [CITED: https://docling-project.github.io/docling/concepts/docling_document/] TXT and pasted text should normalize through a trivial text adapter, not the heavy document parser path. [ASSUMED]

**Primary recommendation:** Use a `processing_run` queue table claimed with Postgres row locks, executed by a FastAPI lifespan worker, with adapter-based normalization and atomic promotion of successful reruns only. [VERIFIED: phase context] [CITED: https://fastapi.tiangolo.com/advanced/events/] [CITED: https://www.postgresql.org/docs/current/sql-select.html]

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| FastAPI | `0.135.x` in repo, `0.135.2` latest release on PyPI (published 2026-03-23) | API endpoints plus app lifespan worker bootstrap | Keep the existing API framework and attach the worker through lifespan instead of adding a second runtime. [VERIFIED: codebase] [VERIFIED: services/api/pyproject.toml] [CITED: https://pypi.org/project/fastapi/0.123.3/] [CITED: https://fastapi.tiangolo.com/advanced/events/] |
| SQLAlchemy | `>=2.0.49,<2.1` in repo, latest verified `2.0.44` on PyPI (published 2025-10-10) | ORM plus queue-claim queries | The repo already uses SQLAlchemy, and queue claims can be implemented with row-locking queries instead of custom SQL string assembly. [VERIFIED: codebase] [VERIFIED: services/api/pyproject.toml] [CITED: https://pypi.org/project/SQLAlchemy/2.0.44/] [CITED: https://docs.sqlalchemy.org/en/21/orm/queryguide.html] |
| PostgreSQL | `18` in local compose | Durable run queue, run history, and atomic activation state | This phase needs transactional state transitions, durable history, and safe concurrent claiming; Postgres is already the canonical store in the repo. [VERIFIED: codebase] [VERIFIED: docker-compose.yml] [CITED: https://www.postgresql.org/docs/current/sql-select.html] |
| Alembic | `>=1.18,<1.19` in repo, latest verified `1.18.4` on PyPI (published 2026-02-10) | Schema migration for run tables and activation pointers | The repo already manages schema changes with Alembic; Phase 02 requires new tables and constraints. [VERIFIED: services/api/pyproject.toml] [CITED: https://pypi.org/project/alembic/1.18.0/] |
| Docling | Recommended `2.78.x`; latest verified `2.80.0` on PyPI (published 2026-03-14) | PDF and DOCX normalization with provenance-rich document structure | Docling is the strongest documented fit in the current stack guidance for binary document normalization and provenance. [CITED: https://pypi.org/project/docling/] [CITED: https://docling-project.github.io/docling/concepts/docling_document/] |
| TanStack Query | Recommended `5.87.x`; official docs confirm `refetchInterval` polling support | Frontend polling for run status | Polling is a locked decision, and TanStack Query provides built-in interval refetching instead of a hand-rolled polling loop. [CITED: https://tanstack.com/query/v2/docs/react/reference/useQuery] [VERIFIED: AGENTS.md] |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| EbookLib | `0.20` on PyPI (published 2025-10-26) | EPUB container parsing | Use for EPUB chapter extraction because Docling’s public metadata does not clearly document EPUB input support. [CITED: https://pypi.org/project/EbookLib/] [CITED: https://pypi.org/project/docling/] |
| beautifulsoup4 | latest verified `4.14.3` on PyPI (published 2025-11-30) | Clean XHTML-to-text extraction inside EPUB chapters | Use inside the EPUB adapter to strip markup while preserving chapter ordering. [CITED: https://pypi.org/project/beautifulsoup4/4.13.3/] |
| Python stdlib `asyncio` + `contextlib.asynccontextmanager` | bundled | Worker loop scheduling and shutdown | Use the standard runtime tools already supported by FastAPI lifespan; no extra queue runtime is needed in this phase. [CITED: https://fastapi.tiangolo.com/advanced/events/] [ASSUMED] |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Postgres-backed run queue | FastAPI `BackgroundTasks` | `BackgroundTasks` is response-attached and not the right durability boundary for restart-safe run history. [CITED: https://fastapi.tiangolo.com/tutorial/background-tasks/] |
| Process-local worker loop | Separate worker service | Explicitly deferred by locked decision `D-04`; separate service adds ops split too early. [VERIFIED: phase context] |
| Docling + dedicated EPUB/TXT adapters | One parser for every format | The current evidence is strong for Docling on PDF/DOCX but not strong enough to assume EPUB coverage. [CITED: https://pypi.org/project/docling/] [ASSUMED] |

**Installation:** [ASSUMED]
```bash
uv add --project services/api docling==2.80.0 EbookLib==0.20 beautifulsoup4==4.14.3
pnpm --filter @storyteller/web add @tanstack/react-query@5.87.1
```

**Version verification:** [VERIFIED: codebase] [CITED: https://pypi.org/project/fastapi/0.123.3/] [CITED: https://pypi.org/project/SQLAlchemy/2.0.44/] [CITED: https://pypi.org/project/alembic/1.18.0/] [CITED: https://pypi.org/project/docling/] [CITED: https://pypi.org/project/EbookLib/] [CITED: https://pypi.org/project/beautifulsoup4/4.13.3/] [CITED: https://tanstack.com/query/v2/docs/react/reference/useQuery]

## Architecture Patterns

### Recommended Project Structure
```text
services/api/app/
├── api/
│   └── projects.py              # submit-rerun-status endpoints
├── db/
│   └── models.py                # processing run tables and activation pointers
├── repositories/
│   ├── projects.py              # current project persistence
│   └── processing_runs.py       # enqueue, claim, stage transition, finalize
├── services/
│   ├── ingestion_pipeline.py    # normalize -> extract -> persist orchestration
│   ├── ingestion_status.py      # overview/status payload shaping
│   └── normalization/
│       ├── base.py              # adapter interface
│       ├── docling_adapter.py   # pdf/docx
│       ├── epub_adapter.py      # epub
│       └── text_adapter.py      # txt/pasted text
└── workers/
    └── ingestion_loop.py        # lifespan-started claim/execute loop
```

### Pattern 1: Separate Project Identity From Processing Runs
**What:** Keep `Project` and `SourceDocument` as canonical entities, and add a separate `processing_run` record for every initial ingestion and rerun. [VERIFIED: codebase] [VERIFIED: phase context]

**When to use:** Always for `INGEST-03` and `INGEST-04`, because user-visible status and rerun history are both required. [VERIFIED: requirements] [VERIFIED: phase context]

**Example:**
```python
# Source: repo pattern + phase decisions
class ProcessingRun(Base, TimestampMixin):
    __tablename__ = "processing_run"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    source_document_id: Mapped[UUID] = mapped_column(ForeignKey("source_document.id", ondelete="CASCADE"))
    run_kind: Mapped[str] = mapped_column(Text)  # initial | rerun
    status: Mapped[str] = mapped_column(Text)    # queued | running | completed | failed
    current_stage: Mapped[str] = mapped_column(Text)  # queued | normalizing | extracting | completed | failed
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    activated_revision_id: Mapped[UUID | None] = mapped_column(ForeignKey("project_revision.id"))
```

### Pattern 2: Claim Queue Items With Row Locks, Not In-Memory Flags
**What:** Claim queued runs inside a transaction using `FOR UPDATE SKIP LOCKED`. [CITED: https://www.postgresql.org/docs/current/sql-select.html] [CITED: https://docs.sqlalchemy.org/en/21/orm/queryguide.html]

**When to use:** Every worker polling cycle once Phase 02 introduces a durable queue. [VERIFIED: phase context]

**Example:**
```python
# Source: SQLAlchemy query guide + PostgreSQL SELECT docs
stmt = (
    select(ProcessingRun)
    .where(ProcessingRun.status == "queued")
    .order_by(ProcessingRun.created_at.asc())
    .limit(1)
    .with_for_update(skip_locked=True)
)
run = session.scalar(stmt)
```

### Pattern 3: Start and Stop the Worker Through FastAPI Lifespan
**What:** Use FastAPI lifespan to start one process-local polling loop and stop it cleanly on shutdown. [CITED: https://fastapi.tiangolo.com/advanced/events/]

**When to use:** Phase 02 specifically, because the worker must live inside the API app process per locked decision `D-04`. [VERIFIED: phase context]

**Example:**
```python
# Source: FastAPI lifespan docs, adapted to the repo
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    worker = start_ingestion_worker()
    try:
        yield
    finally:
        await worker.stop()
```

### Pattern 4: Promote Successful Output Atomically
**What:** Persist new extraction output as a new revision or run-linked artifact, and only switch the project’s active pointer after the whole run succeeds. [VERIFIED: phase context] [VERIFIED: codebase]

**When to use:** All reruns, because `D-07` and `D-08` explicitly preserve the last successful output during in-flight work and after failures. [VERIFIED: phase context]

### Anti-Patterns to Avoid
- **Overloading `source_status` with pipeline state:** `source_status` is currently a coarse source-document field with `draft` and `saved` constraints, so extending it into orchestration state will blur source persistence and run execution semantics. [VERIFIED: codebase]
- **Replacing the overview payload with partial rerun output:** locked decision `D-08` forbids blank or partial data replacing the last successful output during reruns. [VERIFIED: phase context]
- **Assuming one parser handles every format:** current public evidence does not justify assuming Docling covers EPUB. [CITED: https://pypi.org/project/docling/] [ASSUMED]
- **Using request-scoped background tasks for durable runs:** FastAPI `BackgroundTasks` is the wrong durability boundary here. [CITED: https://fastapi.tiangolo.com/tutorial/background-tasks/]

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Queue claim coordination | Custom in-memory mutexes | Postgres row locking plus SQLAlchemy `with_for_update(skip_locked=True)` | In-memory flags fail across restarts and multiple processes; Postgres queue-like locking is documented for this use. [CITED: https://www.postgresql.org/docs/current/sql-select.html] [CITED: https://docs.sqlalchemy.org/en/21/orm/queryguide.html] |
| PDF and DOCX structural parsing | Ad hoc text extraction scripts | Docling adapter | This phase needs normalization and provenance, not just raw bytes to string. [CITED: https://docling-project.github.io/docling/concepts/docling_document/] |
| Polling loop state machine in React components | `setInterval` scattered through components | TanStack Query polling | Query invalidation, interval refetching, and error state are already solved there. [CITED: https://tanstack.com/query/v2/docs/react/reference/useQuery] |
| EPUB ZIP and XHTML parsing | Manual ZIP/XML traversal | EbookLib plus BeautifulSoup | EPUB is a ZIP-based content package with XHTML chapters; dedicated parsers reduce fragility. [CITED: https://pypi.org/project/EbookLib/] [CITED: https://pypi.org/project/beautifulsoup4/4.13.3/] |

**Key insight:** Hand-rolling should stop at the orchestration policy boundary. Use commodity infrastructure for claiming, parsing, and polling, and reserve custom code for domain-specific stage transitions and activation semantics. [CITED: https://www.postgresql.org/docs/current/sql-select.html] [CITED: https://tanstack.com/query/v2/docs/react/reference/useQuery] [VERIFIED: phase context]

## Common Pitfalls

### Pitfall 1: Treating `BackgroundTasks` as Durable Job Infrastructure
**What goes wrong:** runs disappear on restart, cannot be replayed safely, and status history becomes disconnected from execution. [CITED: https://fastapi.tiangolo.com/tutorial/background-tasks/]
**Why it happens:** `BackgroundTasks` is convenient for post-response callbacks, so it looks like a queue substitute. [CITED: https://fastapi.tiangolo.com/tutorial/background-tasks/]
**How to avoid:** persist every run first, then let the worker claim persisted rows through the database queue. [VERIFIED: phase context] [CITED: https://www.postgresql.org/docs/current/sql-select.html]
**Warning signs:** status lives only in memory, reruns start without a DB record, or app restarts silently lose in-flight work. [ASSUMED]

### Pitfall 2: Binding Active Project Output to the Current Run Instead of the Last Successful Run
**What goes wrong:** reruns blank the project page or show partial extraction data before success. [VERIFIED: phase context]
**Why it happens:** implementers reuse one “current output” slot instead of an active-success pointer plus run history. [ASSUMED]
**How to avoid:** store a stable active revision/output pointer on the project and promote new output only inside the success transaction. [VERIFIED: phase context]
**Warning signs:** the overview route changes to a loading shell during rerun, or failed reruns overwrite prior extracted records. [ASSUMED]

### Pitfall 3: Queue Races From Non-Locking Pollers
**What goes wrong:** two worker instances execute the same run or mark stages out of order. [CITED: https://www.postgresql.org/docs/current/sql-select.html]
**Why it happens:** polling code reads queued rows without transactional claim semantics. [ASSUMED]
**How to avoid:** claim inside one transaction using `FOR UPDATE SKIP LOCKED`, record lease timestamps, and update status immediately after claim. [CITED: https://www.postgresql.org/docs/current/sql-select.html] [CITED: https://docs.sqlalchemy.org/en/21/orm/queryguide.html]
**Warning signs:** duplicate extraction output, conflicting status timestamps, or repeated logs for one run ID. [ASSUMED]

### Pitfall 4: Assuming Parser Support Instead of Explicitly Routing by Format
**What goes wrong:** EPUB or TXT inputs enter the wrong parser path and fail late with opaque errors. [CITED: https://pypi.org/project/docling/] [ASSUMED]
**Why it happens:** one “universal parser” abstraction hides real format capabilities. [ASSUMED]
**How to avoid:** route by validated format to explicit adapters and map low-level failures to short user-safe error summaries. [VERIFIED: phase context]
**Warning signs:** file support is inferred from MIME alone, adapter fallback is silent, or error summaries expose parser internals. [VERIFIED: phase context] [ASSUMED]

## Code Examples

Verified patterns from official sources:

### Lifespan Worker Bootstrap
```python
# Source: https://fastapi.tiangolo.com/advanced/events/
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    worker = start_ingestion_worker()
    try:
        yield
    finally:
        await worker.stop()

app = FastAPI(lifespan=lifespan)
```

### Queue Claim With SQLAlchemy
```python
# Source: https://docs.sqlalchemy.org/en/21/orm/queryguide.html
run = session.scalar(
    select(ProcessingRun)
    .where(ProcessingRun.status == "queued")
    .order_by(ProcessingRun.created_at.asc())
    .limit(1)
    .with_for_update(skip_locked=True)
)
```

### Polling for Status Updates
```tsx
// Source: https://tanstack.com/query/v2/docs/react/reference/useQuery
const runQuery = useQuery({
  queryKey: ["processing-run", projectId],
  queryFn: () => getProcessingStatus(projectId),
  refetchInterval: (query) =>
    query.state.data?.runStatus === "completed" || query.state.data?.runStatus === "failed"
      ? false
      : 2000,
})
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| FastAPI startup/shutdown event handlers | Lifespan API | FastAPI docs now recommend lifespan and mark alternative events as legacy path | Attach the worker to lifespan rather than building new startup hooks on deprecated patterns. [CITED: https://fastapi.tiangolo.com/advanced/events/] |
| Inline request/response ingestion | Durable background processing with explicit stage status | Locked by this project’s Phase 02 decisions on 2026-04-10 | API endpoints should enqueue and return status handles instead of doing extraction inline. [VERIFIED: phase context] |
| One-shot create flow only | Run history with rerun-safe activation | Locked by `D-07` and `D-08` on 2026-04-10 | Canonical project identity must outlive any one execution run. [VERIFIED: phase context] |

**Deprecated/outdated:**
- `@app.on_event("startup")` for new long-lived worker bootstrapping: use `lifespan` instead. [CITED: https://fastapi.tiangolo.com/advanced/events/]
- TXT-only “real support” with placeholders for richer docs: contradicted by locked decisions `D-01` and `D-02`. [VERIFIED: phase context]

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | TXT and pasted text should bypass Docling and use a lightweight direct text adapter. | Summary / Standard Stack | Low; implementation shape changes, but product behavior stays the same. |
| A2 | `EbookLib + BeautifulSoup` is the best Phase 02 EPUB adapter pairing for this repo. | Standard Stack / Don't Hand-Roll | Medium; a better EPUB parser could change dependency and parsing details. |
| A3 | The cleanest activation model is a project pointer to the latest successful extraction output or revision. | Architecture Patterns | Medium; schema shape could differ, though atomic promotion remains required. |
| A4 | A short lease timestamp on claimed runs will be useful even with one initial worker process. | Common Pitfalls | Low; may be unnecessary in the first cut if single-process execution is guaranteed. |

## Open Questions

1. **What exact extraction artifact becomes “active” after a successful run?**
   - What we know: Phase 02 must preserve the last successful output during reruns and failures. [VERIFIED: phase context]
   - What's unclear: whether the active pointer should reference `project_revision`, a future extraction batch row, or both. [VERIFIED: codebase] [ASSUMED]
   - Recommendation: lock this during planning before migrations are written, because it controls the rerun schema. [VERIFIED: codebase]

2. **How much provenance does Phase 02 normalization need to retain before Phase 03 extraction?**
   - What we know: the broader stack guidance values provenance, bounding boxes, and explainability. [VERIFIED: AGENTS.md] [CITED: https://docling-project.github.io/docling/concepts/docling_document/]
   - What's unclear: whether Phase 02 stores normalized plain text only, or also stores structured intermediate documents. [ASSUMED]
   - Recommendation: store enough normalized metadata to preserve page/chapter boundaries and file format origin, even if full evidence spans land in Phase 03. [ASSUMED]

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Node.js | Next.js web polling UI and Playwright | ✓ | `v25.9.0` | — |
| pnpm | Web dependency install and tests | ✓ | `10.18.3` | — |
| `services/api/.venv` Python | FastAPI app, tests, and parser dependencies | ✓ | `Python 3.12.13` | — |
| system `python3` | Ad hoc Python commands outside the venv | ✓ | `Python 3.9.6` | Use `services/api/.venv/bin/python` or `uv run`; system Python is below repo minimum. [VERIFIED: services/api/pyproject.toml] |
| `uv` | Python package management and scripts | ✓ | `0.11.6` | — |
| Docker CLI | Local compose stack | ✓ | `29.3.1` client | Run services directly if daemon is unavailable. [VERIFIED: docker output] |
| PostgreSQL CLI (`psql`, `pg_isready`) | Direct local DB inspection | ✗ | — | Use Docker Compose service and app-level tests instead. |

**Missing dependencies with no fallback:**
- None identified for planning. [VERIFIED: codebase]

**Missing dependencies with fallback:**
- PostgreSQL local CLI tools are absent, but the repo already has Docker Compose and app tests for normal execution paths. [VERIFIED: docker-compose.yml]

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | `pytest` for API/domain and Playwright for browser flows. [VERIFIED: codebase] |
| Config file | `services/api/pyproject.toml` for pytest and [apps/web/playwright.config.ts](/Users/ivanbabicsmereka/workspace/storyTeller/apps/web/playwright.config.ts). [VERIFIED: codebase] |
| Quick run command | `uv run --project services/api pytest services/api/tests/api/test_ingestion_runs.py -q` once added. [ASSUMED] |
| Full suite command | `pnpm validate` plus targeted Playwright status/rerun specs. [VERIFIED: package.json] |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| INGEST-02 | Accept PDF, DOCX, EPUB, TXT, and pasted text through one normalization entrypoint | API integration | `uv run --project services/api pytest services/api/tests/api/test_ingestion_submission.py -q` | ❌ Wave 0 |
| INGEST-03 | Show stage-by-stage processing status from queue to completion/failure | API integration + web e2e | `uv run --project services/api pytest services/api/tests/api/test_processing_status.py -q` and `pnpm --filter @storyteller/web exec playwright test tests/e2e/project-processing-status.spec.ts` | ❌ Wave 0 |
| INGEST-04 | Rerun an existing project without duplicate project creation and without replacing last good output early | API integration + web e2e | `uv run --project services/api pytest services/api/tests/api/test_processing_reruns.py -q` and `pnpm --filter @storyteller/web exec playwright test tests/e2e/project-rerun.spec.ts` | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** targeted pytest file for touched backend behavior or targeted Playwright spec for touched browser behavior. [VERIFIED: codebase] [ASSUMED]
- **Per wave merge:** `pnpm validate`. [VERIFIED: package.json]
- **Phase gate:** full API and web suite green before `/gsd-verify-work`. [VERIFIED: workflow config]

### Wave 0 Gaps
- [ ] `services/api/tests/api/test_ingestion_submission.py` — format acceptance and queue-enqueue coverage for `INGEST-02`
- [ ] `services/api/tests/api/test_processing_status.py` — stage transitions and failure summaries for `INGEST-03`
- [ ] `services/api/tests/api/test_processing_reruns.py` — rerun semantics and last-success preservation for `INGEST-04`
- [ ] `apps/web/tests/e2e/project-processing-status.spec.ts` — polling visibility and stage rendering
- [ ] `apps/web/tests/e2e/project-rerun.spec.ts` — rerun UX without duplicate project creation

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | Not in explicit Phase 02 scope. [VERIFIED: requirements] |
| V3 Session Management | no | Not in explicit Phase 02 scope. [VERIFIED: requirements] |
| V4 Access Control | no | Access rules are not a planning focus in the current single-user MVP phase definition. [VERIFIED: AGENTS.md] [ASSUMED] |
| V5 Input Validation | yes | Pydantic request schemas, MIME/extension allowlist, file size checks, and adapter routing. [VERIFIED: codebase] [VERIFIED: phase context] |
| V6 Cryptography | no | No new crypto primitive is required; reuse existing checksum/storage patterns if needed. [VERIFIED: codebase] [ASSUMED] |

### Known Threat Patterns for FastAPI + file ingestion

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| MIME spoofing or unsupported file uploads | Tampering | Validate allowed types by extension plus MIME plus adapter allowlist before enqueue. [VERIFIED: phase context] [ASSUMED] |
| Oversized or compressed EPUB payloads | Denial of Service | Enforce upload byte limits and reject malformed archives early in normalization. [ASSUMED] |
| Parser exception leakage to users | Information Disclosure | Store detailed internal error separately and expose only short error summaries in API payloads. [VERIFIED: phase context] |
| Duplicate queue claims | Tampering / Repudiation | Use transactional row locks and explicit run status transitions. [CITED: https://www.postgresql.org/docs/current/sql-select.html] |

## Sources

### Primary (HIGH confidence)
- [services/api/pyproject.toml](/Users/ivanbabicsmereka/workspace/storyTeller/services/api/pyproject.toml) - existing FastAPI, SQLAlchemy, Alembic, and Python constraints
- [services/api/app/db/models.py](/Users/ivanbabicsmereka/workspace/storyTeller/services/api/app/db/models.py) - current canonical persistence model and `source_status` constraints
- [services/api/app/main.py](/Users/ivanbabicsmereka/workspace/storyTeller/services/api/app/main.py) - current startup hook and app lifecycle seam
- [docker-compose.yml](/Users/ivanbabicsmereka/workspace/storyTeller/docker-compose.yml) - current local Postgres/API/web runtime
- https://fastapi.tiangolo.com/advanced/events/ - lifespan worker bootstrapping
- https://fastapi.tiangolo.com/tutorial/background-tasks/ - `BackgroundTasks` semantics
- https://www.postgresql.org/docs/current/sql-select.html - `FOR UPDATE SKIP LOCKED` queue suitability and caveats
- https://docs.sqlalchemy.org/en/21/orm/queryguide.html - `with_for_update(skip_locked=True)` support
- https://docling-project.github.io/docling/concepts/docling_document/ - Docling unified document structure and provenance
- https://pypi.org/project/docling/ - Docling version, Python requirement, and package metadata
- https://tanstack.com/query/v2/docs/react/reference/useQuery - polling via `refetchInterval`

### Secondary (MEDIUM confidence)
- https://pypi.org/project/fastapi/0.123.3/ - release history showing `0.135.2` current
- https://pypi.org/project/SQLAlchemy/2.0.44/ - verified latest SQLAlchemy 2.0 release
- https://pypi.org/project/alembic/1.18.0/ - verified Alembic 1.18 release history
- https://pypi.org/project/EbookLib/ - EPUB parser version and package availability
- https://pypi.org/project/beautifulsoup4/4.13.3/ - BeautifulSoup release history

### Tertiary (LOW confidence)
- None. All non-user claims are either repo-verified, officially cited, or marked `[ASSUMED]`.

## Metadata

**Confidence breakdown:**
- Standard stack: MEDIUM - repo and official docs strongly support FastAPI/Postgres/SQLAlchemy/TanStack Query, while EPUB adapter selection still includes one assumption.
- Architecture: HIGH - locked phase decisions and the current codebase strongly constrain the orchestration shape.
- Pitfalls: MEDIUM - queue durability and rerun hazards are well supported, but some warning-sign examples are inferred from common failure modes.

**Research date:** 2026-04-10
**Valid until:** 2026-05-10
