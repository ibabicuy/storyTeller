---
phase: 03
slug: reviewable-extraction
status: draft
nyquist_compliant: true
wave_0_complete: false
created: 2026-04-11
---

# Phase 03 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | `pytest` for backend extraction, persistence, and API contracts |
| **Config file** | `services/api/pyproject.toml` |
| **Quick run command** | `cd services/api && .venv/bin/python -m pytest -q` |
| **Full suite command** | `cd services/api && .venv/bin/python -m pytest -q` |
| **Estimated runtime** | ~40 seconds |

---

## Sampling Rate

- **After every task commit:** Run `cd services/api && .venv/bin/python -m pytest -q`
- **After every plan wave:** Run `cd services/api && .venv/bin/python -m pytest -q`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 40 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 03-01-01 | 01 | 1 | EXTRACT-01, EXTRACT-02, EXTRACT-03 | T-03-01 | Provider config, extraction result schemas, and active-revision response contracts reject malformed or unsafe inputs before pipeline writes occur | integration | `cd services/api && .venv/bin/python -m pytest tests/services/test_extraction_config.py tests/services/test_extraction_parser.py tests/api/test_project_record_lists.py -q` | ❌ W0 | ⬜ pending |
| 03-02-01 | 02 | 2 | EXTRACT-01, EXTRACT-02, EXTRACT-03 | T-03-02 | Extraction-stage execution persists reviewable records plus best-effort evidence and fails safely without replacing the last successful revision | integration | `cd services/api && .venv/bin/python -m pytest tests/services/test_ingestion_pipeline.py tests/services/test_extraction_service.py tests/repositories/test_narrative_records.py -q` | ❌ W0 | ⬜ pending |
| 03-03-01 | 03 | 3 | EXTRACT-01, EXTRACT-02, EXTRACT-03 | T-03-03 | Reviewable list endpoints expose only active-revision records in camelCase shapes suitable for later curation and UI consumers | integration | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_record_lists.py tests/api/test_processing_reruns.py -q` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `services/api/tests/services/test_extraction_config.py` — provider config loading, default Ollama config, and paid-provider guard coverage
- [ ] `services/api/tests/services/test_extraction_parser.py` — structured extraction envelope validation and best-effort evidence normalization coverage
- [ ] `services/api/tests/services/test_extraction_service.py` — provider invocation, revision-scoped persistence, and extracting-stage failure handling
- [ ] `services/api/tests/repositories/test_narrative_records.py` — active-revision filtering and evidence-count repository coverage
- [ ] `services/api/tests/api/test_project_record_lists.py` — `/characters`, `/events`, and `/locations` list endpoint coverage
- [ ] Existing `pytest` infrastructure reused from Phases 1 and 2

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Local Ollama extraction quality produces plausibly grounded records and citations for a representative story sample | EXTRACT-01, EXTRACT-02, EXTRACT-03 | Model quality and citation usefulness are better judged on a real document than only through fixtures | Configure a local Ollama model with the Phase 3 CLI, ingest one representative story sample, call the new record list endpoints, and confirm the returned characters/events/locations are non-empty, reasonably named, and backed by plausible evidence excerpts |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 40s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
