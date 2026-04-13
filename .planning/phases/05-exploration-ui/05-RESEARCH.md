# Phase 5: Exploration UI - Research

**Researched:** 2026-04-13
**Domain:** Project-scoped exploration surfaces for characters, events, evidence, search, filters, and spoiler boundaries
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Exploration stays inside the existing project experience.
- Phase 5 introduces a dedicated exploration surface alongside the current overview and curation experience.
- Character exploration and timeline exploration share one project-scoped search and filter state.
- The first character browse surface is a visual character atlas, not a plain table.
- Character detail shows aliases, summary, related entities or relationship stubs, and supporting evidence without leaving the project route.
- Character detail is read-first and evidence-first; Phase 4 remains the correction surface.
- The first timeline prioritizes readable narrative ordering and metadata over chart-heavy novelty.
- Timeline items expose event title, summary, participants, location or section metadata, and evidence access.
- Incomplete ordering data must still render with explicit uncertainty cues.
- Search is project-scoped across characters, events, locations, organizations, and aliases from the active revision.
- Filters support character, location, and story-section narrowing when data exists.
- Search and filter controls stay exploratory and easy to clear instead of behaving like dense admin forms.
- Spoiler control uses a story-progress boundary such as chapter, episode, or equivalent section label.
- The spoiler boundary narrows revealed exploration data before the user sees it.
- Evidence inspection stays inline through drawers, expandable cards, or adjacent panels.

### the agent's Discretion
- Exact route and tab structure inside the project page
- Exact card density and responsive layout
- Exact query-param model for shared exploration state
- Exact empty-state copy and fallback treatment when section data is sparse

### Deferred Ideas (OUT OF SCOPE)
- Relationship graph navigation across connected entities
- Knowledge-state views and deeper per-character knowledge timelines
- Collaborative exploration and shared annotation
- Public lore atlas publishing

</user_constraints>

<research_summary>
## Summary

Phase 5 should extend the existing project workspace instead of creating a second product surface. The current app already has a stable project route, a panel-based overview shell, and a curation workspace that proves list/detail loading patterns work well in this codebase. The exploration work should reuse that shell and move the product from "inspect and correct records" to "browse the story as a lore atlas" without breaking the current reopen-to-project behavior.

The backend already has most of the source material needed for exploration, but it does not yet offer one shared query model for characters, timeline records, full-project search, and spoiler filtering. The strongest fit is a dedicated exploration read layer that sits beside the curation services and always reads active-revision, canonical-preferred data. That service should normalize aliases, relationship stubs, participants, locations, section labels, and evidence payloads into stable response shapes the UI can reuse across character and timeline surfaces.

The Phase 5 UI should not start with a graph or chart library-first approach. The repo's current visual language is parchment-toned, panel-based, and card-friendly, and the user explicitly wants readable narrative ordering over chart-heavy novelty. A card atlas for characters and a vertically readable timeline with evidence drawers are the best first move. Shared search, filter chips, and spoiler-boundary controls should sit above both views and persist in the route so users can move between character and timeline modes without losing their exploration context.

**Primary recommendation:** build Phase 5 in four waves: lock backend exploration contracts first, ship the character atlas and detail surface second, ship the timeline and inline evidence interaction third, then connect shared search/filter/spoiler state and browser verification last.
</research_summary>

<project_constraints>
## Project Constraints

- The product remains browser-first and optimized for fans and lore explorers rather than professional analysis tooling.
- Exploration reads must respect active-revision and canonical-precedence behavior established in earlier phases.
- Evidence remains first-class. Exploration UI should never bury or drop supporting excerpts in favor of purely decorative visualization.
- Phase 5 must not pull Phase 6 graph-navigation or knowledge-state scope forward.

</project_constraints>

<standard_stack>
## Standard Stack

### Core
| Library | Purpose | Why Standard |
|---------|---------|--------------|
| Existing FastAPI + SQLAlchemy service | Exploration query endpoints and server-side filtering | The project API already owns active-revision reads and camelCase contracts |
| Existing Pydantic `projects.py` schemas | Character, timeline, search, and filter response models | Keeps the API contract stable and consistent with curation and overview endpoints |
| Next.js App Router + React client components | Exploration shell, card atlas, detail panels, and timeline surface | The project workspace is already implemented in this stack |
| Existing Playwright setup | Browser verification of cross-view search, filters, and spoiler behavior | The repo already uses Playwright for project workflows |

### Supporting
| Tool/Pattern | Purpose | When to Use |
|--------------|---------|-------------|
| Existing `project-overview.tsx` shell | Host the exploration workspace next to overview and curation | Use instead of building a second top-level route tree |
| Existing `contracts.ts` and `projects.ts` API clients | Typed request/response wiring for exploration endpoints | Extend instead of introducing a new frontend API layer |
| Existing `globals.css` panel and card language | Character atlas cards, filter chips, timeline cards, evidence drawers | Extend while preserving the current parchment-like product identity |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Dedicated exploration read layer | Reuse Phase 3 list endpoints directly in the UI | Too little structure for shared search, spoiler filtering, detail payloads, and cross-view consistency |
| Card atlas + readable timeline | Graph canvas or chart-first timeline in Phase 5 | Pulls Phase 6 complexity forward and fights the user's readability-first direction |
| Project-route query state | Local component-only filter state | Easier short-term, but breaks cross-view continuity and deep linking |

</standard_stack>

<architecture_patterns>
## Architecture Patterns

### Pattern 1: Exploration Read Layer
**What:** Add a dedicated service/repository pair for exploration queries that returns active-revision, canonical-preferred entities in exploration-specific shapes.

**When to use:** Any character, timeline, search, filter, or spoiler-boundary read in Phase 5.

**Why:** The existing Phase 3 and Phase 4 endpoints are useful sources, but they are not shaped around cross-view exploration needs.

### Pattern 2: Shared Exploration State
**What:** Keep search text, active filters, selected view, and spoiler boundary in one project-scoped state model, preferably mirrored in URL search params.

**When to use:** Whenever the user switches between character and timeline views or opens an entity detail surface.

**Why:** Phase 5 explicitly wants shared search/filter behavior across views.

### Pattern 3: Read-Heavy Detail Surfaces
**What:** Use one browse surface plus one detail surface, with inline evidence inspection and navigation back into the explorer state.

**When to use:** Character cards, event cards, and evidence inspection.

**Why:** The user wants exploration, not a second edit workspace. Detail views should feel inspectable and grounded.

### Anti-Patterns to Avoid
- Reusing curation detail payloads as the final exploration contract without reshaping them for browsing.
- Building a chart or graph first and then forcing the data model around the visualization.
- Applying spoiler tags after the user already sees entity names or event summaries that should have been hidden.
- Treating search as frontend-only text filtering over incomplete client-side lists when the requirement spans multiple record types and aliases.

</architecture_patterns>

<dont_hand_roll>
## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Exploration route split | Separate `/explore` application surface | Extend the existing project route and workspace shell | Keeps reopen and project context predictable |
| Search/filter state | Independent state per view | One shared exploration state model | Required for cross-view continuity |
| Evidence drill-in | Full-page evidence route | Inline drawer/panel or expandable card | Preserves exploration context |
| Search indexing | New dedicated search engine for v1 | Server-side active-revision query helpers over existing records | The data volume and scope do not justify a second system yet |

</dont_hand_roll>

<common_pitfalls>
## Common Pitfalls

### Pitfall 1: Character and timeline views drift into separate mini-products
**What goes wrong:** Search, filters, and selected scope do different things depending on the view.

**How to avoid:** Define one shared exploration state contract before building either surface.

### Pitfall 2: Spoiler controls become cosmetic only
**What goes wrong:** The UI shows all names and summaries, then adds a spoiler badge after the fact.

**How to avoid:** Apply spoiler-boundary filtering in the read layer and in the client rendering path before record content is displayed.

### Pitfall 3: Search is scoped too narrowly
**What goes wrong:** Users can search visible character names but not aliases, event summaries, locations, or organizations.

**How to avoid:** Make the backend search endpoint aggregate across entity types and alias-bearing attributes from the active revision.

### Pitfall 4: Exploration detail quietly turns into curation
**What goes wrong:** Character detail becomes another form-heavy mutation panel instead of a browse-first lore page.

**How to avoid:** Keep exploration detail read-first and route users back to Phase 4 surfaces for actual edits.

</common_pitfalls>

<key_insight>
## Key Insight

Phase 5 is the first time the product feels like a lore explorer instead of a processing pipeline with admin tooling attached. The implementation should therefore optimize for stable browsing contracts, readable story presentation, and preserved context between views more than for exotic visualization.

</key_insight>

<sources>
## Sources

### Primary (HIGH confidence)
- `.planning/phases/05-exploration-ui/05-CONTEXT.md`
- `.planning/ROADMAP.md`
- `.planning/REQUIREMENTS.md`
- `apps/web/src/components/project/project-overview.tsx`
- `apps/web/src/components/project/project-curation-workspace.tsx`
- `apps/web/src/app/projects/[projectId]/page.tsx`
- `apps/web/src/lib/api/contracts.ts`
- `apps/web/src/lib/api/projects.ts`
- `services/api/app/api/projects.py`
- `services/api/app/services/project_records.py`
- `services/api/app/schemas/projects.py`

### Secondary (MEDIUM confidence)
- `apps/web/src/app/globals.css`
- `apps/web/tests/project-curation.spec.ts`
- `services/api/tests/api/test_project_record_lists.py`
- `.planning/phases/04-manual-curation/04-RESEARCH.md`

### Tertiary (LOW confidence - needs validation)
- No external web research was used in this run. Remaining uncertainty is around exact event ordering and section metadata quality in current extracted records.

</sources>
