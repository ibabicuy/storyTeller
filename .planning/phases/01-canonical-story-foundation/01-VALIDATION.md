---
phase: 01
slug: canonical-story-foundation
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-09
---

# Phase 01 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | `pytest` for backend and `Playwright` for browser flows |
| **Config file** | none — Wave 0 installs and configures test tooling |
| **Quick run command** | `pytest -q` |
| **Full suite command** | `pytest -q && npm exec playwright test` |
| **Estimated runtime** | ~30 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest -q`
- **After every plan wave:** Run `pytest -q && npm exec playwright test`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 30 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 01-01-01 | 01 | 0 | INGEST-01 | T-01-01 | Project creation rejects malformed payloads and persists only validated fields | integration | `pytest tests/api/test_projects.py -q` | ❌ W0 | ⬜ pending |
| 01-01-02 | 01 | 0 | EXTRACT-04 | T-01-02 | Evidence rows preserve source linkage and provenance fields | integration | `pytest tests/domain/test_evidence_links.py -q` | ❌ W0 | ⬜ pending |
| 01-01-03 | 01 | 0 | EXTRACT-05 | T-01-03 | Reopened project returns the same saved project and source data | e2e + integration | `pytest tests/api/test_project_reopen.py -q && npm exec playwright test tests/e2e/project-reopen.spec.ts` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/api/test_projects.py` — project creation API coverage for `INGEST-01`
- [ ] `tests/domain/test_evidence_links.py` — provenance and evidence-link coverage for `EXTRACT-04`
- [ ] `tests/api/test_project_reopen.py` — persistence/reopen API coverage for `EXTRACT-05`
- [ ] `tests/e2e/project-create.spec.ts` — browser flow for project-first creation
- [ ] `tests/e2e/project-reopen.spec.ts` — browser flow for reopening a saved project
- [ ] `tests/conftest.py` — shared backend fixtures
- [ ] `pip install pytest` and `npm install -D playwright` — framework install

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Default overview after reopen is predictable and not last-session restoration | EXTRACT-05 | UX expectation is easiest to confirm directly before richer navigation exists | Create a project, save source content, reopen the project, and confirm the app lands on the default overview route rather than restoring an in-progress transient UI state |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 30s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
