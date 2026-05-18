---
phase: 12-arc-exploration-ui
plan: 03
subsystem: ui
tags: [react, framer-motion, arc-crud, combobox, inline-edit, accessibility]

# Dependency graph
requires:
  - phase: 12-arc-exploration-ui
    plan: 02
    provides: Arc TypeScript contracts (ArcListItemResponse, ArcResponse, ArcEventResponse) and 7 arc API client functions
provides:
  - ProjectArcsView shell component with arc list state, create form, and card list
  - ProjectArcCard with inline rename, inline delete confirmation, and expanded event list
  - ProjectArcEventPicker searchable combobox for adding events to arcs
affects: [12-04, 12-05]

# Tech tracking
tech-stack:
  added: []
  patterns: [inline-crud-card-pattern, combobox-event-picker-pattern, lazy-detail-fetch-on-expand]

key-files:
  created:
    - apps/web/src/components/project/project-arcs-view.tsx
    - apps/web/src/components/project/project-arc-card.tsx
    - apps/web/src/components/project/project-arc-event-picker.tsx
  modified: []

key-decisions:
  - "Lazy-load arc details on expand using arcDetails Map state -- avoids fetching all arc events upfront"
  - "Event picker mounted inline below expanded card rather than as a modal or overlay -- matches D-08 inline interaction language"
  - "Card mode state machine (viewing/renaming/confirming-delete) per arc card -- isolates mode per card instance"

patterns-established:
  - "Inline CRUD card pattern: CardMode union type drives header layout switching between view/rename/delete-confirm states"
  - "Combobox event picker: plain React implementation with useRef outside-click + role=combobox/listbox ARIA, no cmdk dependency"
  - "Lazy detail fetch on expand: parent stores Map<arcId, ArcResponse>, fetches on first expand, caches for subsequent toggles"

requirements-completed: [ARC-02]

# Metrics
duration: 3min
completed: 2026-05-18
---

# Phase 12 Plan 03: Arc CRUD UI Components Summary

**Three-file arc component tree with inline create/rename/delete, collapsible event lists, and searchable event picker using RecordCombobox pattern**

## Performance

- **Duration:** 3 min
- **Started:** 2026-05-18T09:16:24Z
- **Completed:** 2026-05-18T09:19:22Z
- **Tasks:** 2
- **Files created:** 3

## Accomplishments
- Created ProjectArcsView shell with arc list state management, inline create form (per D-05), empty state with Layers icon, and ScrollArea-wrapped animated card list
- Created ProjectArcCard with three-mode state machine (viewing/renaming/confirming-delete), origin badge (auto/manual), event count, expand/collapse with lazy detail fetch, and event remove buttons
- Created ProjectArcEventPicker replicating RecordCombobox pattern with role=combobox/listbox ARIA, outside-click and Escape detection, member-event visual marking, and 409 conflict inline error handling

## Task Commits

Each task was committed atomically:

1. **Task 1: Create ProjectArcsView and ProjectArcCard components** - `0a3b887` (feat)
2. **Task 2: Create ProjectArcEventPicker component** - `622fee8` (feat)

## Files Created/Modified
- `apps/web/src/components/project/project-arcs-view.tsx` - Arc list shell with create form, expand state, lazy detail loading, error handling
- `apps/web/src/components/project/project-arc-card.tsx` - Collapsible arc card with inline rename (Pencil icon), inline delete confirm, expanded event list with X remove buttons
- `apps/web/src/components/project/project-arc-event-picker.tsx` - Searchable event picker with outside-click close, Escape key, member marking, addEventToArc integration

## Decisions Made
- Lazy-load arc details on expand using a Map state rather than fetching all arc event lists upfront -- reduces initial API calls for large arc lists
- Mounted event picker inline below the expanded card rather than as a modal -- consistent with Phase 7 inline interaction language and D-08
- Used CardMode union type state machine per card instance -- clean separation of rename/delete modes without cross-card interference

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All three arc UI components ready for Plan 04 (workspace tab integration) to wire into the exploration workspace
- Components export clean props interfaces for integration: ProjectArcsView takes projectId + allProjectEvents
- Plan 05 (timeline toggle) can proceed independently

---
*Phase: 12-arc-exploration-ui*
*Completed: 2026-05-18*
