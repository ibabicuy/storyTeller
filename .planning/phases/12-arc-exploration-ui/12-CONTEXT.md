# Phase 12: Arc Exploration UI - Context

**Gathered:** 2026-05-13
**Status:** Ready for planning

<domain>
## Phase Boundary

Users can see, browse, and navigate story arcs in the project workspace and toggle the timeline between narrative and chronological order. Delivers: a new Arcs tab in the exploration workspace showing arc cards with expandable event lists, arc origin badges distinguishing auto-extracted vs manually created arcs, full arc CRUD in the UI (create/rename/delete arcs, add/remove events), and a narrative/chronological order toggle inside the Timeline tab.

Requirements covered: ARC-02 (browse arcs + member events), ARC-07 (timeline order toggle).
Also delivers ARC-04/ARC-05/ARC-06 UI surface (the API already exists from Phase 11).

</domain>

<decisions>
## Implementation Decisions

### Arcs tab placement
- **D-01:** Arcs is a 5th top-level tab in the exploration workspace, alongside Characters / Timeline / Relationships / Graph. Uses the same `shadcn Tabs` + `AnimatePresence` tab infrastructure already in `project-exploration-workspace.tsx`.
- **D-02:** Tabs stay independent — selecting an arc in the Arcs tab does NOT filter or highlight events in the Timeline tab. Each tab is its own lens.

### Arc list layout
- **D-03:** Arc list shows collapsed arc cards. Each card displays: arc name, origin badge (`auto` / `manual`), event count. Clicking a card expands it inline to show member events.
- **D-04:** Expanded arc card shows member event rows with event name and a remove button (X). An "Add events" button opens a searchable event picker (shadcn Command/Combobox pattern) for adding events to the arc.

### Arc CRUD interactions
- **D-05:** Create arc: inline "New arc" button at the top of the Arcs tab. Clicking it expands to an inline name input — no modal. On submit, calls `POST /api/projects/{id}/arcs`.
- **D-06:** Rename arc: pencil icon on the arc card header enters in-place edit mode on the name field. Confirm on blur or Enter.
- **D-07:** Delete arc: trash icon on the arc card. Inline confirmation replaces the card header with "Confirm delete? [Yes] [Cancel]" — no modal. Matches curation workspace inline confirm pattern.

### Event-arc assignment
- **D-08:** Add events to arc: "Add events" button inside the expanded arc card opens a searchable event picker (shadcn Command). Shows all project events; already-member events visually marked. Selecting adds via `POST /api/projects/{id}/arcs/{arcId}/events`.
- **D-09:** Remove event from arc: X button on each event row inside expanded arc card. Calls `DELETE /api/projects/{id}/arcs/{arcId}/events/{eventId}`.

### Timeline order toggle
- **D-10:** Toggle lives inside the Timeline tab header, above the event list. Not in the shared filter bar — it's Timeline-specific.
- **D-11:** Default order: narrative order (story position). Chronological order is the alternate.
- **D-12:** Toggle UI: segmented button (two buttons "Narrative" / "Chronological", active state highlighted). Mirrors the existing shadcn `TabsList` look for visual consistency — two `ToggleGroup` items or equivalent.
- **D-13:** When chronological order is active, events without a `chronological_order` value (null) are sorted to the bottom with a visual indicator (e.g., "no in-world time" label).

### Arc badges in Timeline
- **D-14:** Timeline event cards show small arc-name badges listing which arcs the event belongs to. Consistent with existing badge patterns in the codebase. Badges only show if the event belongs to at least one arc.

### Claude's Discretion
- Exact icon choices for the arc tab (a `BookOpen` or `Layers` lucide icon — pick what fits)
- Exact layout within expanded arc card (spacing, event row density)
- Event picker debounce and search behavior
- Animation for arc card expand/collapse (use existing `listItemVariants` / Framer Motion patterns)
- Empty state for Arcs tab when no arcs exist yet
- Focus and keyboard navigation behavior within inline edit fields
- Badge color for arc badges in Timeline (use accent-soft or muted from Print Journal palette)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition & requirements
- `.planning/ROADMAP.md` — Phase 12 goal, success criteria, ARC-02 and ARC-07 requirements
- `.planning/REQUIREMENTS.md` — Full requirement definitions for ARC-02, ARC-07 (and ARC-04/05/06 being surfaced in UI)

### Backend — arc API (Phase 11, fully built)
- `services/api/app/api/arcs.py` — All 7 arc endpoints: list, get, create, update, delete arc; add/remove event. Read before planning to avoid re-implementing.
- `services/api/app/schemas/arcs.py` — `ArcResponse`, `ArcListItemResponse`, `ArcEventResponse` Pydantic schemas — these are the response contracts the frontend consumes.
- `services/api/app/repositories/arcs.py` — Repository functions; `ArcEventAlreadyMember` / `ArcEventNotFound` errors to handle in frontend error states.

### Frontend — exploration workspace (base for new Arcs tab)
- `apps/web/src/components/project/project-exploration-workspace.tsx` — Current workspace with `ExplorationView` union type and tab infrastructure; Phase 12 adds `"arcs"` to this union.
- `apps/web/src/components/project/project-timeline-view.tsx` — Timeline component to extend with the order toggle.
- `apps/web/src/lib/api/contracts.ts` — `ExplorationTimelineItemResponse` (has `narrativeOrder` field); `ArcListItemResponse` / `ArcResponse` shapes to add for frontend API types.
- `apps/web/src/lib/api/projects.ts` — API client functions; arc API client calls go here.

### Design system (established in Phase 7)
- `.planning/phases/07-ui-polish-interactivity/07-CONTEXT.md` — Print Journal palette, Framer Motion editorial motion vibe, shadcn/ui patterns, typography rules — all new components must follow these.
- `apps/web/src/lib/motion/variants.ts` — Existing motion variants to reuse (listContainerVariants, listItemVariants, cardSelectVariants).
- `apps/web/src/app/globals.css` — Current CSS token system; arc components use existing tokens.

### Prior phase context
- `.planning/phases/06-relationship-knowledge-views/06-CONTEXT.md` — Tab pattern, in-place navigation history, evidence drawer reuse rules.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `shadcn Tabs` + `AnimatePresence mode="wait"` crossfade — already used in `project-exploration-workspace.tsx`; add `"arcs"` as 5th view value
- `listContainerVariants` / `listItemVariants` / `cardSelectVariants` from `apps/web/src/lib/motion/variants.ts` — use for arc card list and expand animations
- `Badge` (shadcn) — already used for entity type labels; reuse for arc origin badge (`auto` / `manual`) and arc-name badges in Timeline
- `ScrollArea` (shadcn) — used in Timeline and character atlas; use for arc list
- `useMotionPreset` hook — already wraps Framer Motion variants with `prefers-reduced-motion` support; use in new arc components

### Established Patterns
- Inline edit: curation workspace uses pencil + in-place input pattern (see `project-curation-detail.tsx`)
- Inline confirm: curation workspace shows inline "Confirm?" before destructive actions
- Event picker: no existing Command/Combobox yet for events — new component needed, but shadcn `Command` primitive is installed
- `ExplorationView` union type in `project-exploration-workspace.tsx` — extend with `"arcs"`

### Integration Points
- `project-exploration-workspace.tsx`: add `"arcs"` to `ExplorationView`, add `Share2` or similar lucide icon + "Arcs" label to `TabsList`, add `TabsContent` rendering new `ProjectArcsView` component
- `project-timeline-view.tsx`: add order toggle state (narrative / chronological), sort logic on `narrativeOrder` vs `chronologicalOrder`, arc-name badges on event cards
- `apps/web/src/lib/api/projects.ts`: add arc API functions (`listArcs`, `createArc`, `updateArc`, `deleteArc`, `addEventToArc`, `removeEventFromArc`)
- `apps/web/src/lib/api/contracts.ts`: add `ArcListItemResponse`, `ArcResponse`, `ArcEventResponse` TypeScript interfaces matching backend schemas

</code_context>

<specifics>
## Specific Ideas

- Arc tab should feel like a natural 5th lens, not a bolt-on. The editorial/Print Journal aesthetic from Phase 7 carries through.
- The inline CRUD pattern (no modals for simple name operations) matches the established curation workspace interaction language.
- Arc origin badge (`auto` / `manual`) is the key differentiator surfacing a meaningful distinction from Phase 10 extraction.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within Phase 12 scope.

</deferred>

---

*Phase: 12-arc-exploration-ui*
*Context gathered: 2026-05-13*
