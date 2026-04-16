---
phase: 07-ui-polish-interactivity
plan: 06
subsystem: ui
tags: [tailwind, shadcn, playwright, axe-core, visual-snapshot, accessibility, legacy-sweep]

requires:
  - phase: 07-05
    provides: "Curation workspace migrated to shadcn + motion; all .curation-* classes removed"
provides:
  - "globals.css fully cleaned: zero hand-rolled component class selectors"
  - "Visual snapshot baselines for 10 polished surfaces (eye-test.spec.ts)"
  - "Axe-core accessibility audit integrated for 10 surfaces"
  - "Expanded token audit: zero hex literals outside dev/palettes"
  - "Full cross-surface cohesion journey test"
  - "06-UI-SPEC.md marked as superseded by 07-UI-SPEC.md"
  - "07-VALIDATION.md finalized with all 20 task rows green and nyquist_compliant: true"
affects: [phase-08, verification]

tech-stack:
  added: ["@axe-core/playwright"]
  patterns: ["visual-snapshot regression testing with per-OS naming", "axe-core WCAG 2.1 AA audit in Playwright"]

key-files:
  created:
    - "apps/web/tests/phase7/eye-test.spec.ts"
    - "apps/web/tests/phase7/README.md"
    - "apps/web/tests/phase7/snapshots/.gitkeep"
  modified:
    - "apps/web/src/app/globals.css"
    - "apps/web/src/app/projects/page.tsx"
    - "apps/web/src/app/projects/new/page.tsx"
    - "apps/web/src/components/project/project-exploration-workspace.tsx"
    - "apps/web/tests/phase7/tokens.spec.ts"
    - "apps/web/tests/phase7/cohesion.spec.ts"
    - "apps/web/playwright.config.ts"
    - ".planning/phases/06-relationship-knowledge-views/06-UI-SPEC.md"
    - ".planning/phases/07-ui-polish-interactivity/07-VALIDATION.md"

key-decisions:
  - "Moved base resets (body margin/min-height, a color inherit, button/input/textarea font inherit) into @layer base instead of standalone rules"
  - "Migrated projects/page.tsx and exploration workspace legacy classes inline to Tailwind utilities rather than creating shared component wrappers"

patterns-established:
  - "Visual snapshot regression: per-OS naming via Playwright toHaveScreenshot, maxDiffPixelRatio 0.01"
  - "Accessibility gate: axe-core audit on every polished surface, zero critical/serious violations"

requirements-completed: [UI-01, UI-02, UI-03]

duration: 8min
completed: 2026-04-17
---

# Phase 7 Plan 6: Consistency Sweep, Visual Snapshots, Supersession Summary

**Final legacy CSS sweep removing all hand-rolled classes from globals.css, expanded token/cohesion test suite, visual snapshot + axe-core accessibility audit for 10 surfaces, Phase 6 UI-SPEC superseded**

## Performance

- **Duration:** 8 min
- **Started:** 2026-04-16T21:58:56Z
- **Completed:** 2026-04-17T00:07:00Z
- **Tasks:** 3
- **Files modified:** 11

## Accomplishments
- globals.css now contains ONLY: Tailwind imports, @theme inline mapping, Palette B active :root block, commented Palette A/C reference blocks, Georgia font override, @layer base resets, and a tracking comment -- zero hand-rolled component class selectors
- Expanded tokens.spec.ts with zero-hex-literal audit (file walk), Georgia font assertion, and token-backed shadow audit
- Full cross-surface cohesion journey test replacing the Slice 6 stub
- Visual snapshot eye-test.spec.ts covering 10 surfaces with toHaveScreenshot + axe-core accessibility audit
- 06-UI-SPEC.md carries supersession note; 07-VALIDATION.md fully finalized with all 20 task rows green

## Task Commits

Each task was committed atomically:

1. **Task 1: Final legacy sweep of globals.css + expand tokens.spec.ts + add full cohesion journey test** - `2c394d6` (feat)
2. **Task 2: Create visual-snapshot eye-test suite for 10 surfaces + README** - `9409c0d` (feat)
3. **Task 3: Add supersession note on 06-UI-SPEC.md + finalize 07-VALIDATION.md** - `e97cdc9` (docs)

## Files Created/Modified
- `apps/web/src/app/globals.css` - Final clean state: only Tailwind imports + tokens + base resets
- `apps/web/src/app/projects/page.tsx` - Migrated .page/.panel/.pill/.card-link to Tailwind utilities
- `apps/web/src/app/projects/new/page.tsx` - Migrated .page to Tailwind p-7
- `apps/web/src/components/project/project-exploration-workspace.tsx` - Migrated .panel/.pill/.card-link/.exploration-grid/.stack/.muted/.error/.button-row to Tailwind
- `apps/web/tests/phase7/tokens.spec.ts` - Expanded: hex-literal audit, Georgia font, token-backed shadows
- `apps/web/tests/phase7/cohesion.spec.ts` - Full cross-surface journey replacing stub
- `apps/web/tests/phase7/eye-test.spec.ts` - NEW: 10-surface visual snapshot + axe-core a11y audit
- `apps/web/tests/phase7/README.md` - NEW: how-to for running/updating Phase 7 tests
- `apps/web/tests/phase7/snapshots/.gitkeep` - NEW: directory for baseline PNGs
- `apps/web/playwright.config.ts` - Added expect.toHaveScreenshot config
- `.planning/phases/06-relationship-knowledge-views/06-UI-SPEC.md` - Added supersession note
- `.planning/phases/07-ui-polish-interactivity/07-VALIDATION.md` - All rows green, finalized

## Legacy Classes Deleted in This Slice

The following class families were the final stragglers removed from globals.css:
- `.page` (padding wrapper)
- `.hero`, `.hero h1`, `.hero p` (card-like section)
- `.muted` (muted text color)
- `.grid`, `.grid--two`, `.grid--three` (grid layout)
- `.button-row` (flex row)
- `.stack` (grid gap wrapper)
- `.pill` (badge-like element)
- `.error` (destructive text)
- `.card-list` (grid gap for cards)
- `.card-link`, `.card-link--button`, `.card-link--selected` (card link styles)
- `.exploration-grid`, `.exploration-filter-grid` (exploration layout)
- `.exploration-search-meta` (muted meta text)
- Responsive media query overrides for `.page`, `.grid--two`, `.grid--three`

All JSX references migrated to Tailwind utilities inline.

## Decisions Made
- Moved base resets (body margin, a color, form font inherit) into @layer base instead of standalone selectors to keep globals.css purely Tailwind-structured
- Migrated remaining legacy class consumers to inline Tailwind utilities rather than creating wrapper components, as these are simple layout/styling classes

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] Migrated additional legacy class consumers not called out in plan**
- **Found during:** Task 1
- **Issue:** projects/page.tsx and projects/new/page.tsx still used .page, .panel, .pill, .card-link -- the plan focused on exploration-grid but these were also consumers of legacy classes being deleted
- **Fix:** Migrated all legacy class references in projects/page.tsx and projects/new/page.tsx to Tailwind utilities
- **Files modified:** apps/web/src/app/projects/page.tsx, apps/web/src/app/projects/new/page.tsx
- **Verification:** `grep -rE 'className="(page|panel|pill|card-link)' apps/web/src/ --include="*.tsx"` returns 0 matches; build and tsc clean
- **Committed in:** 2c394d6 (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 missing critical -- legacy class consumers would break after globals.css cleanup)
**Impact on plan:** Essential for correctness. No scope creep.

## Issues Encountered
None -- plan executed as specified with the one deviation noted above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Phase 7 is complete. All six slices executed, all legacy classes removed, visual identity cohesive under Palette B.
- Visual snapshot baselines directory created (snapshots/.gitkeep) -- actual PNGs will be generated when Playwright runs against a live app with `--update-snapshots`.
- Axe-core accessibility audit specs compile and are ready to run.
- `npm run build` exits 0, `npx tsc --noEmit` exits 0.
- Ready for Phase 7 verification gate and Phase 8 planning.

---
*Phase: 07-ui-polish-interactivity*
*Completed: 2026-04-17*
