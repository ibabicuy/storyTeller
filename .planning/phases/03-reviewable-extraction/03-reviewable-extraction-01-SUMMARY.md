---
phase: 03-reviewable-extraction
plan: 01
subsystem: api
tags: [pydantic, extraction, contracts, ollama, testing]
requires:
  - phase: 02-ingestion-orchestration
    provides: rerun-safe processing runs, active revision visibility, extracting-stage pipeline slot
provides:
  - extraction provider config contract with paid-provider guardrails
  - typed narrative extraction envelope for characters, events, locations, and organizations
  - camelCase reviewable record list item response contract
affects: [reviewable-extraction, api, ingestion, project-records]
tech-stack:
  added: []
  patterns: [json-backed extraction config, typed extraction envelope, camelCase response schema contracts]
key-files:
  created:
    - services/api/app/services/extraction/config.py
    - services/api/app/services/extraction/types.py
    - services/api/tests/services/test_extraction_config.py
    - services/api/tests/services/test_extraction_parser.py
    - services/api/tests/api/test_project_record_lists.py
  modified:
    - services/api/app/schemas/projects.py
key-decisions:
  - "Default extraction config falls back to local Ollama values when no JSON config file is present."
  - "Paid providers are rejected unless allowPaidProvider is explicitly enabled in config."
  - "Reviewable record list payloads use one shared camelCase item schema keyed by recordType."
patterns-established:
  - "Extraction configuration is validated at load time before any provider call can happen."
  - "Narrative extraction payloads are typed as a discriminated union before pipeline persistence exists."
requirements-completed: [EXTRACT-01, EXTRACT-02, EXTRACT-03]
duration: 15min
completed: 2026-04-11
---

# Phase 03: reviewable-extraction Summary

**Extraction config guardrails, typed narrative-record envelopes, and camelCase review contracts landed before pipeline wiring**

## Performance

- **Duration:** 15 min
- **Started:** 2026-04-11T11:50:00Z
- **Completed:** 2026-04-11T12:05:15Z
- **Tasks:** 1
- **Files modified:** 6

## Accomplishments
- Added failing-first contract coverage for extraction config defaults, paid-provider opt-in, typed envelope validation, and reviewable list payload shape.
- Introduced a JSON-backed `ExtractionConfig` loader with local Ollama defaults and explicit paid-provider guardrails.
- Added discriminated extraction record models plus a shared `NarrativeRecordListItemResponse` schema for downstream list endpoints.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add RED-to-GREEN contract coverage for extraction config, typed envelopes, and reviewable list responses** - `14a6b13` (test)
2. **Task 1: Add RED-to-GREEN contract coverage for extraction config, typed envelopes, and reviewable list responses** - `dbf800f` (feat)

## Files Created/Modified
- `services/api/app/services/extraction/config.py` - JSON-backed extraction config with Ollama defaults and paid-provider validation.
- `services/api/app/services/extraction/types.py` - Typed extraction envelope and supported narrative record variants.
- `services/api/app/schemas/projects.py` - Shared camelCase list item schema for reviewable narrative records.
- `services/api/tests/services/test_extraction_config.py` - Contract tests for default config and paid-provider guardrails.
- `services/api/tests/services/test_extraction_parser.py` - Contract tests for supported extraction record kinds and evidence validation.
- `services/api/tests/api/test_project_record_lists.py` - Contract test for future reviewable list payload serialization.

## Decisions Made
- Used the service-local `.data/extraction-config.json` path as the default config lookup location while keeping explicit path injection available for tests and future CLI wiring.
- Kept Phase 01 focused on contract types only; endpoint behavior remains for later plans that wire persistence and API handlers.

## Deviations from Plan

None - plan executed exactly as written.

---

**Total deviations:** 0 auto-fixed (0 bug, 0 missing critical, 0 blocking)
**Impact on plan:** No scope creep. The implementation stayed inside the contract boundary required for downstream extraction and API work.

## Issues Encountered
- The RED step initially failed during test collection because the extraction package and record-list schema did not exist yet; implementation resolved that cleanly.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Wave 2 can now implement provider-backed extraction orchestration against stable config and typed record contracts.
- `NarrativeRecordListItemResponse` is ready for reuse when active-revision list endpoints are added in the API layer.

## Self-Check: PASSED

---
*Phase: 03-reviewable-extraction*
*Completed: 2026-04-11*
