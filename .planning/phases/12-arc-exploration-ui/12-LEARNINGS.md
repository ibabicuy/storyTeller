---
phase: 12
phase_name: "arc-exploration-ui"
project: "storyTeller"
generated: "2026-05-18"
counts:
  decisions: 9
  lessons: 2
  patterns: 5
  surprises: 2
missing_artifacts:
  - "UAT.md"
---

# Phase 12 Learnings: arc-exploration-ui

## Decisions

### Nyquist TDD Gate Before Schema Extension
Failing test stubs were written before adding chronologicalOrder to the backend schema. Tests used Pydantic ValidationError (extra_forbidden) and KeyError as failure signals, proving the feature was absent before implementation.

**Rationale:** Enforces TDD RED→GREEN→REFACTOR discipline; backend schema work cannot be marked done without a prior failing test proving the gap.
**Source:** 12-01-PLAN.md, 12-01-SUMMARY.md

### chronologicalOrder Read-Only Through Dataclass Layer
chronological_order was added to CuratedRecordView dataclass and populated from NarrativeRecord.chronological_order in _build_view, rather than reading the ORM object directly in _build_timeline_item.

**Rationale:** Keeps the existing dataclass boundary intact; CuratedRecordView is the single transfer object between repository and service layers.
**Source:** 12-02-PLAN.md, 12-02-SUMMARY.md

### Origin Union Type in TypeScript Contracts
Used `"extracted" | "manual"` union type for the arc origin field in TypeScript interfaces instead of bare `string`.

**Rationale:** Matches the backend DB CHECK constraint and provides compile-time safety for conditional rendering (origin badge).
**Source:** 12-02-SUMMARY.md

### deleteArc Uses Raw Fetch Instead of requestJson
The deleteArc API client function uses raw `fetch()` with 204 no-content handling instead of the shared `requestJson` wrapper.

**Rationale:** DELETE returns no body; requestJson expects a JSON response and would fail on 204 no-content.
**Source:** 12-02-SUMMARY.md

### Plain Button Segmented Toggle Instead of shadcn Tabs
Timeline order toggle uses plain `<button>` elements with `aria-pressed` and `role="group"` instead of shadcn Tabs component.

**Rationale:** The timeline view lives inside a TabsContent, and nesting shadcn Tabs inside TabsContent conflicts with AnimatePresence mode="wait". RESEARCH.md identified this as an anti-pattern.
**Source:** 12-04-PLAN.md, 12-04-SUMMARY.md

### Optional eventArcMap Prop for Backward Compatibility
eventArcMap was added as `Map<string, string[]> | undefined` optional prop to ProjectTimelineView instead of a required prop.

**Rationale:** Allows the timeline component to work unchanged in existing contexts until Plan 05 wires the map from the workspace.
**Source:** 12-04-SUMMARY.md

### Lazy Arc Detail Fetch on Expand
Arc event lists are fetched lazily when a card is expanded, stored in a Map<arcId, ArcResponse> state, and cached for subsequent toggles.

**Rationale:** Avoids fetching all arc event lists upfront when the arcs tab loads — reduces initial API calls for projects with many arcs.
**Source:** 12-03-SUMMARY.md

### Inline Event Picker Not Modal
Event picker is rendered inline below the expanded arc card rather than as a modal or overlay.

**Rationale:** Consistent with Phase 7 inline interaction language (D-08). Modals would break the flow of inline CRUD operations.
**Source:** 12-03-SUMMARY.md

### eventArcMap Derived via useMemo Not Stored
eventArcMap is computed from arcDetails Map via useMemo in the workspace, not stored as separate state.

**Rationale:** Derived state avoids sync bugs between arcDetails and eventArcMap. Single source of truth.
**Source:** 12-05-SUMMARY.md

---

## Lessons

### Worktree Merge Can Desync Working Tree
After merging parallel Wave 2 worktrees back to the main branch, the working tree files did not match git HEAD. The committed state was correct, but disk files were from an older state, causing 21 test failures. Required manual investigation and sync.

**Context:** Plans 12-03 and 12-04 ran in parallel worktrees. Both merged cleanly at the git level, but the working tree in the orchestrator's worktree fell out of sync.
**Source:** Post-merge verification (session context, not in SUMMARY artifacts)

### CardMode State Machine Isolates Per-Card Modes
Using a union type state machine (viewing/renaming/confirming-delete) per arc card instance prevents cross-card interference when multiple cards are in the list.

**Context:** Without per-card mode isolation, expanding one card's rename field could affect another card's state. The union type pattern made each card self-contained.
**Source:** 12-03-SUMMARY.md

---

## Patterns

### Nyquist Stub → Schema Extension → TDD Green Gate
Write failing schema-contract + API-integration tests (Wave 0), then extend backend schemas to make tests pass (Wave 1). Provides mechanical proof that the feature gap existed before implementation.

**When to use:** Any backend schema extension where the field must appear in API responses. Especially valuable when multiple downstream plans depend on the schema being correct.
**Source:** 12-01-PLAN.md, 12-02-SUMMARY.md

### Inline CRUD Card Pattern
CardMode union type drives header layout switching between view/rename/delete-confirm states. Each card instance manages its own mode independently.

**When to use:** Any list of editable cards where rename, delete, and detail expansion coexist on the same card surface.
**Source:** 12-03-SUMMARY.md

### Combobox Event Picker Without Dependencies
Plain React implementation with useRef outside-click detection, role=combobox/listbox ARIA attributes, Escape key handling, and member-event visual marking. No cmdk or headlessui dependency needed.

**When to use:** Searchable add-to-collection pickers where the item count is moderate (hundreds, not thousands) and a full combobox library would be overhead.
**Source:** 12-03-SUMMARY.md

### Null-Sort-to-Bottom
Items with null sort key are pushed to the end of the sorted list rather than filtered out or placed at the top. Combined with a visual badge ("no in-world time") so the user sees why items are at the bottom.

**When to use:** Any sorted view where some items lack the sort key and hiding them would mislead users about data completeness.
**Source:** 12-04-SUMMARY.md

### Lazy Tab Fetch with Boolean Guard
Guard arc data loading with a boolean state flag (`arcsFetched`). Fetch triggers when the tab activates and the guard is false. Set guard to true immediately (not on success) to prevent duplicate fetches during tab switches.

**When to use:** Any tabbed interface where one tab's data is expensive to load and should not be fetched until the user actually views that tab.
**Source:** 12-05-SUMMARY.md

---

## Surprises

### All 5 Plans Completed with Zero Deviations
Every plan (01 through 05) executed exactly as written. No auto-fixes, no bugs, no blocking issues across 5 plans and 4 waves including parallel worktree execution.

**Impact:** Validates that thorough phase research (RESEARCH.md) and locked contracts before planning eliminates execution friction even for UI-heavy phases.
**Source:** 12-01-SUMMARY.md through 12-05-SUMMARY.md

### Entire Phase Completed in ~14 Minutes Total
Plan durations: 2 + 3 + 3 + 3 + 3 = 14 minutes for 5 plans across 4 waves, producing 3 new files, modifying 8 files, and adding 1547 lines.

**Impact:** Strong upstream contracts from Phase 11 (arc CRUD API) and reusable frontend patterns made this the fastest multi-file UI phase to date.
**Source:** 12-01-SUMMARY.md through 12-05-SUMMARY.md
