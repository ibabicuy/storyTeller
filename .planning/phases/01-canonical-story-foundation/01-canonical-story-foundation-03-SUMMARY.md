---
phase: 01-canonical-story-foundation
plan: 03
subsystem: api
tags: [backend, fastapi, sqlalchemy, uploads, autosave, reopen]
requires:
  - phase: 01-canonical-story-foundation
    provides: canonical contracts, migration, and backend verification targets
provides:
  - Persisted canonical project, source document, revision, and evidence-anchor models
  - Backend-managed single-file upload storage with normalized metadata
  - FastAPI create, upload, autosave, and reopen routes matching the Phase 1 camelCase contract
affects: [canonical-story-foundation, api, database, uploads, testing]
tech-stack:
  added: [FastAPI route handlers, SQLAlchemy repositories, local file upload storage]
  patterns: [project-first persistence, revisioned autosave, deterministic reopen overview]
key-files:
  created:
    - services/api/app/api/projects.py
    - services/api/app/main.py
    - services/api/app/services/project_overview.py
    - services/api/app/storage/uploads.py
  modified:
    - services/api/pyproject.toml
    - services/api/app/db/models.py
    - services/api/app/db/session.py
    - services/api/app/repositories/projects.py
key-decisions:
  - "Backed uploaded story files with backend-managed local storage instead of metadata-only placeholders"
  - "Kept the external API camelCase while the repository and model layers stayed idiomatic Python"
patterns-established:
  - "Project creation always writes a source document and revision row together so reopen and autosave share one canonical baseline"
  - "Project overview responses are shaped in one service layer to keep create, upload, autosave, and reopen payloads deterministic"
requirements-completed: [INGEST-01, EXTRACT-04, EXTRACT-05]
duration: 90min
completed: 2026-04-10
---

# Phase 01: Canonical Story Foundation Summary

**Backend persistence, upload storage, and reopen/autosave API behavior for the canonical project foundation**

## Performance

- **Duration:** 1h 30m
- **Completed:** 2026-04-10
- **Tasks:** 2

## Accomplishments

- Implemented the canonical SQLAlchemy persistence layer for projects, source documents, revisions, narrative records, source spans, and evidence links.
- Added backend-managed file storage for uploaded story documents with normalized filename, MIME type, byte size, stored path, provider, and checksum metadata.
- Exposed `POST /api/projects`, `POST /api/projects/upload`, `PATCH /api/projects/{projectId}`, `PATCH /api/projects/{projectId}/autosave`, and `GET /api/projects/{projectId}` against the locked camelCase contract.
- Turned the Plan 02 backend RED tests green for pasted-text create, uploaded-file create, autosave, reopen, and evidence-link validation.

## Task Commits

Each task was committed atomically:

1. **Task 1: Implement canonical persistence models and backend-managed upload storage** - `5afc1e4` (feat)
2. **Task 2: Expose create, upload, autosave, and reopen routes on the canonical API** - `aa035fc` (feat)

## Files Created/Modified

- `services/api/pyproject.toml` - Added multipart parsing support for upload handling
- `services/api/app/db/models.py` - Canonical Phase 1 SQLAlchemy models
- `services/api/app/db/session.py` - Database engine/session helpers and reset utilities
- `services/api/app/repositories/projects.py` - Project create, autosave, and reopen persistence helpers
- `services/api/app/storage/uploads.py` - Backend-managed local file upload persistence
- `services/api/app/services/project_overview.py` - Deterministic overview response shaping
- `services/api/app/api/projects.py` - Create, upload, autosave, reopen, and evidence-link endpoints
- `services/api/app/main.py` - API app wiring and startup table initialization

## Decisions Made

- Preserved a real uploaded-file path in Phase 1 by writing files to backend-managed storage immediately before source-document persistence.
- Centralized overview payload shaping so every create/reopen path returns the same stable contract.

## Issues Encountered

- Local execution was blocked initially because the machine only had Python `3.9.6` while the backend now requires `>=3.11`.
- Unblocked the runtime by installing Homebrew `python@3.12` and `uv`, rebuilding `services/api/.venv`, and reinstalling backend dependencies there.
- The new backend endpoint handling needed one follow-up fix so malformed JSON create payloads return FastAPI `422` validation responses instead of surfacing a raw Pydantic exception.

## Verification

- `services/api/.venv/bin/python -m pytest services/api/tests/api/test_projects.py services/api/tests/api/test_project_reopen.py services/api/tests/domain/test_evidence_links.py -q`

## Next Phase Readiness

- Ready for Plan `01-04`, which can consume the working backend project contract from the web create flow.
- Ready for Plan `01-05`, which can wire autosave and reopen UX against the now-stable backend endpoints.

---
*Phase: 01-canonical-story-foundation*
*Completed: 2026-04-10*
