---
phase: 11
slug: arc-crud-api
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-05-08
---

# Phase 11 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.4.x |
| **Config file** | `services/api/pyproject.toml` (`[tool.pytest.ini_options]`) |
| **Quick run command** | `cd services/api && .venv/bin/pytest tests/api/test_project_arcs.py -x` |
| **Full suite command** | `cd services/api && .venv/bin/pytest` |
| **Estimated runtime** | ~15 seconds |

---

## Sampling Rate

- **After every task commit:** Run `cd services/api && .venv/bin/pytest tests/api/test_project_arcs.py -x`
- **After every plan wave:** Run `cd services/api && .venv/bin/pytest`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** ~15 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 11-01-01 | 01 | 0 | ARC-04 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_create_arc_returns_201_with_manual_origin -x` | ❌ W0 | ⬜ pending |
| 11-01-02 | 01 | 0 | ARC-04 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_created_arc_appears_in_list -x` | ❌ W0 | ⬜ pending |
| 11-01-03 | 01 | 0 | ARC-05 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_add_event_to_arc_returns_event_in_arc -x` | ❌ W0 | ⬜ pending |
| 11-01-04 | 01 | 0 | ARC-05 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_remove_event_from_arc_leaves_other_memberships -x` | ❌ W0 | ⬜ pending |
| 11-01-05 | 01 | 0 | ARC-05 | T-11-01 | Duplicate event membership returns 409, not 500 | stub | `pytest tests/api/test_project_arcs.py::test_add_duplicate_event_returns_409 -x` | ❌ W0 | ⬜ pending |
| 11-01-06 | 01 | 0 | ARC-06 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_rename_arc_reflected_in_subsequent_reads -x` | ❌ W0 | ⬜ pending |
| 11-01-07 | 01 | 0 | ARC-06 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_delete_arc_removes_event_memberships -x` | ❌ W0 | ⬜ pending |
| 11-01-08 | 01 | 0 | ARC-03 | T-11-02 | Arc from project A inaccessible via project B URL (404) | stub | `pytest tests/api/test_project_arcs.py::test_event_can_belong_to_multiple_arcs_via_api -x` | ❌ W0 | ⬜ pending |
| 11-01-09 | 01 | 0 | SC-4 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_arc_not_found_returns_404 -x` | ❌ W0 | ⬜ pending |
| 11-01-10 | 01 | 0 | SC-4 | — | N/A | stub | `pytest tests/api/test_project_arcs.py::test_project_not_found_returns_404 -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `services/api/tests/api/test_project_arcs.py` — 10 test stubs for ARC-04, ARC-05, ARC-06, SC-4

*Existing infrastructure covers all other phase requirements: `conftest.py`, `api_client` fixture, `get_db_session()`, `reset_all_tables()` are all already in place.*

---

## Manual-Only Verifications

*All phase behaviors have automated verification.*

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 15s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
