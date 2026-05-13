# Phase 12: Arc Exploration UI - Research

**Researched:** 2026-05-13
**Domain:** React/Next.js UI, shadcn/ui (@base-ui primitives), Framer Motion, FastAPI schema extension
**Confidence:** HIGH

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** Arcs is a 5th top-level tab in the exploration workspace, alongside Characters / Timeline / Relationships / Graph. Uses the same `shadcn Tabs` + `AnimatePresence` tab infrastructure already in `project-exploration-workspace.tsx`.
- **D-02:** Tabs stay independent — selecting an arc does NOT filter or highlight events in the Timeline tab.
- **D-03:** Arc list shows collapsed arc cards. Each card displays: arc name, origin badge (`auto` / `manual`), event count. Clicking a card expands it inline to show member events.
- **D-04:** Expanded arc card shows member event rows with event name and a remove button (X). An "Add events" button opens a searchable event picker for adding events to the arc.
- **D-05:** Create arc: inline "New arc" button at the top of the Arcs tab. Clicking it expands to an inline name input — no modal. On submit, calls `POST /api/projects/{id}/arcs`.
- **D-06:** Rename arc: pencil icon on the arc card header enters in-place edit mode on the name field. Confirm on blur or Enter.
- **D-07:** Delete arc: trash icon on the arc card. Inline confirmation replaces the card header with "Confirm delete? [Yes] [Cancel]" — no modal.
- **D-08:** Add events to arc: "Add events" button inside expanded arc card opens a searchable event picker. Shows all project events; already-member events visually marked. Selecting adds via `POST /api/projects/{id}/arcs/{arcId}/events`.
- **D-09:** Remove event from arc: X button on each event row inside expanded arc card. Calls `DELETE /api/projects/{id}/arcs/{arcId}/events/{eventId}`.
- **D-10:** Toggle lives inside the Timeline tab header, above the event list. Not in the shared filter bar.
- **D-11:** Default order: narrative order (story position). Chronological order is the alternate.
- **D-12:** Toggle UI: segmented button (two buttons "Narrative" / "Chronological", active state highlighted). Mirrors the existing `TabsList` look.
- **D-13:** When chronological order is active, events without a `chronological_order` value (null) are sorted to the bottom with a visual indicator (e.g., "no in-world time" label).
- **D-14:** Timeline event cards show small arc-name badges listing which arcs the event belongs to. Badges only show if the event belongs to at least one arc.

### Claude's Discretion

- Exact icon choices for the arc tab (BookOpen or Layers lucide icon)
- Exact layout within expanded arc card (spacing, event row density)
- Event picker debounce and search behavior
- Animation for arc card expand/collapse (use existing `listItemVariants` / Framer Motion patterns)
- Empty state for Arcs tab when no arcs exist yet
- Focus and keyboard navigation behavior within inline edit fields
- Badge color for arc badges in Timeline (use accent-soft or muted from Print Journal palette)

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within Phase 12 scope.
</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| ARC-02 | User can browse extracted arcs and see which events belong to each arc | Arc list endpoint (`GET /api/projects/{id}/arcs`) returns `ArcListItemResponse`; detail endpoint (`GET /api/projects/{id}/arcs/{arcId}`) returns full `ArcResponse` with event list |
| ARC-07 | Timeline view supports both narrative order and chronological order — user can toggle between them | `ExplorationTimelineItemResponse` has `narrativeOrder` field. `chronologicalOrder` is on `NarrativeRecord` DB model but NOT currently in the timeline response schema — backend schema extension required. Arc badge data also not in timeline response — requires separate arc list fetch and client-side join. |
| ARC-04 | User can create a named arc manually | `POST /api/projects/{id}/arcs` with `{ name, description? }` body |
| ARC-05 | User can add or remove events from any arc | `POST /api/projects/{id}/arcs/{arcId}/events` and `DELETE /api/projects/{id}/arcs/{arcId}/events/{eventId}` |
| ARC-06 | User can rename or delete an arc | `PATCH /api/projects/{id}/arcs/{arcId}` and `DELETE /api/projects/{id}/arcs/{arcId}` |
</phase_requirements>

---

## Summary

Phase 12 is a pure-frontend phase with one required backend schema extension. The arc CRUD API (7 endpoints) is fully built and tested from Phase 11. The frontend work decomposes into three areas: (1) a new `ProjectArcsView` component tree with arc cards, inline CRUD, and an event picker; (2) extending `ProjectTimelineView` with an order toggle and arc-name badges; and (3) adding arc API client functions to `projects.ts` and TypeScript contracts to `contracts.ts`.

The single backend gap is that `ExplorationTimelineItemResponse` does not expose `chronologicalOrder` or arc membership. `chronological_order` already exists on `NarrativeRecord` in the DB model but is not serialized into the timeline response. Arc membership requires a separate lookup (either enriching the timeline query or fetching arcs separately on the frontend). The simpler and safer approach is: (1) add `chronologicalOrder: number | null` to the backend timeline item schema, and (2) fetch the full arc list once when the Arcs/Timeline tab loads, then derive event-arc membership client-side from the arc `events[]` arrays.

The existing frontend stack provides all needed primitives: `@base-ui/react ^1.4.0` for Tabs, `motion/react ^12` for animation, shadcn `Badge`/`Button`/`Input`/`ScrollArea`, and `lucide-react ^1.8.0` for icons. No new dependencies are needed. A lightweight inline combobox for the event picker already has a precedent in `project-curation-workspace.tsx` (`RecordCombobox`) — replicate that pattern rather than adding cmdk.

**Primary recommendation:** Extend the timeline schema on the backend first (add `chronologicalOrder`), then build the Arcs tab and timeline toggle as three focused task sets following the established component, variant, and motion patterns from Phases 5–7.

---

## Standard Stack

### Core (all already installed — no new dependencies)

| Library | Version | Purpose | Status |
|---------|---------|---------|--------|
| `react` | 19.2.0 | Component model | Installed [VERIFIED: package.json] |
| `next` | 16.1.0 | App router, client components | Installed [VERIFIED: package.json] |
| `@base-ui/react` | ^1.4.0 | Tabs primitive (used by shadcn Tabs wrapper) | Installed [VERIFIED: package.json] |
| `motion` (motion/react) | ^12.38.0 | Framer Motion — AnimatePresence, variants | Installed [VERIFIED: package.json] |
| `lucide-react` | ^1.8.0 | Icons: Pencil, Trash2, Plus, X, BookOpen/Layers, ChevronDown | Installed [VERIFIED: package.json] |
| `class-variance-authority` | ^0.7.1 | CVA for variant-based classnames | Installed [VERIFIED: package.json] |
| `tailwind-merge` | ^3.5.0 | `cn()` utility | Installed [VERIFIED: package.json] |

### shadcn/ui Components (already scaffolded)

| Component | File | Used By |
|-----------|------|---------|
| `Badge` | `components/ui/badge.tsx` | Arc origin badges, arc-name Timeline badges |
| `Button` | `components/ui/button.tsx` | Inline CTA buttons |
| `Input` | `components/ui/input.tsx` | Inline name input for create/rename, event picker search |
| `ScrollArea` | `components/ui/scroll-area.tsx` | Arc list scroll container |
| `Tabs` / `TabsList` / `TabsTrigger` / `TabsContent` | `components/ui/tabs.tsx` | Order toggle (reuse TabsList styling) |

[VERIFIED: listed files exist in `apps/web/src/components/ui/`]

### Notably Absent (do NOT add)

- `cmdk` — not installed, not needed. Use the `RecordCombobox` inline pattern from `project-curation-workspace.tsx` [VERIFIED: cmdk not in node_modules].
- `@radix-ui/react-toggle-group` — not installed. Use two styled `Button` components or reuse `TabsList` styling for the segmented toggle [VERIFIED: no Radix packages in node_modules].

---

## Architecture Patterns

### Recommended File Structure

```
apps/web/src/
├── components/project/
│   ├── project-exploration-workspace.tsx   — extend: add "arcs" to ExplorationView
│   ├── project-timeline-view.tsx           — extend: order toggle + arc badges
│   ├── project-arcs-view.tsx               — NEW: arc list + CRUD shell
│   ├── project-arc-card.tsx                — NEW: single arc card (collapsed + expanded)
│   └── project-arc-event-picker.tsx        — NEW: searchable event picker (RecordCombobox variant)
└── lib/api/
    ├── contracts.ts    — add ArcListItemResponse, ArcResponse, ArcEventResponse interfaces
    └── projects.ts     — add listArcs, getArc, createArc, updateArc, deleteArc,
                          addEventToArc, removeEventFromArc
services/api/app/
├── schemas/projects.py  — add chronologicalOrder to ExplorationTimelineItemResponse
└── services/project_exploration.py — populate chronological_order in _build_timeline_item
```

### Pattern 1: Tab Extension (add "arcs" as 5th view)

`ExplorationView` type in `project-exploration-workspace.tsx` currently:
```typescript
type ExplorationView = "characters" | "timeline" | "relationships" | "graph";
```

Extend to:
```typescript
type ExplorationView = "characters" | "timeline" | "relationships" | "graph" | "arcs";
```

`TabsList` currently uses `grid-cols-4` — update to `grid-cols-5`. Add `TabsTrigger value="arcs"` with a `BookOpen` or `Layers` lucide icon. Add `TabsContent value="arcs"` rendering `<ProjectArcsView>`.

The `handleViewChange` function should reset drawer state for the arcs tab (set to empty/neutral — arcs tab has no evidence drawer).

[VERIFIED: current tab infrastructure read from `project-exploration-workspace.tsx`]

### Pattern 2: Arc Card Inline Expand/Collapse

The arc card is a controlled expand/collapse driven by local state. Use `AnimatePresence` with `listItemVariants` for the expanded body entry:

```typescript
// Source: apps/web/src/lib/motion/variants.ts (verified in session)
const [expandedArcId, setExpandedArcId] = useState<string | null>(null);

// Toggle expand
function toggleArc(arcId: string) {
  setExpandedArcId(prev => prev === arcId ? null : arcId);
}

// In render:
<AnimatePresence>
  {expandedArcId === arc.arcId && (
    <motion.div
      key="arc-body"
      variants={listItemVariants}
      initial="hidden"
      animate="visible"
      exit="hidden"
    >
      {/* event list + add events button */}
    </motion.div>
  )}
</AnimatePresence>
```

[VERIFIED: `listItemVariants` has `hidden`/`visible` states only — use as collapse target]

### Pattern 3: Inline CRUD (no modals)

**Create arc** — inline form at top of arc list:
```typescript
// State machine: "idle" | "creating"
const [createState, setCreateState] = useState<"idle" | "creating">("idle");
const [newArcName, setNewArcName] = useState("");

// "idle" renders a "+ New arc" button
// "creating" renders an Input + "Create" button + "Cancel" link
// On submit: call createArc(projectId, { name: newArcName })
// On success: refetch arc list, collapse to idle
```

**Rename arc** — in-place edit on card header:
```typescript
// Per-card state: "viewing" | "renaming" | "confirming-delete"
// "renaming" replaces name text with <Input defaultValue={arc.name} />
// Blur OR Enter submits via PATCH; Escape reverts
```

**Delete arc** — inline confirmation (curation workspace pattern):
```typescript
// "confirming-delete" state replaces card header with:
// "Delete this arc? [Yes, delete] [Cancel]"
// On confirm: call deleteArc(projectId, arcId), remove from local list
```

[VERIFIED: `project-curation-detail.tsx` confirms `removeRelationshipId` inline confirm pattern; `project-curation-workspace.tsx` has `RecordCombobox` for the picker shape]

### Pattern 4: Event Picker (RecordCombobox clone)

No cmdk or external dependency. The existing `RecordCombobox` in `project-curation-workspace.tsx` is the exact pattern: a controlled `<Input>` with `role="combobox"`, a `<ul role="listbox">` dropdown, outside-click detection via `useRef` + `useEffect`, and filter-as-you-type. For the arc event picker:

- Show all project events (sourced from the `timeline.items` already in workspace state, or a fresh `listArcs` call for the detail arc's event list)
- Already-member events rendered with a checkmark or strikethrough and `aria-selected=true`
- Selecting a non-member event calls `addEventToArc(projectId, arcId, { eventId })`
- Error state for 409 (already a member) shown inline

[VERIFIED: `RecordCombobox` implementation read from project-curation-workspace.tsx lines 33–120]

### Pattern 5: Timeline Order Toggle

Segmented control using two styled `<button>` elements sharing `TabsList`-like styling (not actual Tabs — avoids managing a second controlled Tabs state inside a TabsContent):

```typescript
// In project-timeline-view.tsx — add to props or own local state
const [order, setOrder] = useState<"narrative" | "chronological">("narrative");

// Sorted items based on order:
const sortedItems = useMemo(() => {
  if (order === "narrative") {
    return [...items].sort((a, b) => {
      if (a.narrativeOrder == null && b.narrativeOrder == null) return 0;
      if (a.narrativeOrder == null) return 1;
      if (b.narrativeOrder == null) return -1;
      return a.narrativeOrder - b.narrativeOrder;
    });
  }
  // chronological
  return [...items].sort((a, b) => {
    if (a.chronologicalOrder == null && b.chronologicalOrder == null) return 0;
    if (a.chronologicalOrder == null) return 1;
    if (b.chronologicalOrder == null) return -1;
    return a.chronologicalOrder - b.chronologicalOrder;
  });
}, [items, order]);
```

Events with `chronologicalOrder == null` in chronological mode sort last and show a `Badge variant="outline"` with label "no in-world time".

[VERIFIED: `ExplorationTimelineItemResponse` in contracts.ts has `narrativeOrder?: number | null` but does NOT have `chronologicalOrder` — backend extension needed]

### Pattern 6: Arc Badges in Timeline

Load arc list once per projectId (alongside existing timeline/characters load in `useEffect` of `project-exploration-workspace.tsx`). Build a lookup map: `eventId → arcName[]`. Pass to `ProjectTimelineView`:

```typescript
// In project-exploration-workspace.tsx:
const [arcList, setArcList] = useState<ArcListItemResponse[]>([]);

// In initial load useEffect — add listArcs call
// Build lookup: Map<eventId, arcName[]> from arc detail responses
// OR: use a dedicated endpoint that returns event→arc membership

// The arc list endpoint returns ArcListItemResponse (no events array).
// The arc detail endpoint returns ArcResponse with events[].
// Strategy: call GET /api/projects/{id}/arcs to list, then fetch each arc detail
// to get event membership — OR — call GET /api/projects/{id}/arcs/{arcId} for each arc.
// With potentially many arcs, batch approach: fetch all arc details in parallel.
```

**Alternative approach (preferred for simplicity):** On the Arcs tab load, fetch full `ArcResponse` for each arc. Cache the result in workspace state. Build event→arc map client-side from the events arrays. Pass as prop `eventArcMap: Map<string, string[]>` to `ProjectTimelineView`.

[VERIFIED: `ArcResponse.events` is an array of `ArcEventResponse` each with `eventId`. `ArcListItemResponse` does NOT include event IDs — only `eventCount`.]

### Anti-Patterns to Avoid

- **Using actual shadcn `Tabs` for the order toggle:** The order toggle is a two-state segmented button, not a tab container. Using `Tabs` would create a nested tabs situation and interfere with `AnimatePresence`. Use two `<button>` elements styled with `TabsList`-like Tailwind classes instead.
- **Calling `GET /api/projects/{id}/arcs/{arcId}` on every render:** Arc detail data (with events) is only needed when the Arcs tab is active. Fetch lazily on tab activation, cache in workspace state.
- **Mutating arc data without re-fetching:** After `createArc`/`deleteArc`/`updateArc`, re-fetch the arc list from the API rather than manually splicing local state. This avoids stale arc counts and ensures consistency.
- **Adding `chronologicalOrder` to frontend TypeScript before backend schema is extended:** Backend must add `chronologicalOrder` to `ExplorationTimelineItemResponse` first, then TypeScript contracts can be updated.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Searchable event picker | Custom Command palette | Extend `RecordCombobox` pattern from `project-curation-workspace.tsx` | Already proven, matches UX language, no new dependency |
| Expand/collapse animation | CSS `max-height` hack | `AnimatePresence` + `listItemVariants` | Handles unmount, respects `prefers-reduced-motion` via `useMotionPreset` |
| Order toggle segmented control | Custom toggle component | Two `<button>` elements with conditional Tailwind active classes | No dependency needed; `TabsList` styling available as reference |
| Arc state management | External state library | `useState` + local re-fetch pattern | Consistent with every existing component in codebase |
| Error handling for 409/404 | Custom error parser | Read error text from `requestJson` (already throws with message) | `requestJson` in `projects.ts` already extracts error body as string |

**Key insight:** The codebase is deliberately dependency-minimal (no Radix, no cmdk, no Zustand). Every pattern needed already exists locally.

---

## Backend Schema Gap (Critical)

### Gap 1: `chronologicalOrder` missing from timeline response

**Current state:** `ExplorationTimelineItemResponse` in `services/api/app/schemas/projects.py` has `narrative_order` but NOT `chronological_order`. The DB model `NarrativeRecord` has `chronological_order: Mapped[int | None]` [VERIFIED: models.py line 152]. The field is populated during arc extraction [VERIFIED: arc_extraction.py].

**Required change (backend, Wave 0 task):**

1. `services/api/app/schemas/projects.py` — add field to `ExplorationTimelineItemResponse`:
```python
chronological_order: int | None = Field(
    default=None,
    validation_alias="chronologicalOrder",
    serialization_alias="chronologicalOrder",
)
```

2. `services/api/app/services/project_exploration.py` — `_build_timeline_item` needs access to `NarrativeRecord.chronological_order`. The current `CuratedRecordView` does NOT include this field [VERIFIED: `CuratedRecordView` dataclass read from repositories/project_curation.py]. Two options:
   - Add `chronological_order: int | None` to `CuratedRecordView` and populate it in `list_curated_records` query
   - OR change `_build_timeline_item` to accept the raw `NarrativeRecord` instead of the view (broader refactor — avoid)

   **Recommended:** Add `chronological_order` to `CuratedRecordView` and populate from `NarrativeRecord.chronological_order` in `_build_view`.

3. `apps/web/src/lib/api/contracts.ts` — add `chronologicalOrder?: number | null` to `ExplorationTimelineItemResponse`.

### Gap 2: Arc membership not in timeline response

The timeline response has no arc data. The plan must decide between:

A. **Backend enrichment** — add arc membership to `ExplorationTimelineItemResponse` (heavier backend change, N+1 risk)
B. **Frontend join** — fetch arcs separately when Arcs tab is first activated; derive `eventId → arcName[]` map client-side

**Recommendation: Option B (frontend join).** The arc list with full event membership is available from `GET /api/projects/{id}/arcs/{arcId}` per arc. Fetch all arc details in parallel when the Arcs tab activates. Store in workspace state. Pass `eventArcMap` to `ProjectTimelineView`. This keeps the timeline endpoint unchanged and avoids backend work for D-14.

---

## Common Pitfalls

### Pitfall 1: `grid-cols-4` hardcoded in TabsList
**What goes wrong:** Adding 5th tab trigger overflows the 4-column grid silently on narrow screens.
**How to avoid:** Change `grid grid-cols-4 w-full h-12` to `grid grid-cols-5 w-full h-12` in `project-exploration-workspace.tsx` line 242.
**Warning signs:** Tab labels truncate or wrap at standard viewport widths.

### Pitfall 2: Arc detail not fetched (ArcListItemResponse has no events)
**What goes wrong:** Using `listArcs` (`GET /api/projects/{id}/arcs`) returns `ArcListItemResponse` which only has `eventCount: number` — no event IDs. Building arc badges requires event IDs.
**How to avoid:** After listing arcs, fetch each arc detail (`GET /api/projects/{id}/arcs/{arcId}`) to get the full `ArcResponse` with `events[]`. Do this in parallel with `Promise.all`.
**Warning signs:** Event arc badges never render even when arcs have events.

### Pitfall 3: Chronological sort before backend extension
**What goes wrong:** Toggling to chronological order shows all events at bottom with "no in-world time" because `chronologicalOrder` is always null in the frontend data.
**How to avoid:** Backend extension (Gap 1) must be in an early wave, before the timeline toggle wave.
**Warning signs:** All events show "no in-world time" badge in chronological mode.

### Pitfall 4: Stale arc list after CRUD operations
**What goes wrong:** Creating/deleting/renaming an arc updates local state manually but the arc card's expanded event list is out of sync after adding/removing events.
**How to avoid:** After any mutating API call, re-fetch the full arc detail (`GET .../arcs/{arcId}`) and replace the stale arc in the list. For delete, filter the arc from local state (no re-fetch needed).
**Warning signs:** Event count badge doesn't update after add/remove; event row reappears after removal on expand.

### Pitfall 5: 409 conflict on duplicate add not handled
**What goes wrong:** Clicking "Add event" on an already-member event (possible if picker marking is wrong) returns HTTP 409 from `add_event_to_arc_endpoint`.
**How to avoid:** The `requestJson` in `projects.ts` throws with the API error text. Catch the error in the arc event picker and show an inline error message. Also pre-filter already-member events in the picker to make them unclickable.
**Warning signs:** Picker throws unhandled promise rejections; UI freezes after duplicate add attempt.

### Pitfall 6: `useMotionPreset` not applied to new arc card animations
**What goes wrong:** Arc card expand/collapse animation ignores `prefers-reduced-motion`, causing motion sickness for affected users.
**How to avoid:** All `motion.div` elements in new components must get their `variants` from `useMotionPreset(someVariant)` rather than importing variants directly.
**Warning signs:** Animations run at full speed even with reduced-motion OS setting active.

---

## Code Examples

### Arc API Client Functions (projects.ts pattern)

```typescript
// Source: apps/web/src/lib/api/projects.ts — matches requestJson pattern
export async function listArcs(projectId: string): Promise<ArcListItemResponse[]> {
  return requestJson<ArcListItemResponse[]>(`${projectsEndpoint()}/${projectId}/arcs`);
}

export async function getArc(projectId: string, arcId: string): Promise<ArcResponse> {
  return requestJson<ArcResponse>(`${projectsEndpoint()}/${projectId}/arcs/${arcId}`);
}

export async function createArc(
  projectId: string,
  payload: { name: string; description?: string },
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(`${projectsEndpoint()}/${projectId}/arcs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function updateArc(
  projectId: string,
  arcId: string,
  payload: { name?: string; description?: string },
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(`${projectsEndpoint()}/${projectId}/arcs/${arcId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function deleteArc(projectId: string, arcId: string): Promise<void> {
  const response = await fetch(
    `${getApiBaseUrl()}/api/projects/${projectId}/arcs/${arcId}`,
    { method: "DELETE" },
  );
  if (!response.ok && response.status !== 204) {
    throw new Error(await response.text());
  }
}

export async function addEventToArc(
  projectId: string,
  arcId: string,
  payload: { eventId: string },
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(
    `${projectsEndpoint()}/${projectId}/arcs/${arcId}/events`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    },
  );
}

export async function removeEventFromArc(
  projectId: string,
  arcId: string,
  eventId: string,
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(
    `${projectsEndpoint()}/${projectId}/arcs/${arcId}/events/${eventId}`,
    { method: "DELETE" },
  );
}
```

### TypeScript Contracts to Add (contracts.ts)

```typescript
// Source: services/api/app/schemas/arcs.py — verified field names

export interface ArcEventResponse {
  eventId: string;
  canonicalName: string;
  chronologicalOrder?: number | null;
}

export interface ArcResponse {
  arcId: string;
  projectId: string;
  name: string;
  description?: string | null;
  origin: "extracted" | "manual";  // DB constraint: origin in ('extracted', 'manual')
  createdAt: string;
  updatedAt: string;
  events: ArcEventResponse[];
}

export interface ArcListItemResponse {
  arcId: string;
  projectId: string;
  name: string;
  description?: string | null;
  origin: "extracted" | "manual";
  eventCount: number;
  createdAt: string;
  updatedAt: string;
}

// Also extend ExplorationTimelineItemResponse:
// Add: chronologicalOrder?: number | null;
```

### Backend Schema Extension (services/api/app/schemas/projects.py)

```python
# Add to ExplorationTimelineItemResponse class:
chronological_order: int | None = Field(
    default=None,
    validation_alias="chronologicalOrder",
    serialization_alias="chronologicalOrder",
)
```

### CuratedRecordView Extension (repositories/project_curation.py)

```python
# Add field to CuratedRecordView dataclass:
chronological_order: int | None  # from NarrativeRecord.chronological_order

# Populate in _build_view — set from narrative_record.chronological_order
```

### Segmented Order Toggle (no external dependency)

```typescript
// Source: based on TabsList styling from apps/web/src/components/ui/tabs.tsx

function OrderToggle({
  value,
  onChange,
}: {
  value: "narrative" | "chronological";
  onChange: (v: "narrative" | "chronological") => void;
}) {
  return (
    <div
      role="group"
      aria-label="Event order"
      className="inline-flex items-center rounded-lg bg-muted p-[3px] gap-0.5 h-8"
    >
      {(["narrative", "chronological"] as const).map((opt) => (
        <button
          key={opt}
          type="button"
          onClick={() => onChange(opt)}
          aria-pressed={value === opt}
          className={cn(
            "relative inline-flex h-full items-center rounded-md px-3 py-0.5 text-sm font-medium transition-all",
            value === opt
              ? "bg-background text-foreground shadow-sm"
              : "text-muted-foreground hover:text-foreground",
          )}
        >
          {opt === "narrative" ? "Narrative" : "Chronological"}
        </button>
      ))}
    </div>
  );
}
```

---

## Environment Availability

Step 2.6: SKIPPED — this phase is UI code and TypeScript/Python schema changes. No external services, CLIs, or runtimes beyond the existing dev stack are required.

---

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | Playwright (web) — `playwright test` |
| Config file | `apps/web/playwright.config.ts` |
| Quick run command | `cd apps/web && npx playwright test tests/project-exploration.spec.ts --project=chromium` |
| Full suite command | `cd apps/web && npx playwright test --project=chromium` |
| API tests | pytest at `services/api/` — `cd services/api && python -m pytest tests/api/ -x` |

[VERIFIED: playwright.config.ts, package.json "test" script, and pytest config read in session]

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | File | Automated Command |
|--------|----------|-----------|------|-------------------|
| ARC-02 | Arcs tab shows arc cards with name, origin badge, event count | Playwright e2e | `tests/project-arcs.spec.ts` | `npx playwright test tests/project-arcs.spec.ts` |
| ARC-02 | Expanding arc card shows member events | Playwright e2e | `tests/project-arcs.spec.ts` | same |
| ARC-07 | Timeline order toggle switches between narrative and chronological sort | Playwright e2e | `tests/project-arcs.spec.ts` or `tests/project-exploration.spec.ts` | same |
| ARC-07 | Events without chronologicalOrder sort to bottom with "no in-world time" badge | Playwright e2e | `tests/project-arcs.spec.ts` | same |
| ARC-04/05/06 | Create/rename/delete arc, add/remove events via UI | Playwright e2e | `tests/project-arcs.spec.ts` | same |
| Backend schema | `chronologicalOrder` in timeline API response | pytest unit | `services/api/tests/api/test_project_exploration.py` | `python -m pytest tests/api/test_project_exploration.py -x` |

### Sampling Rate

- **Per task commit:** `cd apps/web && npx playwright test tests/project-arcs.spec.ts --project=chromium`
- **Per wave merge:** `cd apps/web && npx playwright test --project=chromium`
- **Phase gate:** Full Playwright suite green + `services/api` pytest suite green before `/gsd-verify-work`

### Wave 0 Gaps

- [ ] `apps/web/tests/project-arcs.spec.ts` — covers ARC-02, ARC-07, ARC-04/05/06 (does not exist; must be created in Wave 0)
- [ ] `services/api/tests/api/test_project_exploration.py` — extend with `chronologicalOrder` assertion (file exists [VERIFIED] but needs new test for this field)

---

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | No | No auth in this project (single-user local) |
| V3 Session Management | No | No sessions |
| V4 Access Control | No | No multi-user access control |
| V5 Input Validation | Yes (low risk) | Arc name: 1–200 chars enforced by Pydantic on backend; frontend `Input` should set `maxLength={200}` |
| V6 Cryptography | No | No crypto in this phase |

### Known Threat Patterns for This Stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| XSS via arc name rendered as innerHTML | Tampering | React renders as text nodes by default — no `dangerouslySetInnerHTML` |
| Arc name too long / empty causing backend 422 | Tampering | Frontend validation: disable submit if `name.trim().length === 0` or `> 200` |

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `origin` values in DB are exactly `"extracted"` and `"manual"` (from CHECK constraint in models.py) | TypeScript Contracts | If DB allows other values, TypeScript union type `"extracted" \| "manual"` will need widening |
| A2 | `delete arc` endpoint returns HTTP 204 with no body (inferred from `Response(status_code=204)`) | Arc API Client | If it returns a body, the `deleteArc` function needs to return it |

[A1 VERIFIED: `CheckConstraint("origin in ('extracted', 'manual')", ...)` in `models.py` line 300]
[A2 VERIFIED: `delete_arc_endpoint` in `arcs.py` returns `Response(status_code=status.HTTP_204_NO_CONTENT)` at line 162]

All other claims in this research are VERIFIED from direct code inspection.

---

## Open Questions

1. **Should arc detail fetching be lazy (on Arcs tab activation) or eager (alongside initial workspace load)?**
   - What we know: The workspace currently fetches characters, timeline, search, and relationships in one parallel `Promise.all` on mount. Arc list + details would add potentially N+1 requests.
   - Recommendation: Fetch the arc list (`listArcs`) on workspace mount alongside other data. Fetch arc detail per arc lazily when a card is expanded (not all at once), caching per-arc in a `Map<arcId, ArcResponse>` state. For Timeline arc badges, fetch arc details in parallel when the Arcs tab is first activated.

2. **Does `ProjectTimelineView` need the order toggle state lifted to workspace or is local state sufficient?**
   - What we know: D-10 says the toggle is Timeline-specific. D-02 says tabs are independent.
   - Recommendation: Keep `order` state local to `ProjectTimelineView`. No cross-tab communication needed. This means adding an `order` state to the Timeline component rather than lifting to workspace.

---

## Sources

### Primary (HIGH confidence — verified by direct code inspection)

- `apps/web/src/components/project/project-exploration-workspace.tsx` — tab infrastructure, ExplorationView union, handleViewChange
- `apps/web/src/components/project/project-timeline-view.tsx` — timeline rendering, Badge usage, motion patterns
- `apps/web/src/components/project/project-curation-workspace.tsx` — RecordCombobox implementation, inline confirm pattern
- `apps/web/src/components/project/project-curation-detail.tsx` — inline edit, save state machine
- `apps/web/src/components/ui/tabs.tsx` — base-ui Tabs implementation (styling reference for segmented toggle)
- `apps/web/src/components/ui/badge.tsx` — Badge variants
- `apps/web/src/lib/api/contracts.ts` — ExplorationTimelineItemResponse (confirmed no chronologicalOrder)
- `apps/web/src/lib/api/projects.ts` — requestJson pattern, endpoint conventions
- `apps/web/src/lib/motion/variants.ts` — all animation variants
- `apps/web/src/lib/motion/use-motion-preset.ts` — reduced-motion wrapper
- `apps/web/src/app/globals.css` — Print Journal palette tokens
- `services/api/app/api/arcs.py` — all 7 arc endpoints, status codes, error shapes
- `services/api/app/schemas/arcs.py` — ArcResponse, ArcListItemResponse, ArcEventResponse (Python)
- `services/api/app/schemas/projects.py` — ExplorationTimelineItemResponse (confirmed no chronologicalOrder field)
- `services/api/app/db/models.py` — NarrativeRecord.chronological_order, StoryArc, StoryArcEvent relationships
- `services/api/app/repositories/project_curation.py` — CuratedRecordView (confirmed no arc or chronological fields)
- `services/api/app/services/project_exploration.py` — _build_timeline_item, sort logic
- `apps/web/package.json` — all installed packages (confirmed no cmdk, no Radix toggle)
- `apps/web/playwright.config.ts` — test framework configuration

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all packages verified against package.json and node_modules
- Architecture: HIGH — all integration points verified by reading actual source files
- Backend gaps: HIGH — verified by reading schema files and DB models
- Pitfalls: HIGH — sourced from direct code patterns, not hypothetical
- Validation: HIGH — test files and config verified to exist

**Research date:** 2026-05-13
**Valid until:** 2026-06-13 (30 days — stable stack, no fast-moving dependencies)
