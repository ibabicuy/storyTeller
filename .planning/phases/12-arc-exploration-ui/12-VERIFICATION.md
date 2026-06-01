---
phase: 12
phase_name: arc-exploration-ui
project: storyTeller
verified: "2026-05-18"
result: PASS
---

# Phase 12 Verification: Arc Exploration UI

## Requirements Coverage

| Requirement | Status | Evidence |
|-------------|--------|----------|
| ARC-02 (Arc browsing UI) | PASS | ProjectArcsView lists arcs, ProjectArcCard shows detail + events, ProjectArcEventPicker for add/remove |
| ARC-07 (Timeline order toggle) | PASS | ProjectTimelineView has Narrative/Chronological segmented toggle, sorts by chronologicalOrder |

## Success Criteria

| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Arcs tab lists all arcs with member events | PASS | 5th Arcs tab in workspace, ProjectArcsView fetches via listArcs, ProjectArcCard shows events list |
| 2 | Selecting arc shows events, distinguishes extracted vs manual | PASS | ArcCard shows origin badge ("extracted"/"manual"), event list per arc |
| 3 | Timeline toggle switches narrative ↔ chronological order | PASS | Segmented toggle in ProjectTimelineView, sorts by narrativeOrder or chronologicalOrder, null-sort-to-bottom |
| 4 | User can create/rename/delete arcs and add/remove events | PASS | createArc, updateArc, deleteArc in ProjectArcsView; addEventToArc in EventPicker; removeEventFromArc via card callbacks |

## Build & Test

| Check | Result |
|-------|--------|
| `pnpm build` | PASS (compiled in 1586ms) |
| `pytest tests/ -x -q` | PASS (82 tests in 1.47s) |
| grid-cols-5 (no overflow) | PASS (1 match, grid-cols-4 = 0) |
| eventArcMap wired to timeline | PASS (useMemo + prop) |

## Plans Completed

| Plan | Wave | Description | Status |
|------|------|-------------|--------|
| 12-01 | 0 | TDD test stubs for chronologicalOrder | PASS |
| 12-02 | 1 | Backend schema + frontend contracts | PASS |
| 12-03 | 2 | Arc CRUD components | PASS |
| 12-04 | 2 | Timeline order toggle + arc badges | PASS |
| 12-05 | 3 | Workspace wiring (5th tab) | PASS |

## Files Modified/Created

### Created (Phase 12)
- `apps/web/src/components/project/project-arcs-view.tsx`
- `apps/web/src/components/project/project-arc-card.tsx`
- `apps/web/src/components/project/project-arc-event-picker.tsx`

### Modified (Phase 12)
- `services/api/app/repositories/project_curation.py` — chronologicalOrder in CuratedRecordView
- `services/api/app/repositories/project_exploration.py` — chronologicalOrder in timeline query
- `services/api/app/schemas/projects.py` — chronologicalOrder in response schema
- `apps/web/src/lib/api/contracts.ts` — ArcResponse, ArcListItemResponse, ArcEventResponse types
- `apps/web/src/lib/api/projects.ts` — 7 arc API client functions
- `apps/web/src/components/project/project-timeline-view.tsx` — order toggle + arc badges
- `apps/web/src/components/project/project-exploration-workspace.tsx` — 5th Arcs tab wiring

## Verdict

**PASS** — All requirements met, all success criteria satisfied, build green, tests green.
