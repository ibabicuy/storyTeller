---
phase: 07
slug: ui-polish-interactivity
status: approved
nyquist_compliant: true
wave_0_complete: true
created: 2026-04-15
finalized: 2026-04-16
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
| **Estimated runtime** | ~45–90 s smoke / ~3–5 min full suite (current baseline after Slice 6) |
| **Snapshot baselines** | `apps/web/tests/phase7/snapshots/` — per-OS naming, `maxDiffPixelRatio: 0.01` |
| **Accessibility audit** | `@axe-core/playwright` — zero critical/serious WCAG 2.1 AA violations required |

---

## Sampling Rate

- **After every task commit:** Run `npx playwright test --grep @phase7-smoke` (smoke + reduced-motion + tokens).
- **After every plan wave:** Run `npx playwright test` (full suite including visual snapshots + axe-core audit once Slice 6 lands).
- **Before `/gsd-verify-work`:** Full suite must be green.
- **Max feedback latency:** 30 seconds for smoke during Slices 1-5; ~90 seconds once Slice 6 snapshot + a11y suite lands.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|--------|
| 07-01-01 | 01 | 1 | UI-01 | — | shadcn init writes trusted primitives only; lockfile committed | e2e/build | `cd apps/web && npm run build` | ⬜ pending |
| 07-01-02 | 01 | 1 | UI-02 | S-03 | reduced-motion hook strips transforms ≤120ms | build | `cd apps/web && npx tsc --noEmit` | ⬜ pending |
| 07-01-03 | 01 | 1 | UI-01 | — | Palette B token audit passes; Georgia fontFamily on body | e2e | `npx playwright test tests/phase7/tokens.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-01-04 | 01 | 1 | UI-01, UI-03 | — | /dev/palettes preview renders all three palettes with real shadcn primitives | e2e | `npx playwright test tests/phase7/palette-preview.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-01-05 | 01 | 1 | UI-01 | S-04 | seed resolver + @phase7-smoke tagged smoke entry | e2e | `npx playwright test --grep @phase7-smoke` | ⬜ pending |
| 07-02-01 | 02 | 2 | UI-01 | S-02 | five new shadcn primitives type-clean | build | `cd apps/web && npx tsc --noEmit` | ⬜ pending |
| 07-02-02 | 02 | 2 | UI-01 | S-04 | ShellNav with data-active + Button asChild; Card + Separator frame | e2e | `npx playwright test tests/phase7/cohesion.spec.ts --grep "home route"` | ⬜ pending |
| 07-02-03 | 02 | 2 | UI-01, UI-02 | S-01 | ProjectOverview panelVariants + Phase 4 autosave preserved verbatim | e2e | `npx playwright test tests/phase7/cohesion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-02-04 | 02 | 2 | UI-01 | S-01 | home + create-form + source-input-panel Palette B consistency pass | e2e | `npx playwright test tests/phase7/cohesion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-03-01 | 03 | 3 | UI-01 | S-02 | Tabs/ScrollArea/Select + shared RelationshipRow type-clean + data-selected | build | `cd apps/web && npx tsc --noEmit` | ⬜ pending |
| 07-03-02 | 03 | 3 | UI-02 | S-03 | controlled Tabs + AnimatePresence + reduced-motion; filter/search state preserved across tab switches | e2e | `npx playwright test tests/phase7/motion.spec.ts tests/phase7/reduced-motion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-04-01 | 04 | 4 | UI-01, UI-02 | S-01 | Atlas + Timeline cardSelectVariants + data-selected + reduced-motion fallback | e2e | `npx playwright test tests/phase7/motion.spec.ts tests/phase7/reduced-motion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-04-02 | 04 | 4 | UI-01, UI-02 | S-01 | Character Detail AnimatePresence crossfade; Relationships consumes shared RelationshipRow; Knowledge Section Card + evidence Button; Back button ghost + ArrowLeft | e2e | `npx playwright test tests/phase7/motion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-04-03 | 04 | 4 | UI-02, UI-03 | S-02 | Evidence Drawer Card + Motion (NOT Sheet); atlas→detail→drawer cohesion | e2e | `npx playwright test tests/phase7/motion.spec.ts tests/phase7/cohesion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-05-01 | 05 | 5 | UI-01 | S-05 | dialog/alert-dialog/tooltip/skeleton type-clean | build | `cd apps/web && npx tsc --noEmit` | ⬜ pending |
| 07-05-02 | 05 | 5 | UI-01, UI-02 | S-03 | Curation list cardSelect + detail panelVariants + save-state Badge + RelationshipRow consumer | e2e | `npx playwright test tests/phase7/curation.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-05-03 | 05 | 5 | UI-01, UI-02, UI-03 | S-01, S-04 | Merge Dialog shadcn + UI-SPEC copy verbatim + destructive variant + reduced-motion | e2e | `npx playwright test tests/phase7/curation.spec.ts tests/phase7/motion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-06-01 | 06 | 6 | UI-01 | — | globals.css legacy sweep + zero hex literals + Georgia + token-backed shadows + full journey | e2e | `npx playwright test tests/phase7/tokens.spec.ts tests/phase7/cohesion.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-06-02 | 06 | 6 | UI-01, UI-02, UI-03 | S-01, S-02 | visual snapshots 10 surfaces + axe-core a11y | e2e | `npx playwright test tests/phase7/eye-test.spec.ts --grep @phase7-smoke` | ⬜ pending |
| 07-06-03 | 06 | 6 | UI-01, UI-02, UI-03 | S-03 | 06-UI-SPEC supersession note + VALIDATION.md finalized | docs | `grep -c 'superseded by.*07-UI-SPEC' .planning/phases/06-relationship-knowledge-views/06-UI-SPEC.md && grep -c 'nyquist_compliant: true' .planning/phases/07-ui-polish-interactivity/07-VALIDATION.md` | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

Status column flips to ✅ green as each executor confirms the `<automated>` command exits 0. Slice 6 Task 3 sweeps the table after the full-suite run.

---

## Wave 0 Requirements

- [x] `apps/web/playwright.config.ts` verified + `phase7-smoke` tag active (Slice 1 Task 5)
- [x] `apps/web/tests/phase7/` directory present (Slice 1 Task 5)
- [x] `tests/phase7/tokens.spec.ts` asserts token consumption (Slice 1 seeds; Slice 6 expands with hex-literal audit + shadow audit)
- [x] `tests/phase7/motion.spec.ts` per-interaction timing assertions (Slice 3 tab-switch; Slice 4 detail mount + drawer swap; Slice 5 merge reduced-motion)
- [x] `tests/phase7/reduced-motion.spec.ts` `test.use({ reducedMotion: "reduce" })` (Slice 3 Tabs; Slices 4 + 5 extend)
- [x] `tests/phase7/cohesion.spec.ts` cross-surface journey (Slice 2 home route; Slice 4 atlas→detail→drawer; Slice 6 full journey)
- [x] Visual snapshot baselines committed (Slice 6 — `tests/phase7/snapshots/`, per-OS naming, `maxDiffPixelRatio: 0.01`)
- [x] Accessibility audit suite (Slice 6 — `@axe-core/playwright` integrated in `eye-test.spec.ts`)
- [x] `resolveSeedProjectId()` helper in `tests/phase7/setup.ts` (Slice 1 Task 5 — NO hardcoded project UUIDs anywhere)

---

## UI-01 — Consistent Visual Language

- **Per-surface visual snapshot** (Slice 6 `eye-test.spec.ts`): shell, overview, atlas, timeline, relationships tab, character detail, evidence drawer populated, curation list, curation detail, merge dialog open.
- **Token consumption audit** (Slice 6 `tokens.spec.ts`): grep `apps/web/src/**/*.tsx` (excluding `app/dev/palettes/page.tsx`) for hex literals — MUST be empty.
- **Font audit** (Slice 1 + Slice 6): `getComputedStyle(document.body).fontFamily.includes("Georgia")`.
- **Border-radius consistency**: no rogue `rounded-[…]` literals; only `--radius`-backed utilities or `var(--radius)` references.
- **Shadow consistency**: only `var(--shadow-ambient)` and `var(--shadow-elevated)` appear on Cards.

## UI-02 — Smooth Micro-animations

| Interaction | Pass criterion | Slice |
|---|---|---|
| Tab switch (Characters ↔ Timeline ↔ Relationships) | Completes 180–500 ms (envelope + Radix overhead); opacity transitions present; no layout shift > 4 px | 3 |
| Card select (atlas, timeline, curation list) | `transform` contains `scale(1.01)`; transition ≤ 250 ms | 4, 5 |
| Drawer content swap | `AnimatePresence mode="wait"` — exactly one mounted instance mid-swap; ~280 ms | 4 |
| Detail panel mount (entity nav) | Fades in 180–500 ms keyed on recordId | 4 |
| Merge dialog open/close | shadcn `tw-animate-css` default; ≤ 280 ms | 5 |
| Stagger on first paint | First item ≤ 60 ms; last item ≤ 60 ms + 4×40 ms | 4, 5 |

## UI-03 — Production-grade Cohesion

- Manual eye-test journey (Slice 6 `cohesion.spec.ts` full-journey): home → `/projects/{seedId}` → Characters tab → detail → drawer → Relationships tab → drawer swap → curation → merge dialog.
- Every `Card` uses `--radius`; only the two shadow tokens referenced (Slice 6 `tokens.spec.ts`).
- Spacing audit: gaps/padding multiples of 4 (Phase 6 spacing scale preserved).
- Visual snapshot baseline comparison (Slice 6 `eye-test.spec.ts`) — per-surface PNG diff `< 1%` pixel ratio.

## Reduced-Motion Acceptance

- Playwright launches scoped `test.use({ reducedMotion: "reduce" })` blocks.
- Tab switch: NO `transform` change; only `opacity`; duration ≤ 120 ms.
- Card select: NO `transform`; opacity-only fallback.
- Drawer content swap: NO `transform`; opacity-only.
- Detail mount: NO `transform`; opacity-only.
- Merge Dialog open: `transform` remains at identity (shadcn `tw-animate-css` respects `prefers-reduced-motion` natively).
- Covers: tab switch (Slice 3), card select (Slice 4), drawer swap (Slice 4), detail mount (Slice 4), merge dialog (Slice 5).

## Accessibility Audit (Slice 6)

Integrated via `@axe-core/playwright` in `eye-test.spec.ts`:

- Ten surfaces audited with `.withTags(["wcag2a", "wcag2aa", "wcag21aa"])`.
- Zero `critical` or `serious` violations required. `moderate` / `minor` logged non-blocking.
- Focus-ring visibility asserted via CSS outline presence on interactive primitives (Button, TabsTrigger, Input, Select trigger, DialogClose).

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Cross-surface "feels like the same product" | UI-03 | Subjective cohesion — no automated aesthetic score replaces eye-test | Slice 6 eye-test visual snapshot baselines + a second-reviewer sign-off noted in SUMMARY |
| Palette selection (A/B/C) | UI-01 | Requires human aesthetic decision | Slice 1 Palette Selection Gate via `/dev/palettes` — LOCKED 2026-04-15: Palette B Print Journal (D-10) |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies (every task in the Per-Task Verification Map carries a command)
- [x] Sampling continuity: no 3 consecutive tasks without automated verify (every Task has a build or Playwright run)
- [x] Wave 0 covers all MISSING references (resolveSeedProjectId, @phase7-smoke tag, snapshot baselines all land by Slice 6)
- [x] No watch-mode flags (Playwright runs one-shot throughout)
- [x] Feedback latency < 30 s (smoke); ~90 s once visual snapshots + axe audit land in Slice 6
- [x] `nyquist_compliant: true` set in frontmatter after Wave 0 completes

**Approval:** granted 2026-04-16
