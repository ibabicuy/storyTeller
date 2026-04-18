---
phase: 8
slug: graph-visualization
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-18
---

# Phase 8 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | Playwright 1.56.1 |
| **Config file** | `apps/web/playwright.config.ts` |
| **Quick run command** | `npx playwright test tests/project-graph.spec.ts --project=chromium` |
| **Full suite command** | `npx playwright test --project=chromium` |
| **Estimated runtime** | ~30 seconds |

---

## Sampling Rate

- **After every task commit:** Run `npx playwright test tests/project-graph.spec.ts --project=chromium`
- **After every plan wave:** Run `npx playwright test --project=chromium`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** ~30 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 08-01-01 | 01 | 1 | GRAPH-01 | — | N/A | e2e | `npx playwright test tests/project-graph.spec.ts -k "renders character graph" --project=chromium` | ❌ W0 | ⬜ pending |
| 08-01-02 | 01 | 1 | GRAPH-02 | — | N/A | e2e | `npx playwright test tests/project-graph.spec.ts -k "2D 3D toggle" --project=chromium` | ❌ W0 | ⬜ pending |
| 08-01-03 | 01 | 1 | GRAPH-03 | — | N/A | e2e | `npx playwright test tests/project-graph.spec.ts -k "node click opens panel" --project=chromium` | ❌ W0 | ⬜ pending |
| 08-01-04 | 01 | 1 | GRAPH-04 | — | N/A | e2e | `npx playwright test tests/project-graph.spec.ts -k "spoiler boundary" --project=chromium` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `apps/web/tests/project-graph.spec.ts` — stubs covering GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04
- [ ] Reuse mock API pattern from `apps/web/tests/phase7/` for exploration relationship + timeline endpoints

*Note: ForceGraph2D renders to `<canvas>`; tests assert canvas element present + non-zero dimensions, panel DOM visibility after node click (via evaluate or programmatic click), and tab structural presence. Visual appearance relies on snapshot tests.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| 3D graph renders WebGL scene correctly | GRAPH-02 | Canvas pixel content not inspectable by Playwright | Open Graph tab, toggle to 3D, confirm nodes appear as spheres, rotate scene with mouse |
| Force simulation stabilizes to readable layout | GRAPH-01 | Layout quality is subjective | Open Graph tab, wait for simulation to settle, confirm no major node overlaps |
| Edge labels readable at default zoom | GRAPH-01 | Text rendering in canvas not DOM-accessible | Zoom to default, confirm relationship type labels are legible |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 30s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
