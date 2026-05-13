---
phase: 12
slug: arc-exploration-ui
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-05-13
---

# Phase 12 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.x (backend) / playwright or browser e2e (frontend visual) |
| **Config file** | `services/api/pytest.ini` (backend); no frontend unit test config — use build check |
| **Quick run command** | `cd services/api && python -m pytest tests/ -x -q` |
| **Full suite command** | `cd services/api && python -m pytest tests/ -v` |
| **Estimated runtime** | ~30 seconds |

---

## Sampling Rate

- **After every task commit:** Run `cd services/api && python -m pytest tests/ -x -q`
- **After every plan wave:** Run full suite + `cd apps/web && pnpm build`
- **Before `/gsd-verify-work`:** Full suite green + frontend build passes
- **Max feedback latency:** 60 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | Status |
|---------|------|------|-------------|-----------|-------------------|--------|
| 12-01-01 | 01 | 1 | ARC-02, ARC-07 | backend unit | `pytest tests/test_arcs.py -x -q` | ⬜ pending |
| 12-02-01 | 02 | 2 | ARC-02 | build check | `cd apps/web && pnpm build` | ⬜ pending |
| 12-03-01 | 03 | 2 | ARC-07 | build check | `cd apps/web && pnpm build` | ⬜ pending |
| 12-04-01 | 04 | 3 | ARC-02 | build check | `cd apps/web && pnpm build` | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `services/api/tests/test_arc_exploration.py` — backend stubs for `chronologicalOrder` field on timeline response (ARC-07)
- [ ] `services/api/tests/test_arc_browse.py` — stubs for arc list + event membership API (ARC-02)

*Existing arc test suite from Phase 11 covers CRUD; new stubs cover exploration-specific behavior.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Arcs tab renders arc cards with origin badges | ARC-02 | UI visual verification | Open project, click Arcs tab, confirm auto/manual badges visible |
| Timeline order toggle sorts correctly | ARC-07 | UI visual + data check | Toggle to Chronological, verify events with chronological_order sort numerically; null items at bottom |
| Arc CRUD inline interactions | ARC-02 | Interactive state machine | Create arc inline, rename via pencil, delete with inline confirm |
| Event picker adds/removes events | ARC-02 | Interactive picker UI | Expand arc, open event picker, add event, verify X button removes it |
| Arc name badges on Timeline events | ARC-02 | Visual badge verification | Add event to arc, switch to Timeline tab, confirm badge appears on event card |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 60s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
