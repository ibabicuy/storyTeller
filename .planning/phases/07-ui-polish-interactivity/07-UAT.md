---
status: testing
phase: 07-ui-polish-interactivity
source:
  - 07-01-SUMMARY.md
  - 07-02-SUMMARY.md
  - 07-03-SUMMARY.md
  - 07-04-SUMMARY.md
  - 07-05-SUMMARY.md
  - 07-06-SUMMARY.md
started: 2026-04-17T07:55:00Z
updated: 2026-04-17T07:55:00Z
---

## Current Test

number: 4
name: Autosave Preserved (Phase 4)
expected: |
  On a project overview, edit the description and click "Save description".
  Status label cycles through "Unsaved changes" → "Saving..." → "Saved".
  Copy matches exactly — no regression from the Phase 4 contract.
awaiting: user response

## Tests

### 1. Editorial Shell (Palette B)
expected: |
  Open the app at `/`. The shell should feel editorial:
    - Cool off-white background (#FAFAF7), not stark white
    - Single rounded Card frame centered, max-width ~1120px
    - Georgia serif everywhere including nav links
    - Crimson (#A02538) accent reserved for primary affordances only
result: [pass]

### 2. Navigation Active State
expected: |
  Click between "Home" / "Projects" / "New project" links in the header.
  The active link shows a visible highlight (crimson background + paper-colored text).
  Navigation should feel instant (client-side, no full page refresh).
result: [pass]
notes: |
  Rebuilt as segmented-control pill in follow-up fix (crimson active, muted
  inactive, ambient shadow). Fixed invalid bg-[--accent] syntax + startsWith
  double-active bug.

### 3. Project Overview Hero Animation
expected: |
  Open any existing project.
  The overview Card fades-in-and-slides on first mount (soft, ~220ms envelope).
  With `prefers-reduced-motion: reduce` in the browser, the same Card appears with opacity-only fade (no translate).
result: [pass]
notes: |
  Substantial follow-up fixes: switched hero to opacity-only (no translate)
  at 440ms, added full-page skeleton with matching dimensions to prevent
  layout jump, wrapped each subsection in its own fade-in, removed
  per-item stagger on curation record lists, and added app/template.tsx
  route-crossfade to smooth transitions between short/tall routes.

### 4. Autosave Preserved (Phase 4)
expected: |
  On a project overview, edit the description and click "Save description".
  Status label cycles through "Unsaved changes" → "Saving..." → "Saved".
  Copy matches exactly — no regression from the Phase 4 contract.
result: [pending]

### 5. Create Project Form
expected: |
  Navigate to "New project".
  Form uses shadcn Input / Textarea / Label primitives with clear labels.
  Focus rings are crimson (Palette B accent).
  Primary CTA reads "Create project" (sentence case).
result: [pending]

### 6. Exploration Tab Crossfade
expected: |
  On a project page, click between Characters / Timeline / Relationships tabs.
  Each switch triggers a visible ~220ms opacity + slight slide crossfade (outgoing fades before incoming).
  No bounce. Icons appear next to labels (people / clock / network).
result: [pending]

### 7. Tab State Preservation
expected: |
  Type a query in the exploration search input.
  Switch to a sibling tab and return.
  The search text should still be there (Phase 6 state contract).
  Arrow keys should navigate between tabs when focused.
result: [pending]

### 8. Character Atlas + Detail Panel
expected: |
  On the Characters tab, cards render in a grid/list with motion on hover/select.
  Click a character — detail panel loads without leaving the project page.
  Selected card shows a highlighted state (data-selected border/style).
result: [pending]

### 9. Evidence Drawer (Card + Motion)
expected: |
  In the detail panel, click an evidence-count button (or an aliases/relationships affordance).
  A drawer panel appears inline as a Card (NOT a full-screen Sheet/modal).
  Content crossfades when switching which evidence collection to view.
  A back-button closes / collapses the drawer.
result: [pending]

### 10. Relationships View (RelationshipRow)
expected: |
  Open Relationships tab.
  Rows render as compact horizontal cards with source — target name and summary.
  Each row has an "N evidence" outline button at the right.
  Clicking the evidence button opens the drawer WITHOUT also selecting the row (no double-action).
  Selecting the row itself applies a left-border highlight via cardSelectVariants motion.
result: [pending]

### 11. Timeline View
expected: |
  Open Timeline tab.
  Events render cleanly using shadcn primitives + Palette B tokens.
  Spoiler boundary Select (if any) uses the shadcn Select dropdown with Palette B styling.
result: [pending]

### 12. Curation Workspace
expected: |
  Navigate to a curation/record-review surface.
  Record list + detail panel render with shadcn Card/Button/Badge primitives.
  Selection cycles cleanly between records.
  Detail editor preserves all Phase 4 editing contracts (save, cancel, status labels).
result: [pending]

### 13. Merge Dialog (Destructive Confirmation)
expected: |
  Trigger a merge on two records.
  A shadcn Dialog appears centered over the app with destructive styling.
  Copy matches UI-SPEC verbatim.
  Confirm button is styled as destructive; Cancel keeps you in the workspace with no data loss.
result: [pending]

### 14. /dev/palettes Reference Route
expected: |
  Navigate to `/dev/palettes` in the browser.
  Three palette reference sections render side-by-side (A / B / C) with swatches and token names.
  This is an internal/dev route — should be reachable but not linked from primary nav.
result: [pending]

### 15. Legacy CSS Fully Swept
expected: |
  Open devtools on any page and inspect `globals.css` in the styles panel.
  You should see ZERO hand-rolled component classes (`.shell*`, `.panel`, `.button`, `.field`, `.meta-grid`, `.status`, `.pill`, `.card-link*`, `.exploration-*`, `.curation-*`).
  Only Tailwind imports, Palette B :root tokens, Georgia override, and @layer base resets.
result: [pending]

### 16. Visual Cohesion Across Surfaces
expected: |
  Travel the app: home → new project → existing project overview → exploration → detail → drawer → relationships → curation → merge dialog.
  Nothing feels visually out of place — consistent editorial palette, serif typography, rounded radii, subtle shadows throughout.
  No surface looks "old" or pre-migration.
result: [pending]

## Summary

total: 16
passed: 3
issues: 0
pending: 13
skipped: 0
blocked: 0

## Gaps

[none yet]
