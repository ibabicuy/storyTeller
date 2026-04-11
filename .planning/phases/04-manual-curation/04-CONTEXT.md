# Phase 4: Manual Curation - Context

**Gathered:** 2026-04-11
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase turns the current reviewable extraction output into editable, trusted project data. Users should be able to correct extracted character and event records, merge duplicate characters, and edit or remove incorrect extracted relationships without leaving the project workspace. This phase does not yet introduce the broader exploration UI, graph-style relationship navigation, or deeper knowledge-state views from Phases 5 and 6.

</domain>

<decisions>
## Implementation Decisions

### Curation workspace shape
- **D-01:** Manual curation should live inside the existing project experience rather than as a separate admin tool or modal-only flow.
- **D-02:** The first curation surface should be an overview-adjacent review workspace with clear record-type sections, starting with characters and events as the primary editable entities.
- **D-03:** Each editable record should open into a form-plus-evidence view so the user can inspect the extracted fields and their supporting passages while making corrections.

### Edit and save behavior
- **D-04:** Character and event corrections should save as canonical project state, not as temporary client-side overrides.
- **D-05:** Field editing should follow the existing autosave-friendly product direction for low-risk changes, while destructive actions such as merge and relationship removal must require explicit confirmation.
- **D-06:** Reopening the project must show the corrected canonical values by default rather than the original extracted values.

### Canonical data model expectations
- **D-07:** Phase 4 should preserve a distinction between raw extraction output and user-approved canonical data so the system can stay evidence-first without silently losing what the model originally produced.
- **D-08:** Planning may choose the exact schema, but manual corrections must become the trusted read path for downstream UI and API consumers.
- **D-09:** The implementation should avoid a design where rerunning extraction silently overwrites human edits; any future reconciliation can be planned separately, but Phase 4 must not make manual corrections fragile.

### Duplicate merge behavior
- **D-10:** Duplicate character handling should use an explicit merge action where the user chooses the surviving canonical character record.
- **D-11:** A merge should preserve as much usable information as possible from the losing record, including aliases, summaries worth keeping, and evidence or relationship references where feasible.
- **D-12:** Merged-away duplicates should not simply disappear without trace; the system should preserve enough history or status for the merge to remain explainable and safe.

### Relationship correction scope
- **D-13:** Relationship correction in Phase 4 should stay lightweight and evidence-backed: users can edit or remove extracted relationship claims that already exist in the extracted/canonical record data.
- **D-14:** Phase 4 should not expand into a full freeform graph editor; adding wholly new relationship-navigation capabilities belongs to Phase 6.
- **D-15:** When a relationship is edited or removed, the workflow should keep the supporting evidence visible so users can judge whether the extracted claim was wrong or merely incomplete.

### the agent's Discretion
- Exact visual layout of the curation workspace, including whether record lists use cards, table-like rows, or split panes
- Exact debouncing strategy and optimistic-update behavior for non-destructive field edits
- Exact persistence schema for canonical-vs-extracted state, as long as raw extraction remains inspectable and corrected state becomes authoritative
- Exact merge conflict rules for combining summaries, roles, and aliases when both duplicate records contain useful data

</decisions>

<specifics>
## Specific Ideas

- The product should continue feeling like an evidence-backed lore tool, not a generic CRUD back office. The evidence supporting each extracted claim should stay close to the correction surface.
- Characters and events are the most important edit targets in this phase because they unblock the later exploration UI and timeline work.
- Relationship editing should feel like correcting extracted claims, not like building a manual graph from scratch.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition
- `.planning/ROADMAP.md` — Defines the Phase 4 boundary, goal, and success criteria.
- `.planning/REQUIREMENTS.md` — Defines the Phase 4 requirements: `CURATE-01`, `CURATE-02`, `CURATE-03`, `CURATE-04`, and `CURATE-05`.

### Product constraints
- `.planning/PROJECT.md` — Locks the evidence-first lore explorer direction, browser-first product shape, and v1 audience priorities.

### Upstream phase context
- `.planning/phases/01-canonical-story-foundation/01-CONTEXT.md` — Establishes one-project-per-story, autosave expectations, and reopen-to-overview behavior.
- `.planning/phases/02-ingestion-orchestration/02-CONTEXT.md` — Establishes the active-revision model, rerun safety expectations, and failure handling rules.
- `.planning/phases/03-reviewable-extraction/03-CONTEXT.md` — Establishes the reviewable extraction record types, provider outputs, and evidence-linking expectations that Phase 4 builds on.

### Live implementation context
- `services/api/app/db/models.py` — Current canonical schema for `ProjectRevision`, `NarrativeRecord`, `SourceSpan`, and `EvidenceLink`.
- `services/api/app/api/projects.py` — Current project API surface, including reviewable record list endpoints and the placeholder evidence-link mutation route.
- `services/api/app/repositories/narrative_records.py` — Current persistence/query behavior for revision-scoped narrative records and evidence links.
- `services/api/app/services/project_records.py` — Current list-item shaping for record responses consumed by the web app.
- `services/api/app/schemas/projects.py` — Current camelCase response/request contracts that Phase 4 should extend rather than replace.
- `apps/web/src/components/project/project-overview.tsx` — Current project workspace shell and rerun/status interaction point where curation can be introduced.
- `apps/web/src/lib/autosave/use-project-autosave.ts` — Existing debounced autosave pattern that should inform low-risk edit behavior.
- `apps/web/src/app/globals.css` — Existing visual language and layout primitives to preserve while adding the first curation views.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- The web app already has a project-scoped overview route and a simple panel-based UI shell; Phase 4 can extend that workspace instead of creating a separate application surface.
- `useProjectAutosave` already provides a debounced save pattern for low-risk textual edits.
- The API already exposes active-revision list endpoints for characters, events, and combined location/organization records, giving Phase 4 a usable starting read path.

### Established Patterns
- The product currently treats the project overview as the stable landing surface after project creation and reopen.
- Backend internals use SQLAlchemy/Pydantic with camelCase API responses at the boundary.
- Active-revision semantics are already important: users should continue seeing the last trusted output while processing or reruns are in flight.
- Narrative data is currently persisted as evidence-linked `NarrativeRecord` rows with flexible `attributes_json` payloads.

### Integration Points
- Phase 4 likely extends `apps/web/src/components/project/project-overview.tsx` or nearby project components into a richer curation workspace.
- New write APIs will most naturally attach to `services/api/app/api/projects.py` alongside the existing project record routes.
- Canonical correction storage will need to integrate with `ProjectRevision`, `NarrativeRecord`, and `EvidenceLink` without breaking the read path used by the Phase 3 endpoints.

</code_context>

<deferred>
## Deferred Ideas

- Freeform graph editing and relationship navigation across the story graph — Phase 6
- Search, filter, spoiler-boundary controls, and polished explorer surfaces — Phase 5
- Multi-user review workflows, moderation, or collaborative correction sessions — out of v1 scope

</deferred>

---
*Phase: 04-manual-curation*
*Context gathered: 2026-04-11*
