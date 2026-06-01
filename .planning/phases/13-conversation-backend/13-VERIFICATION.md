---
phase: 13-conversation-backend
verified: 2026-06-01T00:00:00Z
status: human_needed
verdict: PARTIAL
score: 5/5 success criteria structurally satisfied; SC #2 closed by integration probe; SC #1 + #3 still need human verification with live LLM
overrides_applied: 0
re_verification:
  previous_status: none
  previous_score: n/a
gap_closures:
  - sc: "SC #2 / RETR-02"
    closed_at: "2026-05-27"
    commit: "0b91e7b"
    evidence: "services/api/tests/services/test_conversation_retrieval_integration.py — 3 tests against live Postgres confirm: (a) _get_allowed_sections SQL belt excludes canary at chronological_order=10 with boundary=5; (b) NULL chronological_order events excluded (T-13-04-04); (c) retrieve_bounded_context end-to-end with vector retrieval surfacing canary chunk — Python post-filter (D-05 suspenders) drops it before return"
human_verification:
  - test: "Boundary enforcement against real pgvector + tsvector data with canary event"
    status: "CLOSED — integration probe added 2026-05-27 (commit 0b91e7b)"
    expected: "Index a project with a canary narrative event at chronological_order=10. Create a conversation with boundary=3. Stream a message asking about the canary event. The streamed assistant content must NOT mention the canary event, and the retrieval logs must show 0 chunks whose section_label maps to that event."
    why_human: "Closed by tests/services/test_conversation_retrieval_integration.py — both SQL belt and Python suspenders now exercised against real Postgres with seeded canary + in-bounds events."
  - test: "Token-by-token SSE streaming against live Ollama"
    expected: "POST a message to /api/projects/{pid}/conversations/{sid}/messages with STORYTELLER_CONVERSATION_PROVIDER=ollama and a reachable Ollama server. Observe multiple data events arriving incrementally over the wire (not one large blob at the end). Other endpoints (e.g. GET /api/projects) must respond within ~100 ms during the stream."
    why_human: "The api_client tests use TestClient with no real LLM provider; the path operation gracefully degrades to an SSE error event when retrieval/provider setup fails, so test_session_persisted_after_message passes without ever exercising the token-by-token streaming path. SC #1 (streaming + other endpoints responsive) is not covered by any automated test."
  - test: "In-persona graceful ignorance with live LLM"
    expected: "Create a session, post a query about a topic with no retrieved context (e.g. boundary=0 to force empty allowed_sections). The streamed assistant response must stay in character and use a phrase like \"I don't know\" / \"beyond my knowledge\" — never break the fourth wall or confabulate plausible lore."
    why_human: "The automated test (test_graceful_ignorance_phrase) verifies the SYSTEM PROMPT contains the instruction. It does not verify the LLM actually obeys the instruction at runtime. SC #3 needs a behavioural check with a live model."
---

# Phase 13: Conversation Backend Verification Report

**Phase Goal:** A streaming, knowledge-bounded conversation endpoint exists that responds in character using only facts the character would know up to a chosen story boundary.

**Verified:** 2026-06-01
**Verdict:** PARTIAL (structural completeness PASS; behavioural verification needs human)
**Status:** human_needed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths (Success Criteria)

| #   | Truth (Success Criterion)                                                                                                                                  | Status                | Evidence                                                                                                                                                                                                                  |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Conversation endpoint streams token-by-token responses as SSE; other endpoints stay responsive during streaming                                            | ⚠️ STRUCTURAL ONLY    | `services/api/app/api/conversations.py:195-341` uses `EventSourceResponse` + `async for token in provider.stream_chat(...)` yielding `ServerSentEvent(data={"token": token})`. Ollama provider streams via `ollama.AsyncClient().chat(stream=True)`. No automated test exercises real token-by-token streaming — needs human verification (see frontmatter). |
| 2   | Character responses reference only events ≤ boundary; canary event past boundary never appears                                                             | ⚠️ STRUCTURAL ONLY    | `retrieval.py:59-93` pre-filters via SQL `chronological_order <= boundary IS NOT NULL`; `retrieval.py:289-303` post-filters via Python set membership on `section_label`; empty `allowed_sections` returns `[]` (no leakage). `test_canary_event_excluded` uses MagicMock — only asserts return-type is list. Needs canary-event integration test (see frontmatter). |
| 3   | When retrieval returns no context, character responds with in-persona "I don't know" rather than confabulating                                             | ⚠️ STRUCTURAL ONLY    | `prompt.py:22-25` `EMPTY_CONTEXT_NOTE` injected into system prompt when `context_chunks` is empty; `prompt.py:14-19` system template instructs the LLM with the graceful-ignorance phrasing. `test_graceful_ignorance_phrase` verifies the *prompt text* contains the instruction — not that the LLM obeys it. |
| 4   | Sessions persisted server-side; can be retrieved and subsequent message appended                                                                            | ✓ VERIFIED            | `conversation_session` + `conversation_message` tables (Alembic 0004); `repositories/conversations.py` provides `create_session`, `get_session_with_messages`, `append_message`. API integration test `test_session_persisted_after_message` posts a message, then GETs the session and confirms the user message appears. User message is persisted *before* SSE stream opens (line 236-238) so it survives downstream failures. |
| 5   | Hybrid search (pgvector + PostgreSQL FTS) used for all conversation retrieval                                                                              | ✓ VERIFIED (signature) | `retrieval.py` calls both `_vector_retrieve_sync` (PGVectorStore + `VectorIndexRetriever`) and `_fts_retrieve_raw` (`to_tsvector('english', text) @@ plainto_tsquery('english', :query)`) when `use_hybrid=True` (default). Results are deduped via dict then post-filtered. `test_hybrid_recall_improvement` asserts `use_hybrid` parameter exists. |

**Score:** 5 / 5 success criteria structurally satisfied; 3 of 5 (SC #1, #2, #3) lack runtime behavioural coverage.

### Required Artifacts

| Artifact                                                              | Expected                                                            | Status     | Details                                                                                                |
| --------------------------------------------------------------------- | ------------------------------------------------------------------- | ---------- | ------------------------------------------------------------------------------------------------------ |
| `services/api/app/db/models.py`                                       | `ConversationSession` + `ConversationMessage` models                 | ✓ VERIFIED | Lines 335-372; FK to `curated_record.id`; cascade messages; `chronological_boundary` Integer NOT NULL  |
| `services/api/alembic/versions/0004_conversation_tables.py`           | Migration creates both tables                                       | ✓ VERIFIED | Creates `conversation_session` + `conversation_message` with indexes and role CHECK constraint         |
| `services/api/app/services/conversation/config.py`                    | `ConversationConfig` + `load_conversation_config`                   | ✓ VERIFIED | Pydantic model with `provider`/`model`/`base_url`/`num_ctx`/`allow_paid_provider`; openai requires opt-in |
| `services/api/app/services/conversation/base.py`                      | `ConversationProvider` Protocol + factory                            | ✓ VERIFIED | Factory routes to Ollama/OpenAI providers; raises `ConversationError` on unknown                       |
| `services/api/app/services/conversation/ollama_provider.py`           | Async stream_chat via `ollama.AsyncClient().chat(stream=True)`      | ✓ VERIFIED | Yields `chunk.message.content` tokens                                                                  |
| `services/api/app/services/conversation/openai_provider.py`           | Async stream_chat via `openai.AsyncOpenAI().chat.completions.create` | ✓ VERIFIED | Yields `chunk.choices[0].delta.content`; lazy `import openai`                                          |
| `services/api/app/services/conversation/prompt.py`                    | `build_messages` with 4096-token budget + ignorance phrasing         | ✓ VERIFIED | `tiktoken` cl100k_base; `EMPTY_CONTEXT_NOTE` injected when context empty                               |
| `services/api/app/services/conversation/retrieval.py`                 | Boundary-aware hybrid retrieval (D-05 belt + suspenders)             | ✓ VERIFIED | Pre-SQL filter on `chronological_order <= boundary`, vector search, raw FTS, post-filter by section_label |
| `services/api/app/schemas/conversations.py`                           | CamelModel request/response schemas                                  | ✓ VERIFIED | `MessageSendRequest` capped at 2000 chars (T-13-05-02)                                                  |
| `services/api/app/repositories/conversations.py`                      | CRUD repository + `append_message` + auto-title                      | ✓ VERIFIED | `InvalidCharacterRecord` raised only for wrong record_type; auto-title from first user message (D-09)  |
| `services/api/app/api/conversations.py`                               | 5 endpoints incl. SSE streaming                                      | ✓ VERIFIED | GET list / POST create / GET detail / DELETE / POST messages (SSE)                                     |
| `services/api/app/main.py`                                            | conversations_router included                                       | ✓ VERIFIED | Line 10 import, line 52 `include_router`                                                              |

### Key Link Verification

| From                              | To                                  | Via                                                              | Status     | Details                                                                                                              |
| --------------------------------- | ----------------------------------- | ---------------------------------------------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------------- |
| `app/main.py`                     | `conversations_router`              | `include_router`                                                  | ✓ WIRED    | Router registered (line 52)                                                                                          |
| `api/conversations.py` (send_msg) | `services/conversation/retrieval`   | `await retrieve_bounded_context(...)`                            | ✓ WIRED    | Line 257-263 with boundary, character_record_id, project_revision_id                                                 |
| `api/conversations.py` (send_msg) | `services/conversation/prompt`      | `build_messages(conv, context_chunks, body.content)`              | ✓ WIRED    | Line 286                                                                                                            |
| `api/conversations.py` (send_msg) | `services/conversation/base`        | `get_conversation_provider(config)` + `provider.stream_chat(...)` | ✓ WIRED    | Lines 288, 308; tokens accumulated and persisted as assistant message                                                |
| `api/conversations.py` (send_msg) | `repositories/conversations`        | `append_message` (pre-stream user + post-stream assistant)        | ✓ WIRED    | User msg persisted at line 236 (pre-stream, CONV-07 survivability); assistant persisted at line 316 in fresh session |
| `retrieval.py`                    | `narrative_record` (chronological)  | raw SQL `WHERE chronological_order <= :boundary`                  | ✓ WIRED    | Lines 70-93                                                                                                          |
| `retrieval.py`                    | pgvector via LlamaIndex             | `PGVectorStore` + `VectorIndexRetriever.retrieve`                 | ✓ WIRED    | Lines 234-263 (offloaded to `anyio.to_thread.run_sync`)                                                              |
| `retrieval.py`                    | PostgreSQL FTS                      | `to_tsvector('english', text) @@ plainto_tsquery('english', ...)` | ✓ WIRED    | Lines 148-158                                                                                                        |

### Data-Flow Trace (Level 4)

| Artifact                | Data Variable        | Source                                                        | Produces Real Data                         | Status                                                                                                                                       |
| ----------------------- | -------------------- | ------------------------------------------------------------- | ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `send_message_endpoint` | `context_chunks`     | `retrieve_bounded_context` → pgvector + FTS                   | YES when project has active_revision_id; degrades to error SSE when missing | ✓ FLOWING (production path); ⚠️ STATIC in API test (no active_revision_id → setup_error → SSE `error` event)                                  |
| `send_message_endpoint` | `messages` (prompt)  | `build_messages(conv, context_chunks, user_content)`           | YES (history pulled from DB via session.messages eager-load) | ✓ FLOWING                                                                                                                                    |
| `send_message_endpoint` | `accumulated` tokens | `provider.stream_chat(messages, config)`                       | Conditional on Ollama/OpenAI reachable     | ⚠️ NOT EXERCISED in tests (no live provider in CI); structurally correct                                                                     |
| `list_conversations`    | session list         | `list_sessions(...).selectinload(messages)`                    | YES                                        | ✓ FLOWING                                                                                                                                    |
| `get_conversation`      | session + messages   | `get_session_with_messages(...).selectinload(messages, character)` | YES                                        | ✓ FLOWING                                                                                                                                    |

### Behavioral Spot-Checks

| Behavior                                             | Command                                                                                                                   | Result          | Status   |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | --------------- | -------- |
| Conversation module imports                          | `python -c "import app.api.conversations, app.services.conversation, app.repositories.conversations"`                       | OK              | ✓ PASS   |
| `fastapi.sse` import surface used by router          | `python -c "from fastapi.sse import EventSourceResponse, ServerSentEvent"`                                                  | OK              | ✓ PASS   |
| Full test suite                                      | `uv --directory services/api run pytest tests/ -q`                                                                          | 111 passed      | ✓ PASS   |
| Conversation-specific test suite                     | `pytest tests/test_conversation_models.py tests/api/test_conversations.py tests/repositories/test_conversations.py tests/services/test_conversation_*.py -q` | 29 passed       | ✓ PASS   |
| Token-by-token SSE against live Ollama               | (would require running Ollama)                                                                                              | not run         | ? SKIP — routed to human verification |
| Canary event excluded with real pgvector data        | (would require pgvector + indexed project + canary event)                                                                  | not run         | ? SKIP — routed to human verification |

### Probe Execution

No phase-declared probes. The phase relies on `pytest tests/` which is documented as the acceptance gate in plan SUMMARYs.

| Probe                  | Command                                                | Result     | Status   |
| ---------------------- | ------------------------------------------------------ | ---------- | -------- |
| `uv run pytest tests/` | `uv --directory services/api run pytest tests/ -q`     | 111 passed | ✓ PASS   |

### Requirements Coverage

| Requirement | Source Plan         | Description                                                                                  | Status                   | Evidence                                                                                                                       |
| ----------- | ------------------- | -------------------------------------------------------------------------------------------- | ------------------------ | ------------------------------------------------------------------------------------------------------------------------------ |
| CONV-04     | 13-01, 13-02        | User selects chronological boundary at session creation                                       | ✓ SATISFIED              | `ConversationSession.chronological_boundary` Integer NOT NULL (D-04); `test_session_boundary_stored` PASS                       |
| CONV-05     | 13-01, 13-04        | Responses grounded in facts ≤ boundary                                                        | ⚠️ STRUCTURAL             | Pre + post filter wired (`retrieval.py`); MagicMock test only verifies list-return shape — needs real-data canary verification |
| CONV-06     | 13-01, 13-03        | Graceful in-persona ignorance phrase when no context                                          | ⚠️ STRUCTURAL             | `EMPTY_CONTEXT_NOTE` + system prompt instruction; `test_graceful_ignorance_phrase` checks prompt content, not LLM compliance   |
| CONV-07     | 13-01, 13-05        | Conversation history saved server-side and resumable                                          | ✓ SATISFIED              | User msg persisted before SSE (`conversations.py:236-238`); test_session_persisted_after_message PASS                          |
| CONV-08     | 13-01, 13-05        | Can list/resume previous conversations                                                        | ✓ SATISFIED              | GET /conversations + GET /conversations/{sid}; `test_list_sessions_for_project` PASS                                            |
| RETR-01     | 13-01, 13-04        | Hybrid retrieval (pgvector + FTS) for improved recall                                         | ✓ STRUCTURAL              | `use_hybrid=True` default in `retrieve_bounded_context`; vector + raw-SQL FTS results merged via dict                          |
| RETR-02     | 13-01, 13-04        | Retrieval enforces chronological boundary via SQL WHERE before context                        | ⚠️ STRUCTURAL             | `_get_allowed_sections` SQL `chronological_order <= boundary IS NOT NULL`; needs real-data canary verification                  |

**Coverage:** 4 / 7 requirements fully verified end-to-end. 3 / 7 (CONV-05, CONV-06, RETR-02) have correct implementation structure but lack behavioural coverage with live data/LLM.

**No orphaned requirements** — every CONV/RETR ID listed for Phase 13 in REQUIREMENTS.md and ROADMAP.md is claimed by at least one plan and has corresponding code.

### Anti-Patterns Found

| File                                             | Line     | Pattern                                              | Severity | Impact                                                                                          |
| ------------------------------------------------ | -------- | ---------------------------------------------------- | -------- | ----------------------------------------------------------------------------------------------- |
| `services/api/tests/services/test_conversation_retrieval.py` | 14-22, 73-82 | MagicMock for DB session                            | ⚠️ Warning | Tests assert nothing about boundary behaviour beyond return type; canary exclusion never actually exercised |
| `services/api/tests/api/test_conversations.py`   | 41       | `assert message_response.status_code == 200`         | ⚠️ Warning | Passes even when SSE body is a single `error` event; does not verify streaming or token emission |
| `services/api/app/api/conversations.py`          | 264      | bare `except Exception` for retrieval               | ℹ️ Info  | Intentional — degrades to in-band SSE error per T-13-05-04; logged with `logger.warning(exc_info)` |
| `services/api/app/services/conversation/retrieval.py` | 86-93, 159-166 | bare `except Exception` for SQL/FTS errors          | ℹ️ Info  | Intentional fallback — returns empty set/list rather than crashing the request                  |

No debt markers (TBD/FIXME/XXX/TODO/HACK/PLACEHOLDER) found in any phase-13 source file. The intentional `except` blocks are accompanied by `logger.warning(..., exc_info=True)` and inline comments mapping to the threat-model mitigations (T-13-04-02 .. T-13-05-04), so they are not silent failures.

### Human Verification Required

See frontmatter for the three behavioural items. In brief:

1. **Token-by-token SSE behaviour against live Ollama** — SC #1 cannot be confirmed without a real provider.
2. **Canary event past boundary** — SC #2 / RETR-02 cannot be confirmed without indexed pgvector data containing an event past the boundary.
3. **In-persona graceful ignorance from the LLM (not just the prompt)** — SC #3 / CONV-06 requires a live model to observe whether the model actually obeys the system-prompt instruction or confabulates.

### Gaps Summary

The phase delivers every artifact required by the goal:

- ORM models + migration 0004 are in place and importable.
- Conversation service layer (config, base, ollama + openai providers, prompt builder, retrieval) exists with substantive implementations — not stubs.
- Repository + schema + API router are wired into `main.py` and tested for CRUD + persistence.
- The SSE path operation is correctly written for FastAPI 0.135 (path-operation-is-async-generator) and persists the user message synchronously before opening the stream, guaranteeing CONV-07 even if streaming fails.
- The boundary filter is the documented belt-and-suspenders (pre-SQL filter + post-Python set filter); SQL injection is mitigated via `plainto_tsquery`; the blocking LlamaIndex call is offloaded via `anyio.to_thread.run_sync`.
- All 111 automated tests pass.

What is *not* automated:

- No test runs the SSE generator against a real LLM (the test environment has no Ollama / no OpenAI key, and the path operation gracefully short-circuits via an in-band `event: error` SSE message). The api_client streaming test confirms HTTP 200 + persistence but does NOT confirm tokens stream incrementally.
- The boundary / canary-exclusion tests use `MagicMock`, so the post-filter trivially returns `[]`. The wiring is correct but the behavioural invariant is not exercised against real data.
- The graceful-ignorance test only inspects prompt text, not LLM output.

These are not implementation gaps — they are coverage gaps for the *behavioural* dimensions of SC #1, #2 and #3. The roadmap places end-to-end conversation behaviour primarily in Phase 14 (UI + live integration) and the manual verification described in `.planning/phases/13-conversation-backend/13-VALIDATION.md`, so this verifier classifies the phase as **PARTIAL / human_needed** rather than FAILED: every must-have artifact exists, is substantive, is wired, and is exercised by passing tests — but three of the five success criteria can only be definitively confirmed by a human running the system with a real LLM and indexed Postgres data.

### Recommendation

- **Proceed to Phase 14** after the three human verification items above are run manually and recorded. The Phase 14 UI will inherently exercise SSE token streaming end-to-end against a live provider — that phase is the right place to attach an integration probe for SC #1 and SC #3.
- **Optional follow-up plan (not blocking):** Add an integration test (pgvector + tiny indexed fixture) that creates a canary event at `chronological_order=10`, posts a conversation with `boundary=3`, and asserts the canary section_label never appears in the retrieved chunks. This would close the SC #2 / RETR-02 coverage gap without requiring a live LLM.

---

_Verified: 2026-06-01_
_Verifier: Claude (gsd-verifier) — goal-backward analysis_
