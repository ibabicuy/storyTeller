# Phase 2: Ingestion Orchestration - Context

**Gathered:** 2026-04-10
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase adds durable ingestion orchestration on top of the canonical Phase 1 project model. It covers accepting all listed source formats through one backend flow, tracking asynchronous processing runs, exposing user-visible status, and supporting reruns on an existing project without creating duplicates. It does not yet expand into broad review UI, correction workflows, or the rich exploration surfaces from later phases.

</domain>

<decisions>
## Implementation Decisions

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

### the agent's Discretion
- Exact status field names and API payload shapes for processing runs
- Specific parser libraries or adapters chosen per document format
- Polling cadence and retry backoff behavior
- Exact representation of run history in the canonical model

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition
- `.planning/ROADMAP.md` — Defines the Phase 2 boundary, goal, and success criteria.

### Project scope
- `.planning/PROJECT.md` — Defines the evidence-first lore explorer direction and the v1 product boundaries.
- `.planning/REQUIREMENTS.md` — Defines the Phase 2 requirements: `INGEST-02`, `INGEST-03`, and `INGEST-04`.

### Upstream implementation context
- `.planning/phases/01-canonical-story-foundation/01-CONTEXT.md` — Defines the Phase 1 project-first and one-story-per-project baseline that Phase 2 builds on.
- `.planning/phases/01-canonical-story-foundation/01-canonical-story-foundation-03-SUMMARY.md` — Documents the canonical backend persistence and upload storage already in place.
- `.planning/phases/01-canonical-story-foundation/01-canonical-story-foundation-04-SUMMARY.md` — Documents the current browser create flow and upload path.
- `.planning/phases/01-canonical-story-foundation/01-canonical-story-foundation-05-SUMMARY.md` — Documents the current project overview and autosave behavior.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- The backend already persists projects, source documents, revisions, and uploaded files.
- The web app already supports project creation via pasted text or uploaded file and can reopen a saved project.
- Docker Compose now provides a local web, API, and Postgres development stack.

### Established Patterns
- The external API contract uses camelCase even though backend internals remain idiomatic Python.
- Project state is treated as autosaved and reopened from a deterministic overview.
- Uploaded files are already stored through a backend-managed local storage helper.

### Integration Points
- Phase 2 should extend the existing `Project` and `SourceDocument` foundation rather than creating a separate ingestion root.
- The new processing-run model will need to connect backend status APIs with the current web project flow and overview route.

</code_context>

<specifics>
## Specific Ideas

- The system should look like one ingestion pipeline from the user’s perspective even if format-specific adapters exist under the hood.
- Asynchronous processing should be durable enough to survive normal app restarts because run history and status matter in this phase.
- Reprocessing must feel safe: users should never lose the last good output just because a rerun is in flight or fails.

</specifics>

<deferred>
## Deferred Ideas

- Separate worker service deployment
- Live push status updates with websockets or SSE
- Side-by-side comparison of multiple extraction outputs from different runs
- Rich raw parser error surfaces for end users

</deferred>

---
*Phase: 02-ingestion-orchestration*
*Context gathered: 2026-04-10*
