---
phase: 12-arc-exploration-ui
plan: 04
subsystem: ui
tags: [timeline, order-toggle, chronological, arc-badges, segmented-control]

# Dependency graph
requires:
  - phase: 12-arc-exploration-ui
    plan: 02
    provides: chronologicalOrder field on ExplorationTimelineItemResponse TypeScript interface
provides:
  - Segmented Narrative/Chronological order toggle on timeline view
  - sortedItems memo sorting by narrativeOrder or chronologicalOrder
  - "no in-world time" badge for null chronologicalOrder events in chronological mode
  - eventArcMap optional prop rendering arc-name badges per event card
affects: [12-05]

# Tech tracking
tech-stack:
  added: []
  patterns: [segmented-toggle-plain-buttons, null-sort-to-bottom, optional-map-prop-for-badges]

key-files:
  created: []
  modified:
    - apps/web/src/components/project/project-timeline-view.tsx

key-decisions:
  - "Used plain button elements for segmented toggle instead of shadcn Tabs to avoid nested Tabs conflicts with AnimatePresence (per RESEARCH.md anti-pattern)"
  - "eventArcMap prop is optional (Map | undefined) for backward compatibility -- no changes needed to existing workspace until Plan 05 passes the map"
  - "Wrapped existing order badge and 'no in-world time' badge in a flex container for proper inline layout"

patterns-established:
  - "Segmented toggle pattern: role=group with aria-pressed buttons and cn-based active styling"
  - "Null-sort-to-bottom: items with null sort key pushed to end of sorted list"

requirements-completed: [ARC-07]

# Metrics
duration: 3min
completed: 2026-05-18
---

# Phase 12 Plan 04: Timeline Order Toggle and Arc Badges Summary

**Segmented Narrative/Chronological toggle with null-safe sort and optional arc-name badge rendering on timeline event cards**

## Performance

- **Duration:** 3 min
- **Started:** 2026-05-18T09:16:12Z
- **Completed:** 2026-05-18T09:19:00Z
- **Tasks:** 2
- **Files modified:** 1

## Accomplishments
- Added segmented Narrative/Chronological toggle above the timeline event list using plain button elements (not shadcn Tabs) per D-10, D-12
- Default order is narrative (D-11); switching to Chronological sorts by chronologicalOrder ascending (D-10, D-11)
- Events with null chronologicalOrder sort to the bottom in chronological mode and display a "no in-world time" outline badge (D-13)
- Added optional eventArcMap prop (Map<string, string[]>) that renders arc-name badges on event cards when the map has entries (D-14)
- pnpm build passes clean in both tasks

## Task Commits

Each task was committed atomically:

1. **Task 1: Add order toggle and chronological sort to ProjectTimelineView** - `a9d5a53` (feat)
2. **Task 2: Add eventArcMap prop and arc-name badges on event cards** - `53bfa14` (feat)

## Files Created/Modified
- `apps/web/src/components/project/project-timeline-view.tsx` - Added useState/useMemo imports, order state, sortedItems memo, segmented toggle markup, "no in-world time" badge, eventArcMap prop with arc-name badge rendering

## Decisions Made
- Used plain `<button>` elements with `aria-pressed` for the segmented toggle instead of shadcn Tabs -- avoids nested Tabs anti-pattern inside TabsContent that conflicts with AnimatePresence
- Made eventArcMap optional so the component remains backward-compatible with existing workspace usage before Plan 05 passes the map
- Wrapped the order Badge and "no in-world time" Badge in a flex container for consistent inline layout

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Plan 05 can pass eventArcMap to ProjectTimelineView when integrating the arcs workspace
- The timeline now supports both narrative and chronological sorting with proper null handling

---
*Phase: 12-arc-exploration-ui*
*Completed: 2026-05-18*
