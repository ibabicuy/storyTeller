# Phase 8: Graph Visualization — Context

**Gathered:** 2026-04-18
**Status:** Ready for planning

<domain>
## Phase Boundary

Add interactive 2D/3D graph views for character relationships and the event timeline inside the existing exploration workspace. Users can switch between graph and table views, click nodes to open entity detail panels in context, and the graph respects all shared search/filter/spoiler state already in place.

This phase is ONLY the graph canvas + 2D/3D toggle + in-graph detail panel. It does NOT add new API endpoints (all data comes from existing exploration endpoints), does NOT touch curation, and does NOT change the Characters/Timeline/Relationships tabs.

</domain>

<decisions>
## Implementation Decisions

### Graph tab placement
- **D-01:** A new **4th tab "Graph"** is added to the exploration workspace tab list: Characters / Timeline / Relationships / **Graph**
- **D-02:** The existing Characters, Timeline, and Relationships tabs remain exactly as-is — no changes to those tabs
- **D-03:** The Graph tab contains both the character relationship graph and the event timeline graph, with a sub-toggle to switch between the two graph subjects

### 2D/3D toggle
- **D-04:** The Graph tab header has a 2D ↔ 3D toggle button (default: 2D)
- **D-05:** The same 2D/3D state applies to whichever graph subject is active (character or event)
- **D-06:** Toggle persists within the tab session; does not reset on subject switch

### Node click — detail panel
- **D-07:** Clicking a node opens the entity's detail panel in a **side panel beside the canvas** — the canvas shrinks to ~60% width, the detail panel occupies ~40% on the right
- **D-08:** The detail panel re-uses existing components: `ProjectCharacterDetail` for character nodes, a lightweight event summary card for event nodes (no full detail component exists yet for events in the graph context)
- **D-09:** Closing the detail panel (via X or clicking empty canvas) returns to full-width graph

### Timeline graph edge design
- **D-10:** Event nodes in the timeline graph are connected by **chronological order** — a directed edge from event N to event N+1 based on timeline position
- **D-11:** No cross-event edges for shared characters in the timeline graph (that's a future enhancement)
- **D-12:** Edge direction is indicated by arrow on the target side; left-to-right or top-to-bottom flow layout preferred

### Node appearance
- **D-13:** Each node is a **colored circle** with the canonical name as a text label below/beside it
- **D-14:** Node size is proportional to evidence count (min size so labels remain readable)
- **D-15:** Character nodes: primary color (blue-ish). Event nodes: secondary color (amber/orange). Consistent with existing badge colors in the app.
- **D-16:** Edge labels show `relationshipType` — always visible (not just on hover) at a smaller font size

### Library
- **D-17:** Use **`react-force-graph`** npm package — it provides both `ForceGraph2D` and `ForceGraph3D` components with identical data format, making the 2D/3D toggle a simple component swap. The 3D variant uses three.js under the hood.
- **D-18:** No other graph/canvas library is needed

### Data sourcing
- **D-19:** Character graph data comes from the existing `/exploration/relationships` API response (already in `relationshipList` state)
- **D-20:** Event graph data comes from the existing `/exploration/timeline` API response (already in `timeline` state)
- **D-21:** No new API endpoints required for this phase
- **D-22:** Spoiler boundary and search/filter state is already applied server-side — the graph simply renders whatever is in the existing state, inheriting filtering automatically

### Canvas behavior
- **D-23:** Canvas supports pan and zoom natively (react-force-graph provides this)
- **D-24:** Canvas has a fixed minimum height of 600px; it expands to fill available vertical space
- **D-25:** A "fit to view" button resets zoom/pan to show all nodes

### Claude's Discretion
- Force simulation parameters (link strength, charge, collision radius)
- Exact color hex values (must match the existing Tailwind token palette from the app)
- Animation duration for detail panel slide-in
- Empty state when no relationships exist
- Loading skeleton for graph initialization

</decisions>

<specifics>
## Specific Ideas

- "Obsidian-canvas style" — the reference is Obsidian's interactive graph: draggable nodes, force-directed layout, zoom/pan, click-to-focus. The app should feel like that, but embedded inside the existing workspace rather than full-screen.
- The 2D/3D toggle should be a small segmented button (like a pill toggle), not a full dropdown.
- The character relationship graph is the primary graph; the event timeline graph is secondary (shown via a subject sub-toggle within the Graph tab).

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase 8 requirements
- `.planning/ROADMAP.md` §"Phase 8: Graph Visualization" — Goal, success criteria (GRAPH-01 through GRAPH-04), UI hint flag

### Existing exploration workspace (integration target)
- `apps/web/src/components/project/project-exploration-workspace.tsx` — Current 3-tab workspace; the Graph tab slots in here. Contains shared filter/spoiler state and data-loading patterns to follow.
- `apps/web/src/components/project/project-character-detail.tsx` — Character detail component to re-use when a character node is clicked
- `apps/web/src/lib/api/contracts.ts` — `ExplorationRelationshipListResponse` and `ExplorationTimelineResponse` shapes that feed the graph
- `apps/web/src/lib/api/projects.ts` — Existing fetch functions for exploration endpoints

### Design system (must stay consistent)
- `apps/web/src/components/project/project-exploration-workspace.tsx` — Tab shell pattern (shadcn Tabs + AnimatePresence + useMotionPreset) to replicate for Graph tab
- `apps/web/src/lib/motion/use-motion-preset.ts` — Reduced-motion hook; graph transitions must use this
- `apps/web/tailwind.config.ts` (or equivalent) — Color tokens: use CSS variables (`var(--primary)`, `var(--secondary)`, etc.) for node colors, not hardcoded hex

### No external specs beyond this CONTEXT.md
- Requirements are fully captured in decisions above and ROADMAP.md

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `ProjectCharacterDetail` — already built; re-use directly for the in-graph character detail panel
- `ProjectEvidenceDrawer` — already built; can be shown below the in-graph detail if evidence is needed
- `useMotionPreset` + `tabContentVariants` — use for Graph tab enter/exit animation and panel slide-in
- `ExplorationRelationshipListResponse` / `ExplorationTimelineResponse` — already in workspace state; transform to graph node/edge format in a local util

### Established Patterns
- Tabs: shadcn `Tabs` in controlled mode with `AnimatePresence mode="wait"` crossfade keyed on active tab — the Graph tab must follow this exact pattern
- Detail panel beside list: `grid-cols-1 lg:grid-cols-2 gap-6 items-start` — used in Characters and Timeline tabs; same grid should work for graph + detail panel
- Filter state lives outside tabs at workspace level — Graph tab reads from the same `filters` state, no duplication
- Motion: `useMotionPreset` collapses transforms for `prefers-reduced-motion` — required on all new animated elements

### Integration Points
- New `ProjectGraphView` component inserted as a `TabsContent value="graph"` inside `ProjectExplorationWorkspace`
- The `ExplorationView` union type in workspace state must be extended: `"characters" | "timeline" | "relationships" | "graph"`
- `handleViewChange` switch in workspace must reset drawer state when navigating to/from graph tab
- react-force-graph renders into a `<div>` with a known pixel height; that height must be responsive (use `useRef` + `ResizeObserver` or a fixed `min-h-[600px]`)

</code_context>

<deferred>
## Deferred Ideas

- Cross-event edges based on shared characters (linking events that share the same character) — deferred to a future graph enhancement phase
- Full-screen / maximized graph mode — not in scope for Phase 8
- Node search / highlight within the graph canvas — deferred
- Graph export (PNG/SVG) — deferred
- Cluster grouping by character role or event type — deferred

</deferred>

---

*Phase: 08-graph-visualization*
*Context gathered: 2026-04-18*
