---
phase: 08-graph-visualization
plan: 01
subsystem: frontend-test
tags: [react-force-graph, playwright, tdd, graph, wave-0]
dependency_graph:
  requires: []
  provides: [react-force-graph dependency, GRAPH-01 test stub, GRAPH-02 test stub, GRAPH-03 test stub, GRAPH-04 test stub]
  affects: [apps/web/package.json, apps/web/tests/project-graph.spec.ts]
tech_stack:
  added: [react-force-graph ^1.48.2]
  patterns: [Playwright route mocking, RED/GREEN TDD stub pattern, CustomEvent-based test interaction]
key_files:
  created: [apps/web/tests/project-graph.spec.ts]
  modified: [apps/web/package.json, apps/web/package-lock.json]
decisions:
  - react-force-graph ^1.48.2 chosen as the graph rendering library per research recommendation
  - Test stubs start RED intentionally; GREEN state is the success signal for Plan 02
  - CustomEvent "graph:selectNode" is the test-interaction contract for the node-click panel test
metrics:
  duration_seconds: 143
  completed_date: "2026-04-18T00:59:07Z"
  tasks_completed: 1
  tasks_total: 1
  files_created: 1
  files_modified: 2
requirements_addressed: [GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04]
---

# Phase 08 Plan 01: Graph Visualization Dependency and Test Stubs Summary

Wave 0 bootstrap: react-force-graph installed in apps/web and four Playwright test stubs written covering all GRAPH requirements, starting RED until Plan 02 implementation.

## What Was Built

**react-force-graph installed** — `apps/web/package.json` now declares `"react-force-graph": "^1.48.2"` in dependencies. The library bundles ForceGraph2D and ForceGraph3D (WebGL via three.js r179+); no separate three.js install is needed.

**Playwright test stub file created** — `apps/web/tests/project-graph.spec.ts` contains four named test cases:

| Test | Requirement | What it asserts |
|------|-------------|-----------------|
| renders character graph | GRAPH-01 | Graph tab visible; `<canvas>` renders with non-zero dimensions |
| 2D 3D toggle | GRAPH-02 | 3D toggle button present; 2D button appears after click; canvas persists |
| node click opens panel | GRAPH-03 | `[data-testid="graph-detail-panel"]` hidden by default; appears after `graph:selectNode` CustomEvent; close button dismisses |
| spoiler boundary | GRAPH-04 | Spoiler-filtered timeline mock; graph canvas renders with reduced data |

All 4 tests fail with timeout errors (no "Graph" tab exists yet) — confirming they are syntactically valid stubs, not broken tests.

## Mock Data Pattern

`mockAllExplorationRoutes()` mirrors the mock helper from `project-exploration.spec.ts`, routing all exploration API endpoints. The helper accepts relationship and timeline overrides to support the spoiler boundary test variant.

## Commits

| Task | Commit | Description |
|------|--------|-------------|
| 1 — Install + stubs | bb395e3 | feat(08-01): install react-force-graph and create Playwright test stubs |

## Deviations from Plan

None — plan executed exactly as written.

## Known Stubs

None. No implementation was created in this plan — the test stubs are the intentional output. The RED state is expected and will be resolved by Plan 02.

## Threat Flags

None. No new network endpoints, auth paths, or schema changes introduced. The test file contains only synthetic mock data.

## Self-Check

- [x] `apps/web/package.json` contains `"react-force-graph"` — FOUND
- [x] `apps/web/tests/project-graph.spec.ts` exists — FOUND
- [x] Commit bb395e3 exists — FOUND
- [x] 4 test stubs fail (not syntax error) — CONFIRMED (4 failed with timeout errors)
