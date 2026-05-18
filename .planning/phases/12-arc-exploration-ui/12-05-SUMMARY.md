---
phase: 12-arc-exploration-ui
plan: 05
subsystem: ui
tags: [workspace-wiring, arcs-tab, grid-cols-5, eventArcMap, lazy-fetch]

# Dependency graph
requires:
  - phase: 12-arc-exploration-ui
    plan: 03
    provides: ProjectArcsView component with projectId + allProjectEvents props
  - phase: 12-arc-exploration-ui
    plan: 04
    provides: ProjectTimelineView with optional eventArcMap prop
provides:
  - 5th Arcs tab in exploration workspace with Layers icon
  - grid-cols-5 TabsList layout (no tab overflow)
  - Lazy arc data fetch on first Arcs tab activation
  - eventArcMap derived from arc details passed to ProjectTimelineView
affects: []

# Tech tracking
tech-stack:
  added: []
  patterns: [lazy-tab-fetch, derived-memo-from-map, tab-independent-state]

key-files:
  created: []
  modified:
    - apps/web/src/components/project/project-exploration-workspace.tsx

key-decisions:
  - "eventArcMap computed via useMemo from arcDetails Map — derived state not stored"
  - "Arc fetch guarded by arcsFetched boolean flag — single fetch on first Arcs tab activation, not re-fetched on tab switch"
  - "Arcs tab state (arcDetails, arcsFetched) fully independent from Timeline tab state per D-02"
---

# Plan 12-05 Summary: Workspace wiring — 5th Arcs tab + eventArcMap

## What was done

Wired the Arcs tab into `project-exploration-workspace.tsx`:

1. **Type extension** — Added `"arcs"` to `ExplorationView` union type
2. **Grid layout** — Changed `grid-cols-4` to `grid-cols-5` in TabsList
3. **Tab trigger** — Added Arcs TabsTrigger with `Layers` lucide icon
4. **Tab content** — Added Arcs TabsContent rendering `ProjectArcsView` with timeline events as `allProjectEvents`
5. **Lazy fetch** — useEffect watches `view === "arcs"` and `arcsFetched` guard; fetches arc list then all arc details in parallel via `Promise.all`
6. **eventArcMap** — `useMemo` derives `Map<string, string[]>` (eventId → arc names) from `arcDetails`; passed to `ProjectTimelineView`
7. **handleViewChange** — Added arcs case resetting drawer state

## Acceptance Criteria

| Criterion | Result |
|-----------|--------|
| "arcs" appears 5+ times | 5 matches |
| grid-cols-5 = 1, grid-cols-4 = 0 | Pass |
| ProjectArcsView 2+ matches | 2 |
| eventArcMap 2+ matches | 2 |
| Layers 2+ matches | 2 |
| arcsFetched/listArcs/getArc all present | 7 matches |
| `pnpm build` exits 0 | Pass |
| 82 pytest tests pass | Pass |

## Issues

None. Single-task plan executed with zero deviations.

## Duration

~3 minutes (inline execution, no worktree needed for single-file plan)
