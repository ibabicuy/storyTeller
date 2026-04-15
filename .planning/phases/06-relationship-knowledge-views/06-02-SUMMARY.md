---
phase: 06-relationship-knowledge-views
plan: 02
subsystem: web
tags: [nextjs, react, typescript, exploration, relationships, knowledge, navigation]

# Dependency graph
requires:
  - phase: 06-relationship-knowledge-views
    provides: relationship list endpoint, structured relationships on character detail, knowledge facts, getProjectExplorationRelationships API function
provides:
  - "Standalone Relationships tab on the exploration workspace (project-wide list grouped by source entity)"
  - "Structured relationship section on character detail with clickable entity navigation"
  - "Knowledge section on character detail with section-ordered facts and evidence"
  - "In-place cross-entity navigation with capped (20-entry) history stack and Back button"
  - "Parameterized evidence drawer reused for both character and relationship evidence contexts"
affects: [07-ui-polish, 08-graph-visualization]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Navigation history capped at 20 entries to prevent unbounded stack growth"
    - "Shared filter/spoiler state preserved across tab switches and entity navigation"
    - "Evidence drawer parameterized by title/evidence/emptyMessage for multi-context reuse"

key-files:
  created:
    - "apps/web/src/components/project/project-relationships-view.tsx"
    - "apps/web/src/components/project/project-relationship-section.tsx"
    - "apps/web/src/components/project/project-knowledge-section.tsx"
    - "apps/web/src/components/project/project-detail-back-button.tsx"
  modified:
    - "apps/web/src/components/project/project-exploration-workspace.tsx"
    - "apps/web/src/components/project/project-character-detail.tsx"

key-decisions:
  - "Navigation history stack capped at 20 entries per research pitfall #2"
  - "History cleared on tab switch — each tab owns its selection context (per UI-SPEC D-08)"
  - "Hand-rolled CSS classes (card-link, pill, muted) reused — no shadcn, no icon libraries"
  - "Back button rendered conditionally only when navigationHistoryDepth > 0"

patterns-established:
  - "Parameterized evidence drawer pattern (drawerTitle + drawerEmptyMessage + drawerEvidence state)"
  - "navigateToEntity / navigateBack callback pair propagated from workspace down to detail components"

requirements-completed: [CHAR-03, REL-01, REL-02, KNOW-01, EXP-03]

# Metrics
duration: ~40min
completed: 2026-04-15
---

# Phase 06 Plan 02: Relationship & Knowledge Frontend Summary

**Ship the Relationships tab, in-panel relationship/knowledge sections, and cross-entity navigation with back history.**

## Performance

- **Tasks:** 3 (2 auto + 1 checkpoint:human-verify)
- **Files created:** 4
- **Files modified:** 2
- **Net diff:** +368 / −19 across 6 files

## Accomplishments

- Three-tab exploration workspace: **Characters**, **Timeline**, **Relationships**
- Project-wide relationship list grouped by source entity with evidence-count badges
- Character detail surfaces:
  - Structured `ProjectRelationshipSection` with clickable target entity names (accent color) and evidence badges
  - `ProjectKnowledgeSection` rendering section-labeled facts with inline evidence excerpts
  - `ProjectDetailBackButton` visible only when navigation history is non-empty
- Cross-entity navigation: clicking a related entity swaps the detail in-place and pushes the previous entity onto a 20-entry history stack
- Evidence drawer parameterized by `drawerTitle` / `drawerEmptyMessage` / `drawerEvidence`, reused across character and relationship contexts
- Filter / search / spoiler-boundary state preserved across tab switches and entity navigation

## Task Commits

1. **Task 1** — `c5daa5f` — feat(06-02): add relationship, knowledge, and back-button components
2. **Task 2** — `01805be` — feat(06-02): wire relationship and knowledge components into workspace
3. **Task 3** — checkpoint:human-verify → user typed **"approved"** after walking through the browser verification checklist

## Files Created

- `apps/web/src/components/project/project-detail-back-button.tsx` — stateless back button with `aria-label="Go back to previous entity"`
- `apps/web/src/components/project/project-relationship-section.tsx` — `ProjectRelationshipSection` with `onEntityClick` + `onEvidenceClick` props
- `apps/web/src/components/project/project-knowledge-section.tsx` — `ProjectKnowledgeSection` rendering `ExplorationKnowledgeFact[]`
- `apps/web/src/components/project/project-relationships-view.tsx` — project-wide `ProjectRelationshipsView` tab component grouped by source entity

## Files Modified

- `apps/web/src/components/project/project-exploration-workspace.tsx`
  - Extended view union to include `"relationships"`
  - Added `navigationHistory`, `relationshipList`, `selectedRelationshipId`, `drawerEvidence/Title/EmptyMessage` state
  - Added `navigateToEntity`, `navigateBack`, `handleRelationshipEvidenceClick` helpers
  - Wired `getProjectExplorationRelationships` into the parallel fetch
  - Added third tab button; updated subtitle copy per UI-SPEC
- `apps/web/src/components/project/project-character-detail.tsx`
  - Extended props with `navigationHistoryDepth`, `onBack`, `onEntityClick`, `onRelationshipEvidenceClick`
  - Replaced plain `relatedEntities` text with `ProjectRelationshipSection`
  - Added `ProjectKnowledgeSection` below relationships
  - Conditionally rendered `ProjectDetailBackButton` when history is non-empty

## Decisions Made

- Navigation history capped at 20 to prevent unbounded memory growth from adversarial click loops (threat T-06-04)
- History cleared when switching tabs — each tab owns its own selection context (UI-SPEC D-08)
- Reused existing hand-rolled CSS primitives (`card-link`, `card-link--button`, `pill`, `muted`) — no new design tokens introduced
- Evidence count on relationship badges reflects source-character evidence (inherited from Plan 01 assumption A3); a future plan can pivot to per-relationship evidence once the backend exposes it

## Deviations from Plan

None. Plan executed as written. TypeScript compiled without errors after each task.

## Issues Encountered

- User reported empty-page state when the web UI has no project-list route. Resolved by navigating directly to the seeded demo project URL (`/projects/44094f87-...`). No code change needed for the plan scope; the missing list page is tracked separately.
- Baseline `llama3.2` extraction produced only 1 relationship on the seeded demo. Sufficient to validate UI correctness; relationship volume will improve once the `qwen2.5:32b` pull completes.

## User Setup Required

None. Demo project is auto-seeded on `docker compose up`.

## Next Phase Readiness

- All Phase 6 success criteria met; requirements CHAR-03, REL-01, REL-02, KNOW-01, EXP-03 covered
- Component architecture (parameterized drawer, navigation history) is reusable for Phase 8 graph detail panel
- Visual polish gaps (animation, cohesive typography) intentionally deferred to Phase 7

## Self-Check: PASSED

- All 4 new component files present and exporting their named components
- 2 modified files contain required renders (`ProjectRelationshipsView`, `ProjectRelationshipSection`, `ProjectKnowledgeSection`, `ProjectDetailBackButton`)
- TypeScript compiles clean (`npx tsc --noEmit`)
- User visually verified all 12 how-to-verify steps in the browser and approved

---
*Phase: 06-relationship-knowledge-views*
*Completed: 2026-04-15*
