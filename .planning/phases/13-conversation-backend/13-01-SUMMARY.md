---
phase: 13-conversation-backend
plan: "01"
subsystem: testing
tags: [pytest, tdd, conversations, retrieval, boundary-enforcement, hybrid-search]

# Dependency graph
requires:
  - phase: 09-story-indexing-with-llamaindex
    provides: retrieval infrastructure (LlamaIndex, PGVectorStore, ChunkResult pattern)
  - phase: 11-arc-crud-api
    provides: CRUD router pattern (arcs.py) for conversations router to mirror
provides:
  - Seven xfail/skip test stubs covering all Phase 13 requirements (RED baseline)
  - test_conversations.py: CONV-07 session persistence, CONV-08 list sessions
  - test_conversations.py (repositories): CONV-04 chronological boundary stored
  - test_conversation_retrieval.py: CONV-05 boundary filtering, RETR-01 hybrid recall, RETR-02 canary exclusion
  - test_conversation_prompt.py: CONV-06 graceful ignorance phrase
affects: [13-02-PLAN, 13-03-PLAN, 13-04-PLAN, 13-05-PLAN]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - xfail with strict=True for stubs targeting non-existent routes/modules
    - pytest.skip inside try/except ImportError for stubs targeting non-existent Python modules
    - Import guarding inside test function body (not module-level) for graceful missing-module handling

key-files:
  created:
    - services/api/tests/api/test_conversations.py
    - services/api/tests/repositories/test_conversations.py
    - services/api/tests/services/test_conversation_retrieval.py
    - services/api/tests/services/test_conversation_prompt.py
  modified: []

key-decisions:
  - "API stubs use xfail(strict=True) because the FastAPI app loads without the conversations router — the test runs but the assertions fail"
  - "Repository and service stubs use pytest.skip via try/except ImportError because the Python modules do not exist yet"
  - "test_conversation_retrieval.py stubs verify function signature (use_hybrid parameter) for RETR-01 in addition to behavior, making the contract explicit"

patterns-established:
  - "TDD RED pattern: import guarding with pytest.skip for service/repository stubs; xfail for API stubs where the app loads but the route is absent"

requirements-completed:
  - CONV-04
  - CONV-05
  - CONV-06
  - CONV-07
  - CONV-08
  - RETR-01
  - RETR-02

# Metrics
duration: 4min
completed: "2026-05-26"
---

# Phase 13 Plan 01: Conversation Backend RED Baseline Summary

**Seven xfail/skip test stubs establish the RED TDD baseline for all Phase 13 requirements: session CRUD, chronological boundary enforcement, hybrid retrieval, and graceful ignorance prompt behavior**

## Performance

- **Duration:** 4 min
- **Started:** 2026-05-26T14:19:57Z
- **Completed:** 2026-05-26T14:23:30Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments

- Created four test files covering all seven Phase 13 requirements as failing stubs
- API-level stubs (CONV-07, CONV-08) use `xfail(strict=True)` — the FastAPI app loads but the `/conversations` routes don't exist yet
- Service/repository stubs (CONV-04, CONV-05, CONV-06, RETR-01, RETR-02) skip gracefully via `try/except ImportError` since the modules don't exist yet
- All stubs import guard inside function body (not module-level) to prevent collection errors

## Task Commits

Each task was committed atomically:

1. **Task 1: Write failing stubs for CONV-04, CONV-07, CONV-08** - `64040d8` (test)
2. **Task 2: Write failing stubs for CONV-05, CONV-06, RETR-01, RETR-02** - `aeadc06` (test)

## Files Created/Modified

- `services/api/tests/api/test_conversations.py` — xfail stubs for CONV-07 (session persisted after message) and CONV-08 (list sessions for project)
- `services/api/tests/repositories/test_conversations.py` — skip stub for CONV-04 (chronological boundary stored at session creation)
- `services/api/tests/services/test_conversation_retrieval.py` — skip stubs for CONV-05 (boundary filters context), RETR-01 (hybrid recall), RETR-02 (canary event excluded)
- `services/api/tests/services/test_conversation_prompt.py` — skip stub for CONV-06 (graceful ignorance phrase when no context)

## Decisions Made

- API stubs use `xfail(strict=True)` (not skip) because the FastAPI app imports cleanly — the conversations router simply doesn't exist yet, so the test runs and hits a 404/connection error. This gives a more meaningful RED signal.
- Repository and service stubs use `pytest.skip` inside `try/except ImportError` since the Python modules (`app.repositories.conversations`, `app.services.conversation.*`) don't exist yet and would cause collection errors otherwise.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- RED baseline is established: all seven requirements have failing stubs
- Plan 02 (DB schema + repository layer) can now begin implementing CONV-04 (create_session with boundary) and turn the repository stub GREEN
- Plans 03-05 will progressively turn remaining stubs GREEN as the conversation API, retrieval, and prompt layers are built

---
*Phase: 13-conversation-backend*
*Completed: 2026-05-26*
