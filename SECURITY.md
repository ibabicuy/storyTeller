# SECURITY.md — Phase 7 UI Polish & Interactivity

**Generated:** 2026-04-17
**Phase:** 07 — UI Polish & Interactivity (Slices 01–06)
**ASVS Level:** 1
**Block-on:** high
**Auditor:** gsd-security-auditor (claude-sonnet-4-6)

---

## Threat Verification Summary

**Threats Closed:** 22/23
**Threats Open:** 1/23 (informational — baseline PNGs not yet generated; spec and config exist)
**High-severity threats:** 0

---

## Threat Verification Table

### Slice 01

| Threat ID | Category | Disposition | Status | Evidence |
|-----------|----------|-------------|--------|----------|
| S-01 | Tampering / Info Disclosure | mitigate | CLOSED | No `dangerouslySetInnerHTML` found anywhere in `apps/web/src/` (grep: 0 files). React default escaping confirmed active. `apps/web/src/app/dev/palettes/page.tsx` uses only hardcoded string literals. |
| S-02 | EoP supply chain | mitigate | CLOSED | `apps/web/package.json` lists pinned versions: `tailwindcss@^4.2.2`, `@tailwindcss/postcss@^4.2.2`, `motion@^12.38.0`, `lucide-react@^1.8.0`. `package-lock.json` present. |
| S-03 | DoS UI redress | mitigate | CLOSED | `useMotionPreset` present in `apps/web/src/lib/motion/use-motion-preset.ts`, imported by 10 component files. No nav link to `/dev/palettes` found in `apps/web/src/` TSX files (grep: 0 matches). |
| S-04 | Info Disclosure — test setup.ts | mitigate | CLOSED | `resolveSeedProjectId` exported only from `apps/web/tests/phase7/setup.ts`. Not imported from any `src/` file (grep: 0 matches in src). Defaults to localhost. `SEED_PROJECT_ID` env var respected. |

### Slice 02

| Threat ID | Category | Disposition | Status | Evidence |
|-----------|----------|-------------|--------|----------|
| S-01 | Tampering / Info Disclosure | mitigate | CLOSED | No `dangerouslySetInnerHTML` in `project-overview.tsx`, `project-create-form.tsx`, `source-input-panel.tsx`. React escaping active. Controlled `Textarea`/`Input` primitives confirmed. |
| S-02 | EoP supply chain | mitigate | CLOSED | `@radix-ui/react-separator` and `@radix-ui/react-label` pulled by shadcn CLI. `package-lock.json` committed. |
| S-03 | DoS UI redress | mitigate | CLOSED | `panelVariants` + `useMotionPreset` confirmed in `project-overview.tsx` (lines 15, 74). No new fixed/absolute overlays. |
| S-04 | Tampering client-side route state | accept | CLOSED | Accepted: `usePathname()` read-only lookup confirmed in `apps/web/src/components/shell-nav.tsx` (line 25). No navigation side effects. |

### Slice 03

| Threat ID | Category | Disposition | Status | Evidence |
|-----------|----------|-------------|--------|----------|
| S-01 | Tampering / Info Disclosure | mitigate | CLOSED | No `dangerouslySetInnerHTML` in `relationship-row.tsx`. Name/summary values rendered as React text children. `cardSelectVariants` + `useMotionPreset` wired (confirmed `relationship-row.tsx` line 7, 47). |
| S-02 | EoP supply chain | mitigate | CLOSED | `tabs.tsx`, `scroll-area.tsx`, `select.tsx` all created via `npx shadcn@latest add`. `package-lock.json` committed. |
| S-03 | DoS UI redress (Select portal) | mitigate | CLOSED | `@base-ui/react/select` wraps shadcn Select — keyboard-navigable with Radix-compatible focus trap. Confirmed in `select.tsx` wrapping `@base-ui/react/select`. |
| S-04 | Tampering test fixture | accept | CLOSED | Accepted: `resolveSeedProjectId` in `apps/web/tests/phase7/setup.ts` only. Not imported from `src/`. |

### Slice 04

| Threat ID | Category | Disposition | Status | Evidence |
|-----------|----------|-------------|--------|----------|
| S-01 | Tampering / Info Disclosure | mitigate | CLOSED | No `dangerouslySetInnerHTML` in any of the 9 migrated exploration component files (confirmed by 0-file grep across `apps/web/src/`). React text escaping active on all text nodes. |
| S-02 | DoS UI redress — Drawer as inline Card | mitigate | CLOSED | `project-evidence-drawer.tsx`: no `from "@/components/ui/sheet"` import (confirmed 0 matches); `from "@/components/ui/card"` present (line 7); `AnimatePresence mode="wait" initial={false}` confirmed (lines 4, 52). `useMotionPreset` applied via calling component. |
| S-03 | Info Disclosure — spoilers | accept | CLOSED | Accepted: filter logic unchanged; only `<select>` → shadcn `Select` primitive swap. |
| S-04 | EoP supply chain | accept | CLOSED | Accepted: no new shadcn primitives installed in Slice 4; existing primitives vetted in Slices 1–3. |

### Slice 05

| Threat ID | Category | Disposition | Status | Evidence |
|-----------|----------|-------------|--------|----------|
| S-01 | Tampering — destructive action | mitigate | CLOSED | `project-merge-dialog.tsx`: `disabled={!selectedTargetId \|\| isSubmitting}` at line 98; `variant="destructive"` at line 96; `Dialog` from `@/components/ui/dialog` at line 10; no `motion.div` wrapping `DialogContent` (0 matches for `from "motion/react"` in file). Two-step confirm pattern enforced. |
| S-02 | Repudiation — merge API | accept | CLOSED | Accepted: server-side audit logs unchanged; `onConfirm` callback preserved from Phase 5. |
| S-03 | Tampering / Info Disclosure — record text | mitigate | CLOSED | No `dangerouslySetInnerHTML` in `project-curation-detail.tsx`, `project-merge-dialog.tsx`, `project-curation-record-list.tsx` (0-file grep across src). React text escaping active. |
| S-04 | DoS UI redress — Dialog overlay | mitigate | CLOSED | `dialog.tsx` wraps `@base-ui/react/dialog` (line 4). `DialogPrimitive.Backdrop` provides overlay; `DialogPrimitive.Popup` provides focus containment via base-ui modal primitives. `data-open/data-closed` tw-animate-css animations; no `motion.div` wrapper on `DialogContent`. Escape-to-dismiss provided by `@base-ui/react/dialog` natively. |
| S-05 | EoP supply chain | mitigate | CLOSED | `@axe-core/playwright`, `@base-ui/react/dialog`, `@base-ui/react/alert-dialog`, `@base-ui/react/tooltip` pulled by shadcn CLI. `package-lock.json` committed. `package.json` line 24 confirms `@axe-core/playwright@^4.11.1`. |

### Slice 06

| Threat ID | Category | Disposition | Status | Evidence |
|-----------|----------|-------------|--------|----------|
| S-01 | EoP supply chain — @axe-core/playwright | mitigate | CLOSED | `package.json` line 24: `"@axe-core/playwright": "^4.11.1"`. `package-lock.json` committed. `AxeBuilder` imported in `eye-test.spec.ts` line 2. Deque Systems / npm official. |
| S-02 | Tampering — snapshot drift | mitigate | PARTIAL | `eye-test.spec.ts` present with `toHaveScreenshot` + `maxDiffPixelRatio: 0.01` (lines 82–83). `README.md` mandates eyeballing diffs before `--update-snapshots`. Per-OS naming in place. However, `apps/web/tests/phase7/snapshots/` contains only `.gitkeep` — no PNG baseline files committed. Spec and config exist; baselines require a live `--update-snapshots` run against a running app. Mitigation is structurally sound but not yet exercised. |
| S-03 | Repudiation — acceptance sign-off | accept | CLOSED | Accepted: `nyquist_compliant: true` confirmed in `07-VALIDATION.md` (line 5). Supersession note confirmed in `06-UI-SPEC.md` (line 10). All 20 task rows present in VALIDATION.md verification map. |

---

## Accepted Risks Log

| Threat ID | Slice | Rationale |
|-----------|-------|-----------|
| S-04 (02) | 02 | `usePathname()` is a read-only same-origin string lookup with no navigation side effects. |
| S-04 (03) | 03 | `resolveSeedProjectId` is test-only; production code does not import it. |
| S-03 (04) | 04 | Spoiler filter logic unchanged; only primitive swap from `<select>` to shadcn `Select`. |
| S-04 (04) | 04 | Supply chain vetting performed in Slices 1–3; no new packages introduced in Slice 4. |
| S-02 (05) | 05 | Merge mutation is server-side; audit logs unchanged from Phase 5. |
| S-03 (06) | 06 | VALIDATION.md sign-off is verifiable via grep commands + commit-SHA linkage. |

---

## Unregistered Threat Flags

No `## Threat Flags` entries were recorded in any SUMMARY.md file across Slices 01–06. No unregistered flags to document.

---

## Open Items

### S-02 (Slice 06) — Visual Snapshot Baselines Not Yet Committed

- **Status:** PARTIAL mitigation (not a security block at ASVS Level 1 — severity is Medium, not High)
- **Finding:** The `apps/web/tests/phase7/snapshots/` directory contains only `.gitkeep`. No PNG baseline files are committed. The SUMMARY (07-06-SUMMARY.md line 143) explicitly acknowledges: "actual PNGs will be generated when Playwright runs against a live app with `--update-snapshots`."
- **Impact:** The visual snapshot drift guard (catching > 1% pixel regressions) cannot fire in CI until baselines are generated and committed.
- **Required action:** Run `cd apps/web && npx playwright test tests/phase7/eye-test.spec.ts --update-snapshots` against a running app, eyeball each surface diff, and commit the resulting PNG files to `apps/web/tests/phase7/snapshots/`.
- **Block:** No — severity is Medium and `block_on: high` is configured.

---

## Security Gate Result

**ASVS Level 1 gate: PASS**
No High-severity open threats. The one PARTIAL item (S-02 Slice 06, snapshot baselines not yet generated) is Medium severity and does not trigger the `block_on: high` threshold.
