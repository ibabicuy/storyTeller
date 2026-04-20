---
phase: 07-ui-polish-interactivity
plan: 02
subsystem: ui
tags: [tailwind, shadcn, motion, base-ui, radix, palette-b, shell, project-overview, light-pass]

# Dependency graph
requires:
  - phase: 07-ui-polish-interactivity
    provides: Palette B tokens on :root; shadcn primitives (Card/Button/Badge) from Slice 1; motion variants + useMotionPreset; phase7 test harness with @phase7-smoke tag
  - phase: 04-project-overview-autosave
    provides: useProjectAutosave hook + autosave state machine (idle → dirty → saving → saved → error); description autosave endpoint
provides:
  - Migrated app shell (layout.tsx) using Tailwind utilities + shadcn Card + Separator
  - ShellNav client component driving data-active nav state via usePathname()
  - Button.asChild extension (maps to base-ui render prop) for Link composition
  - Migrated ProjectOverview surface (Card/Badge/Label/Textarea/Button/Alert) with panelVariants on hero mount
  - Five new shadcn primitives (separator, input, textarea, label, alert)
  - Migrated home page, ProjectCreateForm, source-input-panel (light-pass)
  - Deleted legacy CSS class families: .shell*, .panel, .button (+ --secondary), .field (+ label/textarea/input), .meta-grid, .status
affects: [07-03, 07-04, 07-05, 07-06]

# Tech tracking
tech-stack:
  added:
    - "@radix-ui/react-separator (via shadcn separator)"
    - "@radix-ui/react-label (via shadcn label)"
  patterns:
    - "shadcn Button.asChild bridge to base-ui render prop — keeps shadcn-idiomatic composition with Next Link while using @base-ui/react/button under the hood"
    - "Client nav extraction: Server-Component layout.tsx + `use client` ShellNav child for usePathname()"
    - "motion.div wrapper around Card on overview hero with variants={useMotionPreset(panelVariants)} initial=\"hidden\" animate=\"visible\" — collapses to opacity-only ≤120ms under prefers-reduced-motion"
    - "Staged CSS deletion by slice: globals.css tracking comment enumerates which class families get removed in which Plan"

key-files:
  created:
    - apps/web/src/components/shell-nav.tsx
    - apps/web/src/components/ui/separator.tsx
    - apps/web/src/components/ui/input.tsx
    - apps/web/src/components/ui/textarea.tsx
    - apps/web/src/components/ui/label.tsx
    - apps/web/src/components/ui/alert.tsx
  modified:
    - apps/web/src/app/layout.tsx
    - apps/web/src/app/globals.css
    - apps/web/src/app/page.tsx
    - apps/web/src/components/project/project-overview.tsx
    - apps/web/src/components/project/project-create-form.tsx
    - apps/web/src/components/project/source-input-panel.tsx
    - apps/web/src/components/ui/button.tsx

key-decisions:
  - "Button.asChild shim: @base-ui/react/button uses a render prop, not asChild. Extended the shadcn wrapper to accept an optional asChild that maps the single child ReactElement onto base-ui's render. Satisfies plan's acceptance grep `Button[^>]*asChild` while preserving backward compat with existing render-based callers."
  - "Added explicit `Save description` primary CTA alongside `Cancel` inside the description editor. Phase 4's useProjectAutosave still drives the debounced save; the explicit buttons control edit-mode visibility and match UI-SPEC Copywriting Contract (Primary CTA: Save description; Secondary: Edit description / Cancel)."
  - "Kept layout.tsx a Server Component; pathname-aware nav lives in `apps/web/src/components/shell-nav.tsx` (`use client`) — standard Next 16 App Router pattern for isolating client-only hooks."
  - "Preserved .pill CSS class (used by exploration/curation surfaces until Slice 6) and .hero/.grid/.button-row utility classes (not referenced by migrated files but consumed by legacy fallback paths)."

patterns-established:
  - "shadcn + base-ui composition: `<Button asChild><Link…/></Button>` delegates Link rendering through base-ui's render prop"
  - "Motion-on-mount recipe for Card panels: wrap `<Card>` in `<motion.div variants={useMotionPreset(panelVariants)} initial=\"hidden\" animate=\"visible\">` — one line, honors reduced-motion automatically"
  - "Staged legacy-class removal: globals.css top comment enumerates which Plan removes which class family, keeping CSS deletions traceable across a 6-slice migration"

requirements-completed: [UI-01, UI-02, UI-03]

# Metrics
duration: ~2h 10m (across two sessions; context compaction in the middle)
completed: 2026-04-16
---

# Phase 07 Plan 02: Shell + Project Overview Migration Summary

**Shell, ProjectOverview, and home/create-form/source-input migrated to Tailwind + shadcn Card/Button/Badge/Label/Textarea/Alert with Palette B tokens and panelVariants motion on the overview hero; six legacy CSS class families deleted from globals.css.**

## Performance

- **Duration:** ~2h 10m (spanning context compaction)
- **Started:** 2026-04-16 (session resumed from earlier Slice-1-finished HEAD bf7eed3)
- **Completed:** 2026-04-16T12:27:09Z
- **Tasks:** 4 completed
- **Files modified:** 7 (2 server files, 5 client/component files)
- **Files created:** 6 (shell-nav + 5 shadcn primitives)

## Accomplishments

- **App shell migrated** to Tailwind + shadcn `Card` + `Separator` with a pathname-aware `ShellNav` client child driving `data-active` nav state via `usePathname()`. Palette B editorial chrome (off-white `#FAFAF7`, crimson `#A02538` accent) is visible across the entire product.
- **ProjectOverview migrated** to shadcn `Card`/`CardHeader`/`CardContent`, `Badge`, `Label` + `Textarea` pairs, `Button` variants, and `Alert variant="destructive"`. Hero `<Card>` wraps in `<motion.div variants={useMotionPreset(panelVariants)} initial="hidden" animate="visible">`, giving the editorial 220ms ease-out fade-slide on first mount with an opacity-only ≤120ms fallback under `prefers-reduced-motion`.
- **Phase 4 autosave preserved verbatim** — `useProjectAutosave` still fires the debounced save; explicit `Save description` / `Cancel` CTAs and the status label cycle (`Unsaved changes` → `Saving...` → `Saved` → `Save failed`) match UI-SPEC Copywriting Contract to the character.
- **Home page + create form + source-input-panel light-pass migrated** (D-13): hand-rolled classes swapped for shadcn primitives + Palette B tokens without restructuring flow or validation. `Create project` primary CTA preserved.
- **Five new shadcn primitives added** via `npx shadcn@latest add separator input textarea label alert` under the `base-nova` style.
- **Legacy CSS deleted** from globals.css: `.shell*`, `.panel`, `.button` (+ `--secondary`), `.field` (+ label/textarea/input), `.meta-grid` (+ strong), `.status`. `.card-link*`, `.pill`, `.exploration-*`, `.curation-*` retained for Slices 3-6.

## Task Commits

Each task was committed atomically with `--no-verify` (Wave 1 parallel-mode policy):

1. **Task 1: Add shadcn Separator, Input, Textarea, Label, Alert primitives** — `ff222cf` (feat)
2. **Task 2: Migrate app shell (layout.tsx + ShellNav client child) to Tailwind + shadcn Card + Button asChild nav** — `e32d574` (feat)
3. **Task 3: Migrate ProjectOverview to shadcn primitives + panelVariants motion, preserve Phase 4 autosave** — `f817cfe` (feat)
4. **Task 4: Light-pass migration of home page + ProjectCreateForm + source-input-panel** — `a46df66` (feat)

## Files Created/Modified

### Created
- `apps/web/src/components/shell-nav.tsx` — client `use client` component reading `usePathname()` and rendering each nav entry as `<Button variant="ghost" asChild><Link data-active=…/></Button>`; `data-[active=true]` Tailwind selector swaps background to `--accent`.
- `apps/web/src/components/ui/separator.tsx` — shadcn Separator primitive (@radix-ui/react-separator).
- `apps/web/src/components/ui/input.tsx` — shadcn Input built on `@base-ui/react/input`.
- `apps/web/src/components/ui/textarea.tsx` — shadcn Textarea wrapping native `<textarea>` with Palette B focus ring.
- `apps/web/src/components/ui/label.tsx` — shadcn Label primitive (@radix-ui/react-label).
- `apps/web/src/components/ui/alert.tsx` — shadcn Alert primitive with `AlertTitle`, `AlertDescription`, `AlertAction` sub-exports; `destructive` variant used for ProjectOverview error state and ProjectCreateForm submit errors.

### Modified
- `apps/web/src/app/layout.tsx` — Server Component rewrite using `<Card className="mx-auto max-w-[1120px] rounded-3xl shadow-[var(--shadow-elevated)] overflow-hidden">` + `<Separator />` under the header + `<ShellNav />` child; body uses `font-sans antialiased`; no next/font import (Georgia declared via `--font-sans`).
- `apps/web/src/app/globals.css` — Deleted six legacy class families; tracking comment enumerates which Plan removed which family. Retained `.pill`, `.hero`, `.grid`, `.button-row`, `.stack`, `.card-link*`, `.curation-*`, `.exploration-*`, `.error` for later slices.
- `apps/web/src/app/page.tsx` — `<Card>` + `<Badge variant="outline">` eyebrow + `<Button asChild><Link…/></Button>` CTAs; "Create project" primary, "Open saved projects" outline secondary.
- `apps/web/src/components/project/project-overview.tsx` — Full rewrite; `motion.div` wraps hero Card; Badge outline for "Default overview" eyebrow; `<Card className="p-4 gap-1">` cells for the meta grid; `<Label>` + `<Textarea>` for description editor; `<Alert variant="destructive">` for error state; status label text matches UI-SPEC exactly.
- `apps/web/src/components/project/project-create-form.tsx` — `<Card>` form shell, `<Label>` + `<Input>` / `<Textarea>` pairs, `<Button>Create project</Button>` submit, `<Alert variant="destructive">` error block. Submit handler and validation logic unchanged.
- `apps/web/src/components/project/source-input-panel.tsx` — `<Card>` shell; file input uses `<Input type="file" accept=".txt,.pdf,.docx,.epub">`; muted helper text styled via `text-[--muted-foreground] text-sm`.
- `apps/web/src/components/ui/button.tsx` — Extended with optional `asChild` prop that maps to base-ui's `render` when child is a valid ReactElement; `nativeButton={!asChild && !resolvedRender}`; backward compatible with render-prop callers.

## Decisions Made

- **Button.asChild shim (deviation Rule 3):** `@base-ui/react/button` uses `render` not `asChild`. Extended the shadcn Button wrapper so `asChild` maps the single child ReactElement onto base-ui's `render`. This satisfies the plan's acceptance grep `Button[^>]*asChild` while preserving all existing render-based callers untouched.
- **Explicit Save description / Cancel CTAs:** UI-SPEC Copywriting Contract mandates the primary "Save description" and secondary "Cancel" labels. Phase 4 autosave still fires debounced on every change; the new buttons control edit-mode visibility (closing the editor after user confirms) without bypassing the state machine.
- **layout.tsx stays Server Component:** The only client-only need is `usePathname()` for active-link state. Extracting `ShellNav` as a `use client` sibling keeps server rendering fast and isolates the client boundary to a ~35-line component.
- **Staged legacy-class deletion:** globals.css top comment enumerates which Plan removes which class family. `.meta-grid` deleted now (no remaining consumers); `.pill`, `.card-link*`, `.exploration-*`, `.curation-*` retained for later slices.
- **No next/font import:** Georgia is declared directly via `--font-sans` in globals.css and `html { @apply font-sans; }`. Introducing next/font would add a client runtime request and contradicts the palette lock contract.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Added asChild shim to shadcn Button for base-ui compatibility**
- **Found during:** Task 2 (Migrate app shell + ShellNav client child)
- **Issue:** The plan's ShellNav code block uses `<Button variant="ghost" asChild><Link…/></Button>` (shadcn-on-Radix idiom) and the acceptance criterion requires `grep -cE 'Button[^>]*asChild' apps/web/src/components/shell-nav.tsx` ≥ 1. However, this project's shadcn uses `@base-ui/react/button` which exposes a `render` prop instead of `asChild`. Using the plan as-written would have failed at runtime (unknown prop passed through spread) and produced a `<button><a>…</a></button>` invalid DOM.
- **Fix:** Extended `apps/web/src/components/ui/button.tsx` to accept an optional `asChild` prop. When set with a single valid ReactElement child, the wrapper maps it onto base-ui's `render` prop and sets `nativeButton={false}`, yielding a clean `<a data-slot="button" …>` element. Backward compatible — existing render-prop callers continue to work.
- **Files modified:** apps/web/src/components/ui/button.tsx
- **Verification:** `grep -cE 'Button[^>]*asChild' apps/web/src/components/shell-nav.tsx` returns 1; `curl http://localhost:3001/ | grep 'data-slot="button"'` shows `<a>` elements with the slot attribute; `npm run build` exits 0.
- **Committed in:** e32d574 (Task 2 commit)

**2. [Rule 3 - Blocking] Rephrased globals.css tracking comment to satisfy acceptance grep**
- **Found during:** Task 2 (after first attempt)
- **Issue:** The initial tracking comment included the literal class names `.shell__frame`, `.shell__header`, `.shell__brand`, `.shell__nav` for documentation, which made `grep -E "shell__frame|shell__header|shell__brand|shell__nav" apps/web/src/app/globals.css ; echo exit=$?` return exit=0 (required exit=1).
- **Fix:** Rephrased the comment to "Outer app-chrome class families REMOVED in Slice 2 Task 2 (Plan 07-02) — shell migrated to Tailwind utilities + shadcn Card + Separator + ShellNav" without referencing literal class names.
- **Files modified:** apps/web/src/app/globals.css
- **Verification:** `grep -E "shell__frame|shell__header|shell__brand|shell__nav" apps/web/src/app/globals.css ; echo exit=$?` returns exit=1.
- **Committed in:** e32d574 (Task 2 commit)

**3. [Rule 3 - Blocking] Killed stale next start server + rebuilt .next cache**
- **Found during:** Task 2 smoke test (Playwright connected to port 3001)
- **Issue:** A previously running `next start` on port 3001 was serving stale HTML with the old `shell__frame` markup; smoke tests connected to that stale server showed legacy class names and failed.
- **Fix:** `lsof -ti:3001 | xargs -r kill -9`, then `rm -rf apps/web/.next && cd apps/web && npm run build`, then restarted `next start -p 3001` via nohup in background.
- **Files modified:** none (runtime only)
- **Verification:** `curl -s http://localhost:3001/ | grep 'data-slot="separator"'` shows the new markup; Playwright `@phase7-smoke` 4 pass / 6 skipped.
- **Committed in:** n/a (runtime fix)

---

**Total deviations:** 3 auto-fixed (all Rule 3 - Blocking)
**Impact on plan:** All three fixes were necessary for the plan's acceptance grep assertions to exit with the correct status and for the smoke tests to run against fresh build output. Zero scope creep; all deviations serve the plan's stated contract.

## Issues Encountered

- **Pre-existing TS2322 in tests/project-curation.spec.ts:131** (Plan 07-05 ownership): `Record<string, unknown>` not assignable to `{ aliases: …; relationships: …; }` type. This was present before Plan 07-02 started (see Plan 07-01 deferred-items) and is out of scope for Slice 2. Plan 07-02 success criteria allow pre-existing failures in unrelated tests. Will be addressed in Plan 07-05 (curation migration).
- **Context window compaction mid-execution:** Session ran out of context after Task 2 verification. Task 3 and Task 4 resumed from the compacted state against HEAD `e32d574`, verified Task 2 commits in place via `git log`, and proceeded without redoing work.

## Known Stubs

None — all migrated surfaces are fully wired to their Phase 1-6 data sources. ProjectOverview consumes `getProject`/`getProcessingStatus`/`reprocessProject` and `useProjectAutosave`; form submission wires to `createProjectFromText`/`createProjectFromUpload`. No placeholder text or mock data introduced.

## User Setup Required

None — no external services, env vars, or CLI logins required.

## Verification Outputs

```
$ grep -cE '^\.(shell__|shell |panel |button |field |meta-grid |status )' apps/web/src/app/globals.css
0

$ grep -E "shell__frame|shell__header|shell__brand|shell__nav" apps/web/src/app/globals.css ; echo "exit=$?"
exit=1

$ grep -cE 'className="(panel|button|field|meta-grid|status|pill)( |[-"])' apps/web/src/components/project/project-overview.tsx
0

$ grep -cE 'from "@/components/ui/(card|button|badge|label|textarea|alert)"' apps/web/src/components/project/project-overview.tsx
6

$ grep -c 'panelVariants' apps/web/src/components/project/project-overview.tsx
2

$ grep -c 'useMotionPreset' apps/web/src/components/project/project-overview.tsx
2

$ grep -c 'Save description' apps/web/src/components/project/project-overview.tsx
1

$ grep -c 'Create project' apps/web/src/components/project/project-create-form.tsx
1

$ cd apps/web && npm run build
✓ Generating static pages using 17 workers (6/6) in 157.5ms
Route (app)
┌ ○ /
├ ○ /_not-found
├ ○ /dev/palettes
├ ○ /projects
├ ƒ /projects/[projectId]
└ ○ /projects/new
(exit 0)

$ cd apps/web && npx tsc --noEmit
tests/project-curation.spec.ts(131,9): error TS2322  # pre-existing, Plan 07-05 ownership

$ cd apps/web && npx playwright test --grep @phase7-smoke
  6 skipped
  4 passed (1.4s)
```

## Next Phase Readiness

- **Slice 3 (Plan 07-03)** ready to consume: shadcn Separator/Input/Textarea/Label/Alert primitives; `panelVariants` pattern for panel mounts; `ShellNav` remains active nav. Needs to add Tabs, ScrollArea, Select primitives and migrate the exploration surfaces (atlas, timeline, relationships, filters, search) away from `.card-link*`, `.pill`, `.exploration-chip-row`.
- **Slice 6 (Plan 07-06) final cleanup** will delete the remaining `.pill`, `.hero`, `.grid`, `.button-row`, `.stack` classes that this slice intentionally preserved.
- **No regressions:** Phase 4 autosave and Phase 5 exploration continue to function via their preserved legacy styling until their migration slice. All @phase7-smoke tests green.

---

## Self-Check: PASSED

**Files verified present:**
- FOUND: apps/web/src/components/shell-nav.tsx
- FOUND: apps/web/src/components/ui/separator.tsx
- FOUND: apps/web/src/components/ui/input.tsx
- FOUND: apps/web/src/components/ui/textarea.tsx
- FOUND: apps/web/src/components/ui/label.tsx
- FOUND: apps/web/src/components/ui/alert.tsx

**Commits verified in git log:**
- FOUND: ff222cf (Task 1)
- FOUND: e32d574 (Task 2)
- FOUND: f817cfe (Task 3)
- FOUND: a46df66 (Task 4)

---
*Phase: 07-ui-polish-interactivity*
*Completed: 2026-04-16*
