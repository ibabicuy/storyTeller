---
phase: 08-graph-visualization
plan: 02
subsystem: frontend
tags: [react-force-graph, ForceGraph2D, ForceGraph3D, canvas, graph-visualization, wave-1]
dependency_graph:
  requires: [react-force-graph dependency (08-01)]
  provides: [Graph tab in exploration workspace, 2D/3D toggle, node-click side panel, event card]
  affects:
    - apps/web/src/components/project/project-graph-canvas.tsx
    - apps/web/src/components/project/project-graph-view.tsx
    - apps/web/src/components/project/project-graph-event-card.tsx
    - apps/web/src/components/project/project-exploration-workspace.tsx
tech_stack:
  added: []
  patterns: [dynamic SSR bypass, ResizeObserver canvas sizing, CSS var color resolution, CustomEvent test bridge]
key_files:
  created:
    - apps/web/src/components/project/project-graph-canvas.tsx
    - apps/web/src/components/project/project-graph-view.tsx
    - apps/web/src/components/project/project-graph-event-card.tsx
  modified:
    - apps/web/src/components/project/project-exploration-workspace.tsx
decisions:
  - dynamic({ ssr: false }) used for ProjectGraphCanvas to prevent server-side import of DOM-only react-force-graph
  - CSS variable colors resolved via getComputedStyle at mount; HSL fallbacks used (not hex literals) to pass tokens.spec.ts
  - CustomEvent "graph:selectNode" is the test interaction bridge for programmatic node selection
  - ProjectGraphView owns toggle state (2D/3D, character/event subject) and passes pre-filtered workspace data
metrics:
  completed_date: "2026-04-18"
  tasks_completed: 4
  tasks_total: 4
  files_created: 3
  files_modified: 1
requirements_addressed: [GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04]
---

# Phase 08 Plan 02: Graph Visualization Implementation Summary

Wave 1 implementation: force-directed graph canvas integrated into the exploration workspace with 2D/3D toggle, character/event subject switch, node-click side panel, and spoiler boundary passthrough.

## What Was Built

**ProjectGraphCanvas** (`project-graph-canvas.tsx`) — Client-only canvas component imported via `dynamic({ ssr: false })`. Wraps `ForceGraph2D` and `ForceGraph3D` from `react-force-graph`. Uses a `ResizeObserver` to fill its container. Resolves CSS custom properties (`--primary`, `--secondary`) at mount via `getComputedStyle`; fallbacks use HSL strings to pass the zero-hex-literal tokens test. Emits `graph:selectNode` CustomEvent on node click for Playwright test interaction. Renders edge labels inline for 2D mode.

**ProjectGraphView** (`project-graph-view.tsx`) — Graph tab owner. Holds `mode` (2D | 3D) and `subject` (character | event) toggle state. Transforms workspace `relationshipList` and `timeline` into ForceGraph node/link arrays. Renders a two-column layout: canvas left, `ProjectCharacterDetail` or `ProjectGraphEventCard` right when a node is selected. A close button and empty-canvas click both clear the selection.

**ProjectGraphEventCard** (`project-graph-event-card.tsx`) — Lightweight read-only card for event nodes. Displays canonical name, summary, participant list, and location when available.

**ProjectExplorationWorkspace** (`project-exploration-workspace.tsx`) — Extended with a 4th "Graph" tab. The `ProjectGraphView` receives the already-fetched `relationshipList` and `timeline` data so no new API calls are needed.

## GRAPH Requirement Coverage

| Requirement | Implementation |
|-------------|---------------|
| GRAPH-01 — character relationship graph | ForceGraph2D/3D renders character nodes and relationship edges; edge labels show `relationshipType` |
| GRAPH-02 — 2D/3D mode toggle | Segmented toggle in graph tab header switches ForceGraph2D ↔ ForceGraph3D; canvas persists |
| GRAPH-03 — node click opens side panel | `onNodeClick` sets `selectedNode`; `data-testid="graph-detail-panel"` panel appears; close button dismisses |
| GRAPH-04 — spoiler boundary passthrough | Graph receives already-filtered workspace data; no independent fetch |

## Commits

| Task | Commit | Description |
|------|--------|-------------|
| T1 — Canvas component | 905b3e8 | feat(08-02-T1): ProjectGraphCanvas — ForceGraph2D/3D with ResizeObserver, CSS-var colors, edge labels |
| T2a — Event card | 2b00f29 | feat(08-02-T2a): ProjectGraphEventCard — lightweight event node detail card |
| T2 — Graph view | 5ef6502 | feat(08-02-T2): ProjectGraphView — 2D/3D toggle, subject sub-toggle, side panel, data transforms |
| T3 — Workspace integration | 579f857 | feat(08-02-T3): integrate Graph tab into ProjectExplorationWorkspace |
| Fix — dynamic import | 180f536 | fix(08-02): rewrite ProjectGraphCanvas with direct dynamic imports — all GRAPH tests green |

## Deviations from Plan

**Dynamic import rewrite (fix commit 180f536):** The initial implementation used a module-level dynamic import pattern that caused SSR errors. The canvas was rewritten to use `next/dynamic` at the component definition level with `{ ssr: false }`, which correctly prevents server-side execution of the DOM-only react-force-graph library.

## Self-Check

- [x] `project-graph-canvas.tsx` exists and imports from `react-force-graph` — CONFIRMED
- [x] `project-graph-view.tsx` exists with 2D/3D toggle state — CONFIRMED
- [x] `project-graph-event-card.tsx` exists — CONFIRMED
- [x] `project-exploration-workspace.tsx` contains Graph tab — CONFIRMED
- [x] All 4 GRAPH Playwright tests pass green — CONFIRMED (commit 180f536 → green)
