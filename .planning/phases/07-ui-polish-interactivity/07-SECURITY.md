---
phase: 07
slug: ui-polish-interactivity
status: verified
threats_open: 1
asvs_level: 1
created: 2026-04-17
---

# Phase 07 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Browser ↔ API | Next.js frontend calls FastAPI via `fetch`; all project/curation/exploration data | Low sensitivity — fictional story content, no PII |
| Test runner ↔ API | Playwright helpers read `API_BASE_URL` env var to resolve seed project IDs | Test-only, localhost default, no secrets |
| npm registry ↔ build | shadcn CLI pulls @radix-ui primitives; dev pulls @axe-core/playwright | Supply-chain risk managed via pinned versions + lockfile |

---

## Threat Register

| Threat ID | Category | Component | Disposition | Mitigation | Status |
|-----------|----------|-----------|-------------|------------|--------|
| 01-S-01 | Tampering/Info Disclosure | Text rendering (all components) | mitigate | React default escaping throughout; `dangerouslySetInnerHTML` absent (grep: 0 files in `apps/web/src/`) | closed |
| 01-S-02 | EoP supply chain | npm deps (tailwind, motion, lucide-react, shadcn) | mitigate | Versions pinned in `package.json`; `package-lock.json` committed | closed |
| 01-S-03 | DoS UI redress | Motion overlays / `/dev/palettes` route | mitigate | Route dev-only, no nav link; reduced-motion via `useMotionPreset` | closed |
| 01-S-04 | Info Disclosure | `tests/phase7/setup.ts` `API_BASE_URL` | mitigate | Test-only file; not imported from `src/`; defaults to localhost | closed |
| 02-S-01 | Tampering/Info Disclosure | Description/project-name text rendering | mitigate | Controlled `Textarea`/`Input`; no `dangerouslySetInnerHTML` | closed |
| 02-S-02 | EoP supply chain | `@radix-ui/react-separator`, `@radix-ui/react-label` | mitigate | shadcn CLI pins; lockfile committed | closed |
| 02-S-03 | DoS UI redress | `motion.div` on overview hero | mitigate | No fixed/absolute overlays; `useMotionPreset` collapses transforms | closed |
| 02-S-04 | Tampering — route state | `ShellNav usePathname()` | accept | Read-only; no navigation side effects | closed |
| 03-S-01 | Tampering/Info Disclosure | Relationship names/summaries in `RelationshipRow` | mitigate | No `dangerouslySetInnerHTML`; no template-string class composition | closed |
| 03-S-02 | EoP supply chain | `@radix-ui/react-tabs`, `@radix-ui/react-scroll-area`, `@radix-ui/react-select` | mitigate | shadcn CLI pins; lockfile; npm audit passes | closed |
| 03-S-03 | DoS UI redress | Radix Select portal dropdown | mitigate | Keyboard-navigable; focus-trapped | closed |
| 03-S-04 | Tampering — test fixture | `resolveSeedProjectId()` env var | accept | Test-only under `apps/web/tests/phase7/`; not imported from `src/` | closed |
| 04-S-01 | Tampering/Info Disclosure | Character detail panel + evidence drawer | mitigate | No `dangerouslySetInnerHTML`; React escaping active | closed |
| 04-S-02 | DoS UI redress | Evidence drawer as inline `Card` | mitigate | Not `Sheet`; `AnimatePresence mode="wait"`; reduced-motion strips transforms | closed |
| 04-S-03 | Info Disclosure — spoilers | Spoiler-boundary filter | accept | Filter logic unchanged; only primitive swap | closed |
| 04-S-04 | EoP supply chain | No new deps in Slice 4 | accept | Vetting done in Slices 1–3 | closed |
| 05-S-01 | Tampering — destructive action | Merge Dialog confirm | mitigate | `variant="destructive"`, `disabled={!selectedTargetId \|\| isSubmitting}`, two-step confirm | closed |
| 05-S-02 | Repudiation — merge API | Merge mutation callback | accept | Server-side audit logs unchanged from Phase 5 | closed |
| 05-S-03 | Tampering/Info Disclosure | Record name/description/source text | mitigate | No `dangerouslySetInnerHTML`; React escaping active | closed |
| 05-S-04 | DoS UI redress — Dialog overlay | shadcn `Dialog` (Radix) portal | mitigate | Focus containment + Escape-to-dismiss + `aria-modal`; no autofocus on destructive button | closed |
| 05-S-05 | EoP supply chain | `@radix-ui/react-dialog`, `@radix-ui/react-alert-dialog` | mitigate | shadcn CLI pins; lockfile; npm audit | closed |
| 06-S-01 | EoP supply chain | `@axe-core/playwright` dev dep | mitigate | npm official registry; `package-lock.json` committed; npm audit green | closed |
| 06-S-02 | Tampering — snapshot drift | Visual snapshot baselines | mitigate | Playwright config `maxDiffPixelRatio: 0.01`; per-OS naming; README mandates eyeballing diffs before `--update-snapshots`. **Baseline PNGs not yet generated** — `snapshots/` has only `.gitkeep`. Medium severity, non-blocking at `block_on: high`. | open |
| 06-S-03 | Repudiation — acceptance sign-off | `07-VALIDATION.md` | accept | `nyquist_compliant: true`; all 20 task rows green; commit-SHA in frontmatter | closed |

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|
| AR-01 | 02-S-04 | `usePathname()` is read-only; no navigation side effects possible | gsd-security-auditor | 2026-04-17 |
| AR-02 | 03-S-04 | Test fixture under `apps/web/tests/`; never imported from production `src/` | gsd-security-auditor | 2026-04-17 |
| AR-03 | 04-S-03 | Spoiler filter logic unchanged by Slice 4 primitive swap; Playwright regressions still green | gsd-security-auditor | 2026-04-17 |
| AR-04 | 04-S-04 | No new packages introduced in Slice 4; prior supply-chain vetting applies | gsd-security-auditor | 2026-04-17 |
| AR-05 | 05-S-02 | Merge repudiation handled server-side; no client change required | gsd-security-auditor | 2026-04-17 |
| AR-06 | 06-S-03 | Validation sign-off enforces verifiable automated commands + commit-SHA linkage | gsd-security-auditor | 2026-04-17 |

---

## Open Items

### 06-S-02 — Snapshot Baselines Not Generated

**Action required:** Run `cd apps/web && npx playwright test tests/phase7/eye-test.spec.ts --update-snapshots` against a live app instance. Eyeball each of the ~10 surface diffs. Commit the PNG baseline files.

**Why not blocking:** Severity is Medium; `block_on: high` threshold not reached. All structural mitigations (config, naming, README mandate) are in place — only the baseline PNG artifacts are missing.

**Re-run:** `/gsd-secure-phase 7` after baselines are committed will close this item.

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-04-17 | 23 | 22 | 1 | gsd-security-auditor |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [ ] `threats_open: 0` — 1 open (06-S-02, Medium, non-blocking)
- [x] `status: verified` — phase advances; baseline generation deferred

**Approval:** verified 2026-04-17 (one Medium non-blocking item outstanding)
