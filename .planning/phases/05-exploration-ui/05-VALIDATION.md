---
phase: 5
slug: exploration-ui
status: draft
nyquist_compliant: true
wave_0_complete: true
created: 2026-04-13
---

# Phase 5 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | `pytest` for backend exploration contracts, `Playwright` for browser workflows |
| **Config file** | `services/api/pyproject.toml`, `apps/web/playwright.config.ts` |
| **Quick run command** | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_exploration.py tests/services/test_project_exploration.py tests/repositories/test_project_exploration.py -q` |
| **Full suite command** | `cd services/api && .venv/bin/python -m pytest -q && pnpm --filter @storyteller/web test -- project-exploration.spec.ts` |
| **Estimated runtime** | ~100 seconds |

---

## Sampling Rate

- **After every task commit:** Run the task-scoped command from that plan’s `<verify>` block
- **After every plan wave:** Run the relevant backend or browser suite for that wave
- **Before `/gsd-verify-work`:** Backend exploration contracts green and one full browser exploration flow green
- **Max feedback latency:** 100 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 05-01-01 | 01 | 1 | CHAR-01, TIME-01, TIME-03, TIME-04, EXP-01, EXP-02, EXP-04 | T-05-01 / T-05-02 | Exploration reads stay active-revision scoped, canonical-preferred, and spoiler-aware | unit/api | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_exploration.py tests/services/test_project_exploration.py tests/repositories/test_project_exploration.py -q` | ❌ W0 | ⬜ pending |
| 05-02-01 | 02 | 2 | CHAR-01, CHAR-02 | T-05-03 | Character atlas and detail render evidence-backed data inside the project workspace without losing exploration context | e2e | `pnpm --filter @storyteller/web test -- project-exploration.spec.ts --grep "character"` | ❌ W0 | ⬜ pending |
| 05-03-01 | 03 | 3 | TIME-01, TIME-02, TIME-04 | T-05-04 | Timeline rendering preserves readable order, uncertainty cues, and inline evidence inspection | e2e | `pnpm --filter @storyteller/web test -- project-exploration.spec.ts --grep "timeline"` | ❌ W0 | ⬜ pending |
| 05-04-01 | 04 | 4 | TIME-03, EXP-01, EXP-02, EXP-04 | T-05-05 / T-05-06 | Shared search, filters, and spoiler boundaries apply consistently across exploration views | e2e | `pnpm --filter @storyteller/web test -- project-exploration.spec.ts` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `services/api/tests/repositories/test_project_exploration.py` — exploration repository query and filter coverage
- [ ] `services/api/tests/services/test_project_exploration.py` — service-layer shaping for character detail, timeline items, search, and spoiler handling
- [ ] `services/api/tests/api/test_project_exploration.py` — backend contract coverage for exploration endpoints
- [ ] `apps/web/tests/project-exploration.spec.ts` — browser coverage for character exploration, timeline browsing, shared search/filter state, and spoiler boundaries

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| The exploration workspace feels like a lore atlas instead of a CRUD dashboard | CHAR-02, TIME-02, EXP-02 | Visual tone and browsing feel need human judgment | Open a seeded project, move between character and timeline views, and confirm the UI stays browse-first and evidence-backed rather than edit-first |
| Spoiler boundary language is understandable when section metadata is sparse | EXP-04 | Requires human review of fallback copy and partial-data handling | Load one project with section labels and one without, enable spoiler controls, and confirm the control is clear in both states |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify commands or explicit Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all missing references
- [x] No watch-mode flags
- [x] Feedback latency < 100s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
