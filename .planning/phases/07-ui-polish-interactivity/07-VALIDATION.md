---
phase: 07
slug: ui-polish-interactivity
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-15
---

# Phase 07 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.
> Source: see `07-RESEARCH.md` §8 Validation Architecture for the full rationale.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | Playwright 1.56.1 (already installed) |
| **Config file** | `apps/web/playwright.config.ts` (verify + extend in Slice 1) |
| **Quick run command** | `npx playwright test --grep @phase7-smoke` |
| **Full suite command** | `npx playwright test` |
| **Estimated runtime** | ~30 s smoke / ~3 min full suite (current baseline) |

---

## Sampling Rate

- **After every task commit:** Run `npx playwright test --grep @phase7-smoke` (snapshot + smoke only).
- **After every plan wave:** Run `npx playwright test` (full suite including reduced-motion and cohesion specs).
- **Before `/gsd-verify-work`:** Full suite must be green.
- **Max feedback latency:** 30 seconds for smoke, 180 seconds for full.

---

## Per-Task Verification Map

*Filled per-plan during planning (each plan's tasks wire into this table).*

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 07-01-01 | 01 | 1 | UI-01 | — | N/A (visual-polish phase, no security surface) | e2e | `npx playwright test tests/phase7/tokens.spec.ts` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `apps/web/playwright.config.ts` — verify exists; add a `phase7-smoke` project tag if missing
- [ ] `apps/web/tests/phase7/` — new test directory for visual snapshots + interaction specs
- [ ] `apps/web/tests/phase7/tokens.spec.ts` — asserts token consumption (no hex literals in `*.tsx`, Georgia fontFamily applied)
- [ ] `apps/web/tests/phase7/motion.spec.ts` — per-interaction timing assertions (tab switch 200–280 ms, card-select scale, drawer swap)
- [ ] `apps/web/tests/phase7/reduced-motion.spec.ts` — `test.use({ reducedMotion: "reduce" })`; asserts no transform change + ≤120 ms opacity
- [ ] `apps/web/tests/phase7/cohesion.spec.ts` — cross-surface journey snapshots (home → overview → exploration → detail → drawer → curation → merge dialog)
- [ ] Visual snapshot baselines committed in Slice 6 (`tests/phase7/__snapshots__/`), `maxDiffPixelRatio: 0.01`

---

## UI-01 — Consistent Visual Language

- **Per-surface visual snapshot** for: shell, overview, atlas, timeline, relationships tab, character detail, evidence drawer, curation list, curation detail, merge dialog.
- **Token consumption audit:** grep `*.tsx` for hex literals (`#[0-9a-fA-F]{3,8}`) — MUST be empty.
- **Font audit:** `getComputedStyle(document.body).fontFamily.includes("Georgia")`.
- **Border-radius consistency:** no rogue `rounded-[…]` literals; only `--radius`-backed utilities.
- **Shadow consistency:** only `--shadow-ambient` and `--shadow-elevated` referenced.

## UI-02 — Smooth Micro-animations

| Interaction | Pass criterion |
|---|---|
| Tab switch (Characters ↔ Timeline ↔ Relationships) | Completes 200–280 ms; opacity transitions present; no layout shift > 4 px |
| Card select (atlas, timeline) | `transform` contains `scale(1.01)`; transition ≤ 200 ms |
| Drawer content swap | `AnimatePresence mode="wait"` — exactly one mounted instance mid-swap; 280 ms |
| Detail panel mount (entity nav) | Fades in 240 ms; back button appears |
| Stagger on first paint | First item ≤ 60 ms; last item ≤ 60 ms + 4×40 ms |

## UI-03 — Production-grade Cohesion

- Manual eye-test checklist (Slice 6): home → new project → overview → exploration → atlas → character detail → relationship → drawer → curation → merge dialog.
- Every `Card` uses `--radius`; only the two shadow tokens are referenced.
- Spacing audit: gaps/padding multiples of 4 (Phase 6 spacing scale preserved).

## Reduced-Motion Acceptance

- Playwright launches with `test.use({ reducedMotion: "reduce" })`.
- Tab switch: NO `transform` change; only `opacity`; duration ≤ 120 ms.
- Covers: tab switch, drawer content swap, card select, detail mount.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Cross-surface "feels like the same product" | UI-03 | Subjective cohesion — no automated aesthetic score | Slice 6 eye-test checklist; capture screenshots at each hop; 2-reviewer sign-off |
| Palette selection (A/B/C) | UI-01 | Requires human aesthetic decision | Planner surfaces 3 mocks in Slice 1 gate; user picks before token commit |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags (Playwright runs one-shot)
- [ ] Feedback latency < 30 s (smoke)
- [ ] `nyquist_compliant: true` set in frontmatter after Wave 0 completes

**Approval:** pending
