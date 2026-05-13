---
phase: 10
slug: arc-data-foundation
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-05-07
---

# Phase 10 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.4.x |
| **Config file** | `services/api/pyproject.toml` (`[tool.pytest.ini_options]`) |
| **Quick run command** | `cd services/api && .venv/bin/pytest tests/services/test_arc_extraction.py -x` |
| **Full suite command** | `cd services/api && .venv/bin/pytest` |
| **Estimated runtime** | ~30 seconds (unit tests; integration tests require DB) |

---

## Sampling Rate

- **After every task commit:** Run `cd services/api && .venv/bin/pytest tests/services/test_arc_extraction.py -x`
- **After every plan wave:** Run `cd services/api && .venv/bin/pytest`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** ~30 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| migration | 01 | 1 | ARC-01, ARC-08 | — | N/A | manual | `alembic upgrade head` succeeds without error | ❌ W0 | ⬜ pending |
| models | 01 | 1 | ARC-01, ARC-03 | — | N/A | unit | `pytest tests/services/test_arc_extraction.py -x` | ❌ W0 | ⬜ pending |
| heuristic grouper | 02 | 1 | ARC-01, ARC-08 | T-05 | Arc count bounded (≤100) | unit | `pytest tests/services/test_arc_extraction.py::test_heuristic_grouper_produces_arc_rows -x` | ❌ W0 | ⬜ pending |
| chronological_order | 02 | 1 | ARC-08 | — | No NULL values after processing | integration | `pytest tests/services/test_arc_extraction.py::test_no_null_chronological_order_after_processing -x` | ❌ W0 | ⬜ pending |
| multi-arc membership | 02 | 1 | ARC-03 | — | N/A | unit | `pytest tests/services/test_arc_extraction.py::test_event_can_belong_to_multiple_arcs -x` | ❌ W0 | ⬜ pending |
| re-extraction safety | 02 | 1 | ARC-01 (SC-4) | — | Manual arcs never deleted | integration | `pytest tests/services/test_arc_extraction.py::test_reprocessing_preserves_manual_arcs -x` | ❌ W0 | ⬜ pending |
| llm grouper gate | 03 | 2 | ARC-01 | T-01 | LLM output validated via Pydantic | unit | `pytest tests/services/test_arc_extraction.py::test_llm_grouper_gated_by_env_flag -x` | ❌ W0 | ⬜ pending |
| failure non-fatal | 02 | 1 | ARC-01 | — | Pipeline completes even if arc extraction fails | integration | `pytest tests/services/test_arc_extraction.py::test_arc_extraction_failure_does_not_fail_run -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/services/test_arc_extraction.py` — stubs for all 7 test functions above (ARC-01, ARC-03, ARC-08)
- [ ] Fixtures in `tests/conftest.py` or local conftest for creating NarrativeRecord rows with record_type='event'

*Existing pytest infrastructure covers the framework; only the test file is new.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| `alembic upgrade head` applies all 3 schema changes cleanly | ARC-01, ARC-08 | Requires live PostgreSQL (Docker Compose) | Run `docker compose exec api alembic upgrade head`; verify exit 0 and tables exist via `\dt` in psql |
| Processing a real story produces arc rows | ARC-01 | Requires live Ollama + DB | Upload story via UI, trigger processing, check `SELECT * FROM story_arc WHERE project_id=...` in psql |
| Re-processing preserves manually-created arcs | SC-4 (ARC-04 dependency) | Requires live DB + UI | Create arc via SQL (`INSERT INTO story_arc (origin='manual'...)`), reprocess story, verify row survives |
