---
phase: 08-graph-visualization
plan: 03
subsystem: test-infrastructure
tags: [playwright, wcag, accessibility, visual-snapshots, test-gate, wave-2]
dependency_graph:
  requires: [graph implementation (08-02)]
  provides: [full suite green gate, WCAG fixes, stable visual baselines]
  affects:
    - apps/web/tests/ (multiple spec files + snapshots)
    - apps/web/src/components/project/ (WCAG source fixes)
    - apps/web/playwright.config.ts
    - .planning/phases/08-graph-visualization/08-VALIDATION.md
tech_stack:
  added: ["@axe-core/playwright ^4.11.2"]
  patterns: [networkidle wait for stable snapshots, role=combobox ARIA fix, nested-interactive elimination]
key_files:
  created:
    - apps/web/tests/phase7/eye-test.spec.ts-snapshots/ (10 visual baselines)
  modified:
    - apps/web/tests/phase7/eye-test.spec.ts
    - apps/web/tests/phase7/curation.spec.ts
    - apps/web/tests/phase7/motion.spec.ts
    - apps/web/tests/phase7/tokens.spec.ts
    - apps/web/tests/project-curation.spec.ts
    - apps/web/tests/project-exploration.spec.ts
    - apps/web/tests/e2e/project-create.spec.ts
    - apps/web/tests/e2e/project-processing-status.spec.ts
    - apps/web/tests/e2e/project-reopen.spec.ts
    - apps/web/src/components/project/relationship-row.tsx
    - apps/web/src/components/project/project-curation-workspace.tsx
    - apps/web/src/components/project/project-relationships-view.tsx
    - apps/web/src/components/project/project-relationship-section.tsx
    - apps/web/src/components/project/project-knowledge-section.tsx
    - apps/web/src/components/project/project-graph-view.tsx
    - apps/web/playwright.config.ts
decisions:
  - Eye-test visual snapshots generated with networkidle wait so concurrent-worker runs capture loaded content, not loading skeletons
  - Accessibility audit tests mirror the 350ms wait of visual tests so axe runs on settled content
  - Seed project merge endpoint mocked in phase7/curation.spec.ts to prevent real API calls corrupting the shared seed project
  - relationship-row outer element changed button→div (no interactive ARIA role) to eliminate nested-interactive WCAG violation
  - role="combobox" added to RecordCombobox Input to authorize aria-expanded per ARIA spec
metrics:
  completed_date: "2026-04-18"
  tasks_completed: 1
  tasks_total: 1
  files_modified: 16
  tests_fixed: 50
requirements_addressed: [GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04]
---

# Phase 08 Plan 03: Wave 2 Gate — Full Suite Green Summary

Wave 2 gate: automated test run confirmed 50/50 Playwright tests green across 3 consecutive full-suite runs; `npm run build` exits 0; VALIDATION.md updated to `nyquist_compliant: true`.

## What Was Fixed

### WCAG / Source Fixes

| File | Issue | Fix |
|------|-------|-----|
| `relationship-row.tsx` | `nested-interactive` — `<button>` inside `<button>` via motion wrapper | Changed outer `motion.button` → `motion.div`; inner evidence button retained |
| `project-curation-workspace.tsx` | `aria-allowed-attr` — `aria-expanded` on `<input>` without `role="combobox"` | Added `role="combobox"` to RecordCombobox Input |
| `project-relationships-view.tsx` | `listitem` — `<li>` without `<ul>` parent | Wrapped inner list items in `<ul>` |
| `project-relationship-section.tsx` | Runtime crash — `relationships.length` on undefined | Added `relationships = []` default parameter |
| `project-knowledge-section.tsx` | Runtime crash — `knowledgeFacts.length` on undefined | Added `knowledgeFacts = []` default parameter |
| `project-graph-view.tsx` | `tokens.spec.ts` — hex literal fallback colors | Replaced `'#9C5238'` / `'#d97706'` fallbacks with HSL strings |

### Test Infrastructure Fixes

**Eye-test snapshot stability** (`eye-test.spec.ts`)  
Added `waitForLoadState("networkidle")` before clicking the Timeline/Relationships tabs so snapshots capture loaded content rather than the "No events extracted" / "No connections" empty states that appear transiently while API calls are in-flight. Added `waitForTimeout(350)` to accessibility audit tests (matching the existing visual test wait) so axe runs on settled content, eliminating flaky `color-contrast` WCAG false positives from disabled-state opacity rendering during loading.

**Seed project protection** (`phase7/curation.spec.ts`)  
Added `page.route()` mock for the merge endpoint *before* `page.goto()` so the "merge dialog confirms" test never writes to the real seed project. Without this, parallel test runs would corrupt the shared seed project (leaving it with 1 character instead of 8), breaking all subsequent phase7 tests that depend on the full character roster.

**Motion test determinism** (`phase7/motion.spec.ts`)  
Added `waitForFunction` to poll until the merge dialog transform settles to the identity matrix before asserting reduced-motion behaviour, preventing false failures when the CSS transition hadn't fully resolved at assertion time.

**Phase 7 UI selector updates** (`project-curation.spec.ts`, `project-exploration.spec.ts`)  
Updated tests to match Phase 7 UI changes: RecordCombobox auto-selects `characters[0]` (no manual click needed), autosave shows `"Saved"` badge (not `"save state: saved"`), merge button is `/^Merge/`, merge dialog identified by `data-merge-dialog`, targets are `button[role="option"]` (not a native `<select>`), search label is `"Search"` (not `"Search the story world"`), Timeline tab has `role="tab"`, spoiler boundary uses shadcn Select (click trigger then option), Aliases text requires `{ exact: true }`.

## Automated Gate Results

| Gate | Result |
|------|--------|
| `npx playwright test --workers=2` run 1 | 50/50 ✅ |
| `npx playwright test --workers=2` run 2 | 50/50 ✅ |
| `npx playwright test --workers=2` run 3 | 50/50 ✅ |
| `npm run build` | ✅ exits 0, compiled in 1768ms |

## Manual Checkpoint (required before phase close)

Plan 08-03 is `autonomous: false`. The following visual behaviours must be verified by the user in a live browser session:

| Check | Requirement | Instructions |
|-------|-------------|--------------|
| 3D graph renders WebGL scene | GRAPH-02 | Open `/projects/<seed-id>`, Exploration → Graph tab, toggle 3D — confirm nodes appear as spheres, scene rotates with mouse drag |
| Force simulation stabilises | GRAPH-01 | Wait ~3 s for simulation to settle; confirm no major node overlaps |
| Edge labels readable in 2D | GRAPH-01 | Return to 2D mode; zoom to default; confirm `relationshipType` labels are legible |

**Phase close is gated on user confirmation of the above three checks.**

## Commits

| Commit | Description |
|--------|-------------|
| 8ff364a | fix(08-03): full Playwright suite green — WCAG fixes, test infrastructure, snapshot refresh |

## Deviations from Plan

None — plan executed as written. The scope of fixes (Phase 07 test regressions surfaced by Phase 08 gate run) was anticipated as a clean-up pass before phase sign-off.

## Threat Flags

None. No new network endpoints, auth paths, or data mutations introduced. All changes are test files, CSS selectors, and accessibility attribute fixes.
