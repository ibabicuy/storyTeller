---
phase: 07-ui-polish-interactivity
plan: 04
subsystem: ui
tags: [tailwind, shadcn, motion, base-ui, scroll-area, select, card, animate-presence, exploration, detail-panel, evidence-drawer, relationship-row]

# Dependency graph
requires:
  - phase: 07-ui-polish-interactivity
    provides: Palette B tokens on :root; shadcn primitives (Card/Button/Badge/Separator/Input/Textarea/Label/Alert/Tabs/ScrollArea/Select) from Slices 1-3; motion variants + useMotionPreset; shared RelationshipRow from Slice 3; phase7 test harness with @phase7-smoke tag + resolveSeedProjectId helper
provides:
  - Migrated Character Atlas to ScrollArea + motion.ul + motion.button with cardSelectVariants + data-selected
  - Migrated Timeline to same ScrollArea + motion card pattern with Badge for Order N
  - Migrated Exploration Filters to Card + Input + Label + Select + Button ghost
  - Migrated Spoiler Boundary to shadcn Select
  - Migrated Character Detail to Card + AnimatePresence mode=wait keyed on recordId with panelVariants crossfade
  - Migrated Relationships Tab to consume shared RelationshipRow (zero local row JSX)
  - Migrated Knowledge Section to Card with border-l-4 border-[var(--evidence-highlight)] + interactive evidence Button
  - Migrated Back button to Button variant=ghost size=sm + lucide ArrowLeft
  - Migrated Evidence Drawer to Card + Motion (NOT Sheet) with AnimatePresence inner content swap keyed on title:selectedRecordId
  - Empty states with lucide icons (FileText, Clock, Network, BookOpen) + UI-SPEC Copywriting Contract copy verbatim
  - Three new @phase7-smoke specs (detail-panel mount, drawer content swap, atlas-to-drawer cohesion)
  - Deleted legacy CSS: .exploration-atlas, .exploration-chip-row, .exploration-timeline, .curation-evidence-card
affects: [07-05, 07-06]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "ScrollArea + motion.ul + motion.button card-select recipe: wraps each interactive card in <motion.button variants={useMotionPreset(cardSelectVariants)} data-selected={isSelected}> inside a <motion.li> inside a <motion.ul variants={listContainerVariants}> inside a <ScrollArea>"
    - "AnimatePresence mode=wait initial={false} crossfade recipe for detail panels: key on recordId so character changes trigger exit-before-enter"
    - "Evidence Drawer is LOCKED as Card + Motion (NOT Sheet): outer Card always mounted, inner AnimatePresence mode=wait keyed on ${title}:${selectedRecordId} swaps content only"
    - "base-ui Select onValueChange passes string|null (not just string): use null coalescing (v ?? '') to bridge to string-only parent handlers"

key-files:
  created: []
  modified:
    - apps/web/src/components/project/project-character-atlas.tsx
    - apps/web/src/components/project/project-timeline-view.tsx
    - apps/web/src/components/project/project-exploration-filters.tsx
    - apps/web/src/components/project/project-spoiler-boundary.tsx
    - apps/web/src/components/project/project-character-detail.tsx
    - apps/web/src/components/project/project-relationships-view.tsx
    - apps/web/src/components/project/project-knowledge-section.tsx
    - apps/web/src/components/project/project-detail-back-button.tsx
    - apps/web/src/components/project/project-evidence-drawer.tsx
    - apps/web/src/app/globals.css
    - apps/web/tests/phase7/motion.spec.ts
    - apps/web/tests/phase7/cohesion.spec.ts

key-decisions:
  - "Evidence Drawer LOCKED as Card + Motion per RESEARCH 9.1 and CONTEXT D-12: outer Card with border-l-4 always mounted, inner AnimatePresence mode=wait keyed on title:selectedRecordId. No Sheet/Dialog import."
  - "RelationshipRow consumption confirmed: project-relationships-view.tsx imports and renders shared RelationshipRow from @/components/project/relationship-row — zero local row JSX, exactly as contracted in Slice 3."
  - "base-ui Select type bridge: onValueChange receives (value: string | null, eventDetails) but parent handlers expect string. Used null coalescing (v ?? '') consistently across filters and spoiler boundary."
  - "Empty state drawer copy uses fallback: emptyMessage prop preserved for backward compat; BookOpen icon + 'No evidence attached.' heading always shown when evidence array is empty, with emptyMessage or default UI-SPEC body text."

requirements-completed: [UI-01, UI-02, UI-03]

# Metrics
duration: ~9 min
completed: 2026-04-16
---

# Phase 07 Plan 04: Exploration Bodies -- Atlas, Timeline, Relationships, Detail Panel, Evidence Drawer Summary

**Nine exploration files migrated to shadcn + Tailwind + Motion with Palette B tokens; card-select micro-scale on atlas/timeline, AnimatePresence crossfade on detail panel, Card + Motion evidence drawer with inner content swap; four legacy CSS families deleted; three new @phase7-smoke specs added.**

## Performance

- **Duration:** ~9 min
- **Started:** 2026-04-16T21:31:51Z
- **Completed:** 2026-04-16T21:41:00Z
- **Tasks:** 3 completed
- **Files modified:** 12 (9 component files, 1 CSS, 2 test specs)

## Accomplishments

- **Character Atlas** migrated to ScrollArea + motion.ul with listContainerVariants + motion.button cards with cardSelectVariants + data-selected. Empty state uses FileText icon + "No characters yet." + body text per UI-SPEC Copywriting Contract.
- **Timeline** migrated to same pattern with Badge variant=outline for "Order N" pill. Empty state uses Clock icon + "No events extracted."
- **Exploration Filters** migrated to Card + Input + Label + Select + Button variant=ghost with "Clear filters" copy. Search field uses lucide Search adornment.
- **Spoiler Boundary** migrated from native `<select>` to shadcn Select with "Spoiler boundary" Label.
- **Character Detail** wrapped in AnimatePresence mode="wait" initial={false} keyed on recordId with panelVariants. Crossfade fires on character change. Back button, aliases, relationships section, knowledge section all rendered inside a Card.
- **Relationships Tab** consumes shared RelationshipRow from Slice 3 (`@/components/project/relationship-row`). Zero local row JSX. Empty state uses Network icon + "No relationships yet."
- **Knowledge Section** uses Card with border-l-4 border-[var(--evidence-highlight)] + interactive evidence Button variant=outline size=sm. Facts rendered inside motion.ul with listContainerVariants.
- **Back button** uses Button variant=ghost size=sm + lucide ArrowLeft + "Back" copy.
- **Evidence Drawer** LOCKED as Card + Motion (NOT Sheet). Outer Card always mounted with border-l-4 border-[var(--evidence-highlight)]. Inner AnimatePresence mode="wait" initial={false} keyed on `${title}:${selectedRecordId}`. Empty state uses BookOpen icon + "No evidence attached." Evidence items rendered in motion.ul with stagger.
- **Legacy CSS deleted:** .exploration-atlas, .exploration-chip-row, .exploration-timeline (Task 1), .curation-evidence-card (Task 2). Confirmed .evidence-drawer* rules never existed.
- **Three new @phase7-smoke tests:** atlas card select scale assertion, detail panel swap crossfade timing (180-500ms wait-mode), drawer content swap wait-mode assertion, atlas-to-detail-to-drawer cohesion smoke.
- **Phase 6 Interaction Contracts preserved:** drawer always mounted (content swap only); per-tab navigation history on back button; evidence refs are interactive Buttons not Badges; spoiler boundary filters preserved.

## Task Commits

1. **Task 1: Atlas + Timeline + Filters + Spoiler + globals.css** -- `0a69e2c` (feat)
2. **Task 2: Detail panel + Relationships Tab + Knowledge Section + Back button** -- `f24d4c8` (feat)
3. **Task 3: Evidence Drawer + smoke tests + cohesion snapshot** -- `08b1219` (feat)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] base-ui Select onValueChange type mismatch (string|null vs string)**
- **Found during:** Task 1 (build failure in project-spoiler-boundary.tsx)
- **Issue:** The base-ui Select's `onValueChange` callback type is `(value: string | null, eventDetails: SelectRootChangeEventDetails) => void`, but parent components pass `(value: string) => void` handlers. TypeScript rejected the assignment.
- **Fix:** Used null coalescing `(v) => onChange(v ?? "")` in all three Select consumers (spoiler boundary, character filter, location filter, section filter).
- **Files modified:** project-spoiler-boundary.tsx, project-exploration-filters.tsx
- **Committed in:** 0a69e2c (Task 1)

**2. [Rule 2 - Missing Critical] .exploration-detail, .exploration-relationships, .knowledge-fact CSS rules did not exist**
- **Found during:** Task 2 (globals.css cleanup)
- **Issue:** Plan specified deleting `.exploration-detail`, `.exploration-relationships`, `.knowledge-fact` class families from globals.css, but these rules were never defined there. The components used `.panel .stack` and `.curation-evidence-card` instead.
- **Fix:** Deleted `.curation-evidence-card` (the actual rule consumed by knowledge section and evidence drawer). Updated tracking comment to document the finding.
- **Files modified:** globals.css
- **Committed in:** f24d4c8 (Task 2)

**3. [Rule 2 - Missing Critical] .evidence-drawer* CSS rules did not exist**
- **Found during:** Task 3 (globals.css cleanup)
- **Issue:** Plan specified deleting `.evidence-drawer*` family, but these rules never existed in globals.css. The drawer used `.panel .stack` classes.
- **Fix:** Documented in globals.css tracking comment. No CSS deletion needed.
- **Files modified:** globals.css (comment only)
- **Committed in:** 08b1219 (Task 3)

## Issues Encountered

- **Pre-existing TS2322 in tests/project-curation.spec.ts:131** (Plan 07-05 ownership): unchanged from prior slices. Out of scope.
- **Playwright end-to-end blocked by environmental gap**: same port :8000 conflict as Slices 1-3. Verification via build + tsc + grep assertions + `npx playwright test --list` (20 tests recognized). Per plan guidance.

## Known Stubs

None. All migrated components are wired to their existing Phase 5/6 data sources. No placeholder text or mock data introduced.

## Self-Check: PASSED

**Files verified present (all FOUND):**
- apps/web/src/components/project/project-character-atlas.tsx
- apps/web/src/components/project/project-timeline-view.tsx
- apps/web/src/components/project/project-exploration-filters.tsx
- apps/web/src/components/project/project-spoiler-boundary.tsx
- apps/web/src/components/project/project-character-detail.tsx
- apps/web/src/components/project/project-relationships-view.tsx
- apps/web/src/components/project/project-knowledge-section.tsx
- apps/web/src/components/project/project-detail-back-button.tsx
- apps/web/src/components/project/project-evidence-drawer.tsx
- apps/web/tests/phase7/motion.spec.ts
- apps/web/tests/phase7/cohesion.spec.ts

**Commits verified:**
- 0a69e2c (Task 1) -- FOUND
- f24d4c8 (Task 2) -- FOUND
- 08b1219 (Task 3) -- FOUND

**Build:** `npm run build` exits 0
**tsc:** only pre-existing project-curation.spec.ts:131 error
**Playwright list:** 20 tests in 10 files recognized

---
*Phase: 07-ui-polish-interactivity*
*Plan: 04*
*Completed: 2026-04-16*
