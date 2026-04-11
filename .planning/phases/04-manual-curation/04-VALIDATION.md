---
phase: 4
slug: manual-curation
status: draft
nyquist_compliant: true
wave_0_complete: true
created: 2026-04-11
---

# Phase 4 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.x + Playwright |
| **Config file** | `services/api/pyproject.toml`, `apps/web/playwright.config.ts` |
| **Quick run command** | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_curation_lists.py tests/api/test_project_curation_mutations.py tests/repositories/test_project_curation.py -q` |
| **Full suite command** | `cd services/api && .venv/bin/python -m pytest -q && pnpm --filter @storyteller/web test` |
| **Estimated runtime** | ~90 seconds |

---

## Sampling Rate

- **After every task commit:** Run the task-scoped pytest command in the plan’s `<verify>` block
- **After every plan wave:** Run the relevant backend suite plus the targeted Playwright flow once the UI plan lands
- **Before `/gsd-verify-work`:** Backend curation tests green and at least one end-to-end browser curation flow green
- **Max feedback latency:** 90 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 04-01-01 | 01 | 1 | CURATE-01, CURATE-02, CURATE-05 | T-04-01 / T-04-02 | Canonical curation read path does not destroy extracted provenance and preserves project reopen behavior | unit/api | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_curation_lists.py tests/repositories/test_project_curation.py -q` | ❌ W0 | ⬜ pending |
| 04-02-01 | 02 | 2 | CURATE-01, CURATE-02, CURATE-05 | T-04-03 | Character/event edits persist as canonical values through mutation APIs | unit/api | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_curation_mutations.py tests/services/test_project_curation.py -q` | ❌ W0 | ⬜ pending |
| 04-03-01 | 03 | 3 | CURATE-03, CURATE-04 | T-04-04 / T-04-05 | Merge lineage and relationship corrections are explicit, evidence-backed, and reversible at the audit level | unit/api | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_curation_merge.py tests/api/test_project_curation_relationships.py -q` | ❌ W0 | ⬜ pending |
| 04-04-01 | 04 | 4 | CURATE-01, CURATE-02, CURATE-03, CURATE-04, CURATE-05 | T-04-06 | Users can perform core curation actions from the browser without losing evidence context | e2e | `pnpm --filter @storyteller/web test -- project-curation.spec.ts` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `services/api/tests/repositories/test_project_curation.py` — canonical-layer repository coverage
- [ ] `services/api/tests/api/test_project_curation_lists.py` — list/detail curation read contracts
- [ ] `services/api/tests/api/test_project_curation_mutations.py` — character/event mutation contracts
- [ ] `services/api/tests/api/test_project_curation_merge.py` — duplicate character merge coverage
- [ ] `services/api/tests/api/test_project_curation_relationships.py` — relationship edit/remove coverage
- [ ] `services/api/tests/services/test_project_curation.py` — service-layer canonical precedence and reopen behavior
- [ ] `apps/web/tests/project-curation.spec.ts` — browser happy path for edit, merge, and relationship correction

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Evidence remains understandable beside the edit form | CURATE-01, CURATE-02, CURATE-04 | Visual usefulness and readability are hard to assert from backend tests alone | Open a project with extracted data, select a character and an event, and confirm the evidence panel stays visible while editing and after save |
| Destructive confirmations feel explicit but not disruptive | CURATE-03, CURATE-04 | Requires human judgment on UX clarity | In the browser flow, trigger a merge and a relationship removal and confirm both require a clear confirmation step with target labels |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify commands or explicit Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all missing references
- [x] No watch-mode flags
- [x] Feedback latency < 90s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
