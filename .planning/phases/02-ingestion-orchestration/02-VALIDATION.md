---
phase: 02
slug: ingestion-orchestration
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-10
---

# Phase 02 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | `pytest` for backend flows and `Playwright` for browser status/rerun flows |
| **Config file** | existing backend pytest setup plus existing `apps/web/playwright.config.ts` |
| **Quick run command** | `services/api/.venv/bin/python -m pytest -q` |
| **Full suite command** | `services/api/.venv/bin/python -m pytest -q && pnpm --filter @storyteller/web exec playwright test` |
| **Estimated runtime** | ~45 seconds |

---

## Sampling Rate

- **After every task commit:** Run `services/api/.venv/bin/python -m pytest -q`
- **After every plan wave:** Run `services/api/.venv/bin/python -m pytest -q && pnpm --filter @storyteller/web exec playwright test`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 45 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 02-01-01 | 01 | 1 | INGEST-03 | T-02-01 | Durable processing runs and rerun-safe activation semantics are locked before worker execution begins | integration | `services/api/.venv/bin/python -m pytest services/api/tests/api/test_ingestion_submission.py services/api/tests/api/test_processing_status.py services/api/tests/api/test_processing_reruns.py -q` | ❌ W0 | ⬜ pending |
| 02-02-01 | 02 | 2 | INGEST-02 | T-02-05 | Every supported source format enters one adapter-based normalization pipeline and worker stage order stays durable | integration | `services/api/.venv/bin/python -m pytest services/api/tests/services/test_ingestion_pipeline.py services/api/tests/api/test_processing_status.py services/api/tests/api/test_processing_reruns.py -q` | ❌ W0 | ⬜ pending |
| 02-03-01 | 03 | 3 | INGEST-03, INGEST-04 | T-02-09 | Browser polling and rerun UX reflect canonical run state without duplicate projects or premature output replacement | e2e + integration | `services/api/.venv/bin/python -m pytest services/api/tests/api/test_ingestion_submission.py services/api/tests/api/test_processing_status.py services/api/tests/api/test_processing_reruns.py -q && pnpm --filter @storyteller/web exec playwright test apps/web/tests/e2e/project-processing-status.spec.ts apps/web/tests/e2e/project-rerun.spec.ts` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `services/api/tests/api/test_ingestion_submission.py` — initial submission and enqueue contract coverage
- [ ] `services/api/tests/api/test_processing_status.py` — discrete stage and safe-summary status coverage
- [ ] `services/api/tests/api/test_processing_reruns.py` — rerun history and last-success preservation coverage
- [ ] `services/api/tests/services/test_ingestion_pipeline.py` — adapter routing and worker stage progression coverage
- [ ] `apps/web/tests/e2e/project-processing-status.spec.ts` — browser polling coverage on the project overview route
- [ ] `apps/web/tests/e2e/project-rerun.spec.ts` — browser rerun coverage on the existing project route
- [ ] Existing `pytest` and `Playwright` infrastructure reused from Phase 1

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Best-effort normalization quality for representative PDF, DOCX, and EPUB fixtures | INGEST-02 | Parser correctness across real documents is easier to judge qualitatively than through only synthetic automated fixtures | Run one sample file of each supported format through the project flow, inspect the resulting processing status, and verify the normalized text is plausible rather than empty or catastrophically malformed |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 45s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
