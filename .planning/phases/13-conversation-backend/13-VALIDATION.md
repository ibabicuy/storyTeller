---
phase: 13
slug: conversation-backend
status: draft
nyquist_compliant: true
wave_0_complete: true
created: 2026-05-22
---

# Phase 13 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.x + pytest-asyncio |
| **Config file** | `services/api/pyproject.toml` |
| **Quick run command** | `cd services/api && uv run pytest tests/ -x -q` |
| **Full suite command** | `cd services/api && uv run pytest tests/ -q` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `cd services/api && uv run pytest tests/ -x -q`
- **After every plan wave:** Run `cd services/api && uv run pytest tests/ -q`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 10 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 13-01-01 | 01 | 0 | CONV-07 | — | N/A | unit | `uv run pytest tests/repositories/test_conversations.py -x -q` | ❌ W0 | ⬜ pending |
| 13-01-02 | 01 | 0 | RETR-01, RETR-02 | — | N/A | unit | `uv run pytest tests/services/test_conversation_retrieval.py -x -q` | ❌ W0 | ⬜ pending |
| 13-02-01 | 02 | 1 | CONV-07, CONV-08 | — | N/A | integration | `uv run pytest tests/api/test_conversations.py -x -q` | ❌ W0 | ⬜ pending |
| 13-03-01 | 03 | 1 | CONV-05, CONV-06 | — | Boundary enforcement | integration | `uv run pytest tests/services/test_conversation_retrieval.py -x -q` | ❌ W0 | ⬜ pending |
| 13-04-01 | 04 | 2 | CONV-04, CONV-05 | — | N/A | integration | `uv run pytest tests/api/test_conversations.py -x -q` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/api/test_conversations.py` — stubs for session CRUD endpoints + streaming endpoint (covers CONV-07, CONV-08)
- [ ] `tests/repositories/test_conversations.py` — stubs for session repository (covers CONV-04)
- [ ] `tests/services/test_conversation_retrieval.py` — stubs for hybrid search + boundary enforcement (covers CONV-05, RETR-01, RETR-02)
- [ ] `tests/services/test_conversation_prompt.py` — stubs for prompt builder + graceful ignorance (covers CONV-06)
- [ ] `tests/services/__init__.py` — likely exists, verify

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Token-by-token streaming visible in browser | CONV-04 | Requires real LLM + browser observation | POST to conversation endpoint with curl --no-buffer, verify chunks arrive incrementally |
| In-persona graceful ignorance tone | CONV-06 | Subjective quality judgment | Send question about event past boundary, verify response stays in character |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 10s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
