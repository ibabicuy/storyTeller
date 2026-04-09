# Phase 1: Canonical Story Foundation - Context

**Gathered:** 2026-04-09
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase establishes the persistent, evidence-first project model that lets a user create a story project, preserve source-linked narrative records, and reopen that project later. It does not expand into multi-document ingestion orchestration, extraction breadth, or exploration UI beyond what is necessary to define the canonical foundation.

</domain>

<decisions>
## Implementation Decisions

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

### the agent's Discretion
- Exact field naming and schema shape for provenance records
- Exact autosave timing and implementation approach
- Default overview layout when reopening a project

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition
- `.planning/ROADMAP.md` — Defines the Phase 1 boundary, goal, and success criteria.

### Project scope
- `.planning/PROJECT.md` — Defines the product audience, v1 boundaries, and evidence-first MVP direction.
- `.planning/REQUIREMENTS.md` — Defines the Phase 1 requirements: `INGEST-01`, `EXTRACT-04`, and `EXTRACT-05`.

[No external specs or ADRs were referenced during discussion. Requirements are otherwise captured in the decisions above.]

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- None yet — the repository does not contain product implementation code at this stage.

### Established Patterns
- No application code patterns exist yet; planning can choose the initial structure consistent with the researched stack and generated project guidance.

### Integration Points
- Phase 1 work will establish the first application and data-model integration points rather than plug into existing implementation.

</code_context>

<specifics>
## Specific Ideas

- The user wants the product to start by framing work as a named project, not just a file upload.
- The foundation should favor durable, inspectable provenance over a lightweight temporary evidence model.
- Reopening should be predictable and simple, starting from a default overview rather than trying to restore in-progress UI state.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---
*Phase: 01-canonical-story-foundation*
*Context gathered: 2026-04-09*
