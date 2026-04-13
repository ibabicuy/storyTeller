# Phase 5: Exploration UI - Context

**Gathered:** 2026-04-12
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase turns the current project workspace into a real exploration surface for fans and lore explorers. Users should be able to browse characters visually, inspect a character detail view with aliases, summaries, related entities, and evidence, and explore extracted events through a timeline-oriented interface. Search, shared filters, evidence inspection, and spoiler-boundary controls are part of this phase. Freeform graph navigation and deeper relationship or knowledge-state views stay in Phase 6.

</domain>

<decisions>
## Implementation Decisions

### Workspace shape
- **D-01:** Exploration should stay inside the existing project experience rather than launching a detached viewer or a separate app section.
- **D-02:** Phase 5 should introduce a dedicated exploration surface alongside the current overview and curation experience so users can move between correction and exploration without losing project context.
- **D-03:** Character exploration and timeline exploration should share one project-scoped filter/search state instead of behaving like isolated mini-tools.

### Character exploration
- **D-04:** The first character browse surface should be a visual atlas of character cards rather than a plain table.
- **D-05:** Opening a character should show aliases, summary, related entities or relationship stubs already available in project data, and supporting source evidence without leaving the project route.
- **D-06:** Character detail should favor evidence-backed reading over edit-heavy controls; Phase 4 remains the correction surface when the user wants to change data.

### Timeline exploration
- **D-07:** The first timeline should prioritize readable narrative ordering and event metadata over chart-heavy novelty.
- **D-08:** Timeline items should expose event title, summary, participants, location or section metadata when available, plus a direct way to inspect supporting evidence.
- **D-09:** If ordering data is ambiguous or incomplete, the UI should still render the event stream with clear uncertainty cues rather than hiding records.

### Search and filters
- **D-10:** Search should be project-scoped and cover characters, events, locations, organizations, and aliases from the active revision.
- **D-11:** Filters should support character, location, and story-section narrowing when those dimensions exist in the extracted data.
- **D-12:** Search and filter controls should feel exploratory first: fast to scan, easy to clear, and shared across exploration views instead of buried in advanced forms.

### Spoiler boundary and evidence behavior
- **D-13:** Spoiler control should use a story-progress boundary such as chapter, episode, or equivalent section label as a first-class exploration setting.
- **D-14:** The selected spoiler boundary should narrow what exploration surfaces reveal rather than merely tagging content after it is already visible.
- **D-15:** Evidence inspection should stay close to the current exploration context through inline panels, drawers, or expandable cards instead of forcing separate navigation.

### the agent's Discretion
- Exact route and tab structure inside the existing project page
- Exact card density, timeline layout, and responsive breakpoints
- Exact query parameter model for shared search/filter/spoiler state
- Exact fallback copy and empty-state visuals when projects lack extracted entities or section metadata

</decisions>

<specifics>
## Specific Ideas

- Phase 5 should feel like the main lore-explorer payoff for all the prior ingestion, extraction, and curation work rather than another admin surface.
- The current app already has an overview-plus-curation workflow; exploration should plug into that shell so users can inspect, correct, and return to exploration fluidly.
- Search, filters, and spoiler controls should support discovery without making the UI feel like a dense analyst dashboard.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition
- `.planning/ROADMAP.md` — Defines the Phase 5 boundary, goal, and success criteria.
- `.planning/REQUIREMENTS.md` — Defines the Phase 5 requirements: `CHAR-01`, `CHAR-02`, `TIME-01`, `TIME-02`, `TIME-03`, `TIME-04`, `EXP-01`, `EXP-02`, and `EXP-04`.

### Product constraints
- `.planning/PROJECT.md` — Locks the browser-first, fan/lore-explorer direction and the evidence-first product posture.
- `.planning/STATE.md` — Captures the active milestone state and the Phase 04 completion handoff into Phase 05.

### Upstream phase context
- `.planning/phases/01-canonical-story-foundation/01-CONTEXT.md` — Establishes one-project-per-story, autosave expectations, and reopen-to-overview behavior.
- `.planning/phases/02-ingestion-orchestration/02-CONTEXT.md` — Establishes active-revision semantics and rerun-safe read expectations.
- `.planning/phases/03-reviewable-extraction/03-CONTEXT.md` — Establishes reviewable record types, evidence-linking behavior, and list endpoint expectations.
- `.planning/phases/04-manual-curation/04-CONTEXT.md` — Establishes the overview-adjacent workspace model, evidence-first interaction style, and canonical-over-baseline read behavior.

### Live implementation context
- `apps/web/src/app/projects/[projectId]/page.tsx` — Current project route entry for the workspace that Phase 5 should extend.
- `apps/web/src/components/project/project-overview.tsx` — Current overview shell with processing and curation integration.
- `apps/web/src/components/project/project-curation-workspace.tsx` — Existing panel-based project workspace pattern and record-loading behavior.
- `apps/web/src/lib/api/projects.ts` — Current client API helper pattern and project-scoped request entry points.
- `apps/web/src/lib/api/contracts.ts` — Existing frontend contract types that exploration responses should extend rather than replace.
- `services/api/app/api/projects.py` — Current project API surface and existing record endpoints.
- `services/api/app/services/project_records.py` — Current active-revision record list shaping for the existing review endpoints.
- `services/api/app/schemas/projects.py` — Existing camelCase request/response schema patterns for project APIs.
- `apps/web/src/app/globals.css` — Existing visual language and layout primitives that the exploration surfaces should preserve unless Phase 5 intentionally extends them.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- The project route already loads a stable project workspace through `project-overview.tsx`, so exploration can extend that shell rather than inventing a second entry point.
- The curation workspace already demonstrates project-scoped list/detail loading, mutation refresh, and panel-based layout patterns that can be adapted for read-heavy exploration views.
- The backend already exposes active-revision list endpoints for characters, events, and locations/organizations, providing a usable baseline read path for Phase 5.
- Existing contract and API helper files already centralize camelCase payload handling between the web app and FastAPI backend.

### Established Patterns
- The product currently treats the project workspace as the canonical reopen destination.
- Exploration data should respect active-revision and canonical-precedence semantics rather than reading stale in-flight rerun output.
- Evidence stays close to the user task: Phase 4 kept evidence near correction, and Phase 5 should keep evidence near inspection.
- The frontend currently favors simple panel/card composition over a large route tree or heavy client-side state architecture.

### Integration Points
- Phase 5 should extend the existing project route and overview shell rather than replacing them.
- New exploration APIs will likely attach to `services/api/app/api/projects.py` beside the current curation and review endpoints.
- Shared search/filter/spoiler state should integrate with project-scoped list/detail fetches so character and timeline surfaces stay consistent with each other.

</code_context>

<deferred>
## Deferred Ideas

- Relationship graph navigation across connected entities — Phase 6
- Dedicated knowledge-state views and deeper per-character knowledge timelines — Phase 6
- Real-time collaborative exploration or shared annotation — out of v1 scope
- Public lore atlas publishing and read-only sharing — v2 scope

</deferred>

---
*Phase: 05-exploration-ui*
*Context gathered: 2026-04-12*
