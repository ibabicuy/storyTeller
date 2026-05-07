---
phase: 10-arc-data-foundation
plan: "02"
subsystem: api-db
tags: [migration, sqlalchemy, alembic, story-arc, narrative-record]
dependency_graph:
  requires: [10-01]
  provides: [story_arc table, story_arc_event join table, narrative_record.chronological_order]
  affects: [10-03]
tech_stack:
  added: []
  patterns:
    - SQLAlchemy 2.0 Mapped/mapped_column declarative pattern
    - Alembic explicit op.create_table / op.add_column (no autogenerate)
    - Composite PK join table without surrogate key
    - TDD RED/GREEN cycle for model importability
key_files:
  created:
    - services/api/alembic/versions/0003_arc_data_foundation.py
    - services/api/tests/services/test_arc_extraction.py
  modified:
    - services/api/app/db/models.py
decisions:
  - "chronological_order uses Integer (not Numeric) — sufficient for Phase 13 WHERE clause; alter to Numeric if fractional insertion needed in Phase 11"
  - "story_arc_event.event_id FK targets narrative_record.id — no story_event table exists in this codebase"
  - "down_revision = 0002_story_indexing — correct chain head; prevents multiple heads detected error"
metrics:
  duration_minutes: 12
  completed_date: "2026-05-07"
  tasks_completed: 2
  files_changed: 3
---

# Phase 10 Plan 02: Arc Data Foundation Schema Summary

Alembic migration and SQLAlchemy ORM classes for arc data schema — migration 0003_arc_data_foundation adds story_arc + story_arc_event tables and chronological_order column to narrative_record, with StoryArc and StoryArcEvent importable from app.db.models.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Write Alembic migration 0003_arc_data_foundation | 6928b0a | services/api/alembic/versions/0003_arc_data_foundation.py |
| 2 (RED) | Add failing test stubs | a04e3ce | services/api/tests/services/test_arc_extraction.py |
| 2 (GREEN) | Add StoryArc, StoryArcEvent models and chronological_order | 6fa69a7 | services/api/app/db/models.py |

## What Was Built

**Migration 0003_arc_data_foundation:**
- `down_revision = "0002_story_indexing"` — correct chain head, prevents multiple-heads error
- Adds `chronological_order INTEGER NULL` + index to `narrative_record`
- Creates `story_arc` table with UUID PK, project FK (CASCADE), name/description/origin columns, and `ck_story_arc_origin` CHECK constraint enforcing `'extracted' | 'manual'`
- Creates `story_arc_event` join table with composite PK `(arc_id, event_id)`, FK to `story_arc.id` and `narrative_record.id` (both CASCADE)

**Model changes in app/db/models.py:**
- `NarrativeRecord.chronological_order: Mapped[int | None]` — nullable Integer column
- `Project.story_arcs` — `cascade="all, delete-orphan"` relationship back-populating `StoryArc.project`
- `StoryArc(Base, TimestampMixin)` — full declarative class with `ck_story_arc_origin` in `__table_args__`
- `StoryArcEvent(Base)` — join table class; `event_id` FK references `narrative_record.id` (not any `story_event` table)

**Test file (test_arc_extraction.py):**
- 5 active tests covering importability, column presence, CheckConstraint, and FK target — all pass
- 7 integration stubs marked `@pytest.mark.skip` with reason pointing to Plan 03

## Verification Results

```
down_revision = "0002_story_indexing"          # correct chain head
from app.db.models import StoryArc, StoryArcEvent  # imports OK
class StoryArc / class StoryArcEvent           # 2 matches
chronological_order                            # 1 match in NarrativeRecord
5 passed, 7 skipped                            # test collection clean
```

## Deviations from Plan

**1. [Rule 2 - Missing Critical Functionality] Created test_arc_extraction.py**
- Found during: Task 2 (TDD RED phase)
- Issue: Plan specified `tdd="true"` and acceptance criteria required `pytest tests/services/test_arc_extraction.py -x` to pass, but the file didn't exist (Plan 01 runs in parallel and had not yet delivered stubs)
- Fix: Created the test stub file with 5 active importability tests (RED→GREEN cycle) and 7 skipped integration stubs scoped to Plan 03
- Files modified: services/api/tests/services/test_arc_extraction.py
- Commit: a04e3ce

## Known Stubs

None — model classes are fully implemented. The 7 skipped tests in test_arc_extraction.py are intentional placeholders for Plan 03 arc extraction service logic, not stubs blocking this plan's goal.

## Threat Flags

None — no new network endpoints, auth paths, or file access patterns introduced. Schema DDL only. The `ck_story_arc_origin` CHECK constraint (T-10-02-01 mitigation) is implemented in both migration and ORM `__table_args__`.

## Self-Check: PASSED

- [x] services/api/alembic/versions/0003_arc_data_foundation.py — exists
- [x] services/api/app/db/models.py — modified with StoryArc, StoryArcEvent, chronological_order
- [x] services/api/tests/services/test_arc_extraction.py — exists, 5 pass / 7 skip
- [x] Commit 6928b0a — migration
- [x] Commit a04e3ce — RED test stubs
- [x] Commit 6fa69a7 — GREEN model implementation
