---
phase: 13-conversation-backend
plan: "02"
subsystem: database
tags: [sqlalchemy, alembic, postgresql, orm, conversation, migrations]

# Dependency graph
requires:
  - phase: 13-01
    provides: test stubs for conversation models, repositories, and API (xfail markers)
  - phase: 10-arc-extraction
    provides: StoryArcEvent and StoryArc ORM models — structural reference for new models
  - phase: 04-manual-curation
    provides: CuratedRecord ORM model — FK target for conversation_session.character_record_id
provides:
  - ConversationSession ORM model (tablename conversation_session) with TimestampMixin
  - ConversationMessage ORM model (tablename conversation_message, append-only)
  - Alembic migration 0004_conversation_tables creating both tables
  - Project.conversation_sessions relationship with cascade all delete-orphan
affects:
  - 13-03-PLAN.md (repository layer depends on these models)
  - 13-04-PLAN.md (retrieval service depends on ConversationSession.character_record_id and chronological_boundary)
  - 13-05-PLAN.md (API router depends on these models for schema definitions)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "ConversationMessage without TimestampMixin (append-only, only created_at, no updated_at)"
    - "character_record_id FK points to curated_record.id (not narrative_record.id) — resolved in RESEARCH.md Open Question 1"
    - "chronological_boundary as Integer NOT NULL on session (not per-message) per D-04"

key-files:
  created:
    - services/api/alembic/versions/0004_conversation_tables.py
    - services/api/tests/test_conversation_models.py
  modified:
    - services/api/app/db/models.py

key-decisions:
  - "character_record_id FK references curated_record.id (not narrative_record.id) — Phase 14 UI navigates by curated_record IDs per character detail pages"
  - "ConversationMessage is append-only (no TimestampMixin, only created_at) — messages are never updated, only inserted"
  - "chronological_boundary stored on ConversationSession (Integer NOT NULL), not per-message, implementing D-04 lock-at-creation"

patterns-established:
  - "Pattern: Append-only models omit TimestampMixin and declare created_at directly as Mapped[datetime]"
  - "Pattern: Conversation FK to curated_record.id for character sessions (not narrative_record.id)"

requirements-completed:
  - CONV-04
  - CONV-07
  - CONV-08

# Metrics
duration: 8min
completed: 2026-05-26
---

# Phase 13 Plan 02: Conversation Database Schema Summary

**ConversationSession + ConversationMessage ORM models and Alembic migration 0004_conversation_tables with FK to curated_record.id, chronological_boundary NOT NULL, and CheckConstraint on message role**

## Performance

- **Duration:** 8 min
- **Started:** 2026-05-26T14:25:00Z
- **Completed:** 2026-05-26T14:30:00Z
- **Tasks:** 2 (Task 1 via TDD RED+GREEN; Task 2 standard)
- **Files modified:** 3

## Accomplishments

- Added ConversationSession ORM model with correct FK (curated_record.id), Integer NOT NULL chronological_boundary, and cascade relationships to ConversationMessage and Project
- Added ConversationMessage ORM model as append-only (created_at only, no updated_at) with CheckConstraint enforcing role in ('user', 'assistant')
- Created Alembic migration 0004_conversation_tables with correct parent-before-child table creation order, indexes, and reversible downgrade
- All 10 new model unit tests pass; 92 total tests pass (82 passed, 5 skipped, 2 xfailed) with no regressions

## Task Commits

Each task was committed atomically:

1. **Task 1 RED: Failing ORM model tests** - `0460131` (test)
2. **Task 1 GREEN: ConversationSession + ConversationMessage models** - `cc13127` (feat)
3. **Task 2: Alembic migration 0004_conversation_tables** - `b34f874` (feat)

_Note: TDD task has RED commit followed by GREEN commit_

## Files Created/Modified

- `services/api/app/db/models.py` - Added ConversationSession, ConversationMessage classes and Project.conversation_sessions relationship
- `services/api/alembic/versions/0004_conversation_tables.py` - Migration creating conversation_session and conversation_message tables with FKs, indexes, constraints
- `services/api/tests/test_conversation_models.py` - 10 unit tests verifying model import, tablenames, columns, FK target, constraints, and relationships

## Decisions Made

- Used `curated_record.id` as the FK target for `character_record_id` rather than `narrative_record.id` — Phase 14 UI uses curated_record IDs in character detail page URLs, and curated records carry the canonical_name and summary needed for persona prompt construction
- ConversationMessage omits TimestampMixin (no `updated_at`) because messages are append-only and never updated; `created_at` is declared directly as `Mapped[datetime]`
- `chronological_boundary` is `Integer, nullable=False` on ConversationSession per D-04: boundary is locked at session creation and never changes

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

- Alembic script introspection command in the plan spec assumes running from project root where `services/api/alembic` is a valid relative path (per `script_location` in alembic.ini). Running from within `services/api/` fails with path resolution error. Used worktree root as cwd for verification command.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- ConversationSession and ConversationMessage are fully importable from `app.db.models` — repository layer (13-03) can import and use them directly
- Migration 0004_conversation_tables is in the revision chain — applying it via `alembic upgrade head` will create both tables in PostgreSQL
- Threat T-13-02-03 mitigated: CheckConstraint on role enforced at DB level
- Threat T-13-02-01 partial: FK to curated_record.id prevents non-curated-record IDs; record_type == 'character' validation planned in 13-05 repository layer
- Existing xfail test `test_session_boundary_stored` remains xfail/skip (repository module not yet implemented — 13-03 delivers it)

---
*Phase: 13-conversation-backend*
*Completed: 2026-05-26*
