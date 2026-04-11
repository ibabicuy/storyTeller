---
phase: 03-reviewable-extraction
plan: 02
subsystem: api
tags: [ollama, extraction, ingestion, persistence, sqlalchemy, testing]
requires:
  - phase: 02-ingestion-orchestration
    provides: rerun-safe processing runs, active revision promotion, extracting-stage pipeline hook
  - phase: 03-reviewable-extraction
    provides: extraction config defaults and typed extraction envelope contracts
provides:
  - provider-backed extraction service behind a stable interface
  - revision-scoped narrative record and evidence persistence helpers
  - ingestion pipeline wiring that fails safely without promoting a bad revision
affects: [reviewable-extraction, api, ingestion, project-records, reruns]
tech-stack:
  added: []
  patterns: [provider-neutral extraction boundary, best-effort evidence alignment, revision-scoped record persistence]
key-files:
  created:
    - services/api/app/services/extraction/base.py
    - services/api/app/services/extraction/ollama_provider.py
    - services/api/app/services/extraction/service.py
    - services/api/app/services/extraction/persistence.py
    - services/api/app/repositories/narrative_records.py
    - services/api/tests/services/test_extraction_service.py
    - services/api/tests/repositories/test_narrative_records.py
  modified:
    - services/api/app/services/ingestion_pipeline.py
    - services/api/tests/services/test_ingestion_pipeline.py
key-decisions:
  - "The live Phase 03 provider is Ollama over direct HTTP, while the ingestion pipeline depends only on the extraction-service boundary."
  - "Evidence excerpt alignment is best-effort: matched citations create SourceSpan and EvidenceLink rows, unmatched citations are skipped."
  - "Extraction failures surface a safe user-facing summary and leave the previously active revision untouched."
patterns-established:
  - "Extraction output is validated into an ExtractionEnvelope before any persistence side effects occur."
  - "Narrative records and evidence are written against the new processing revision, then promoted only through complete_run."
requirements-completed: [EXTRACT-01, EXTRACT-02, EXTRACT-03]
duration: 34min
completed: 2026-04-11
---

# Phase 03: reviewable-extraction Summary

**Provider-backed extraction now writes revision-scoped narrative records and evidence into the ingestion pipeline without weakening rerun safety**

## Performance

- **Duration:** 34 min
- **Started:** 2026-04-11T13:18:00Z
- **Completed:** 2026-04-11T13:52:16Z
- **Tasks:** 1
- **Files modified:** 9

## Accomplishments
- Added a provider-neutral extraction layer with `ExtractionProvider`, live Ollama HTTP support, and typed result validation.
- Added revision-scoped persistence for `NarrativeRecord`, `SourceSpan`, and `EvidenceLink` rows with best-effort excerpt matching.
- Wired the ingestion pipeline to extract, persist, and fail safely so unsuccessful reruns never replace the last successful active revision.

## Task Commits

Each task was committed atomically:

1. **Task 1: Implement provider-backed extraction orchestration and revision-scoped persistence** - `51485fb` (test)
2. **Task 1: Implement provider-backed extraction orchestration and revision-scoped persistence** - `e1dd57f` (feat)

## Files Created/Modified
- `services/api/app/services/extraction/base.py` - Extraction provider protocol, runtime error type, and provider selection.
- `services/api/app/services/extraction/ollama_provider.py` - Live Ollama HTTP adapter returning structured extraction payloads.
- `services/api/app/services/extraction/service.py` - Config-driven extraction orchestration and typed envelope validation.
- `services/api/app/services/extraction/persistence.py` - Thin persistence entrypoint for revision-scoped extraction writes.
- `services/api/app/repositories/narrative_records.py` - Record persistence, evidence-link creation, active-revision queries, and excerpt matching.
- `services/api/app/services/ingestion_pipeline.py` - Extraction-stage pipeline wiring and safe failure handling.
- `services/api/tests/services/test_extraction_service.py` - Service-level extraction validation tests.
- `services/api/tests/repositories/test_narrative_records.py` - Persistence tests for record writes and best-effort evidence handling.
- `services/api/tests/services/test_ingestion_pipeline.py` - Pipeline tests covering extraction success, failure, and active-revision safety.

## Decisions Made
- Used the standard-library HTTP client for the Ollama provider so the live integration path did not force a new dependency in `pyproject.toml`.
- Kept excerpt alignment deterministic and lightweight by attempting exact, case-insensitive, and normalized-whitespace matching instead of introducing fuzzy search complexity in Phase 03.

## Deviations from Plan

None - plan executed exactly as written.

---

**Total deviations:** 0 auto-fixed (0 bug, 0 missing critical, 0 blocking)
**Impact on plan:** No scope creep. The work stayed inside the provider, persistence, and rerun-safety boundary for Wave 2.

## Issues Encountered
- The pre-Phase-03 worker completion test started failing because extraction is now a required pipeline stage. The test was updated to stub extraction explicitly so it continues validating pipeline behavior without depending on a live Ollama runtime.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Active-revision narrative record persistence is in place for the Phase 03 read endpoints.
- `list_active_revision_records()` already exists in the repository layer, so Wave 3 can stay focused on API serialization and endpoint wiring.

## Self-Check: PASSED

---
*Phase: 03-reviewable-extraction*
*Completed: 2026-04-11*
