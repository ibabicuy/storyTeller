# Phase 6: Relationship & Knowledge Views - Context

**Gathered:** 2026-04-13
**Status:** Ready for planning

<domain>
## Phase Boundary

Users can navigate the connected story graph and inspect the first scoped knowledge-state view without leaving the exploration context. This means: relationship browsing with evidence in both the character detail panel and a dedicated standalone tab, cross-entity navigation with in-place back/forward history, and a character knowledge-state view that surfaces extracted facts ordered by story section with supporting evidence.

Graph database introduction, automated relationship inference, and writer-focused consistency views are out of scope for this phase.

</domain>

<decisions>
## Implementation Decisions

### Relationship surface
- **D-01:** Relationships appear in two places: (1) a Relationships section inside the existing character detail panel showing connected entities with type and evidence count, and (2) a new standalone "Relationships" tab in the exploration workspace alongside "Characters" and "Timeline" for project-wide relationship browsing.
- **D-02:** The character detail relationship section serves as a quick navigation surface; the standalone Relationships tab serves users who want to browse all connections across the project.
- **D-03:** The existing `relatedEntities: string[]` in `ExplorationCharacterDetailResponse` must be replaced or supplemented with structured relationship data including the related entity's recordId, relationship type, and evidence count so the frontend can link through and open evidence.

### Knowledge-state view
- **D-04:** The knowledge-state view for a character shows extracted facts (what the model surfaced about that character's role, knowledge, relationships, and significant events) alongside the source evidence that supports each fact, organized by story section/narrative order.
- **D-05:** This view lives inside the character detail panel as a "Knowledge" section or tab — it does not require a separate top-level navigation entry.
- **D-06:** v1 scope stays narrow: facts come from the already-extracted attributes and evidence records; no new inference pass is required. The view renders what the extraction already produced in a structured, section-ordered way.

### Cross-entity navigation
- **D-07:** Clicking a related entity (character, event, location, organization) in the relationship section loads that entity's detail in the same panel — in-place swap. A back button or breadcrumb trail lets the user retrace their path.
- **D-08:** Navigation history is local to the exploration session (not URL-based breadcrumbs); the back affordance is sufficient for v1.
- **D-09:** The exploration workspace's shared filter/search/spoiler state from Phase 5 is preserved during in-place relationship navigation.

### Evidence for relationships
- **D-10:** Relationship evidence reuses the existing `ProjectEvidenceDrawer` pattern from Phase 5. Clicking the evidence count on a relationship entry opens the drawer showing excerpt text and source span — consistent with character and event evidence behavior.
- **D-11:** No new drawer component is needed; the existing evidence drawer can be parameterized for relationship context.

### Claude's Discretion
- Exact layout of the Relationships tab (list vs. grouped by entity type vs. graph-adjacent table)
- Exact layout of the Knowledge section within character detail (accordion vs. flat section vs. tabbed sub-panel)
- Back/breadcrumb visual design within the detail panel
- Empty states when no relationships or knowledge facts are extracted
- API shape for the new relationship list endpoint (beyond the structured relationship requirement in D-03)

</decisions>

<specifics>
## Specific Ideas

- Phase 6 should feel like a natural extension of the Phase 5 exploration surface, not a separate mode — relationships and knowledge flow out of what users already see in character and event detail.
- The Relationships tab gives project-wide visibility while the in-panel section gives contextual navigation — they complement rather than duplicate each other.
- The knowledge-state view is the payoff for the evidence-first extraction approach: users see not just what was extracted but why, ordered by when it was established in the story.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition
- `.planning/ROADMAP.md` — Phase 6 goal, success criteria, and requirement refs (CHAR-03, REL-01, REL-02, KNOW-01, EXP-03)
- `.planning/REQUIREMENTS.md` — Full requirement definitions for all Phase 6 requirements

### Product constraints
- `.planning/PROJECT.md` — Browser-first, fan/lore-explorer direction; evidence-first posture
- `.planning/phases/05-exploration-ui/05-CONTEXT.md` — Phase 5 exploration decisions: workspace shape, shared filter state, evidence drawer pattern, spoiler boundary behavior

### Live implementation — backend
- `services/api/app/services/project_exploration.py` — Current exploration service; `get_project_exploration_character_detail` returns `relatedEntities: string[]` that needs replacing with structured relationship data
- `services/api/app/api/projects.py` — Exploration endpoints (lines ~330–350 for character detail); curation relationship endpoints (lines ~580–610) show the existing relationship data model
- `services/api/app/db/models.py` — `NarrativeRecord`, `CuratedRecord`, `EvidenceLink` — the data that backs relationship and knowledge views
- `services/api/app/schemas/projects.py` — Response schema definitions to extend

### Live implementation — frontend
- `apps/web/src/components/project/project-exploration-workspace.tsx` — Current workspace with `"characters"` and `"timeline"` views; Phase 6 adds a `"relationships"` view alongside these
- `apps/web/src/components/project/project-character-detail.tsx` — Where the Relationships section and Knowledge section will be added
- `apps/web/src/components/project/project-evidence-drawer.tsx` — Existing evidence drawer to reuse for relationship evidence (D-10, D-11)
- `apps/web/src/lib/api/contracts.ts` — `ExplorationCharacterDetailResponse` (line 159) — needs structured relationship type replacing `relatedEntities: string[]`

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `ProjectEvidenceDrawer` — Already handles evidence display with excerpt text and source span; parameterize for relationship context without a new component
- `ProjectExplorationFilters` + shared `ExplorationQueryParams` state — Preserved during in-place relationship navigation per D-09
- Curation relationship data model in `NarrativeRecord.attributes["relationships"]` — Already stores relationship type and related entity info; exploration service can read this

### Established Patterns
- Two-panel layout (list + detail) in `ProjectExplorationWorkspace` — Phase 6 relationship tab follows the same pattern
- In-place detail loading: `selectedCharacterId` state + `getProjectExplorationCharacterDetail` fetch — extend this pattern with a navigation history stack for back/forward
- Evidence drawer trigger: `evidenceCount` field on items → opens drawer with evidence array — same contract applies to relationship evidence

### Integration Points
- `project-exploration-workspace.tsx`: add `"relationships"` to the `view` state union and route to a new `ProjectRelationshipsView` component
- `project-character-detail.tsx`: add Relationships section (structured list linking to related entities) and Knowledge section (facts + evidence ordered by `narrativeOrder` or section label)
- `ExplorationCharacterDetailResponse` contract: extend with `relationships: ExplorationRelationshipItem[]` replacing or supplementing `relatedEntities: string[]`
- New API endpoint needed: `GET /projects/{id}/exploration/relationships` for the standalone tab's project-wide relationship list

</code_context>

<deferred>
## Deferred Ideas

- Graph visualization (node/edge canvas) — visual graph navigation is a natural Phase 7+ feature once the relationship data model is proven
- Knowledge-state spoiler filtering (what did this character know *before* chapter N) — the spoiler-aware version of KNOW-01 deferred; v1 shows all facts ordered by section
- Relationship editing from the exploration surface — curation remains the correction surface (Phase 4 decision)
- Automated relationship inference beyond what extraction already produced — out of v1 scope per PROJECT.md

None — discussion stayed within Phase 6 scope.

</deferred>

---

*Phase: 06-relationship-knowledge-views*
*Context gathered: 2026-04-13*
