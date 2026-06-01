---
phase: 13-conversation-backend
plan: "03"
subsystem: services/conversation
tags:
  - conversation
  - llm-provider
  - streaming
  - prompt-builder
  - token-budget
dependency_graph:
  requires:
    - "13-01"
  provides:
    - "ConversationConfig + load_conversation_config()"
    - "ConversationProvider Protocol + ConversationError + get_conversation_provider()"
    - "OllamaConversationProvider with async stream_chat()"
    - "OpenAIConversationProvider with async stream_chat()"
    - "build_messages() with token-budget history + graceful ignorance (CONV-06)"
  affects:
    - "13-05 (streaming API endpoint — depends on providers and prompt builder)"
tech_stack:
  added: []
  patterns:
    - "ConversationConfig clones EmbeddingConfig pattern (pydantic BaseModel, env var loading)"
    - "ConversationProvider Protocol clones EmbeddingProvider pattern"
    - "get_conversation_provider() factory clones get_embedding_provider() pattern"
    - "tiktoken cl100k_base for token counting (approximate for llama3)"
    - "ollama.AsyncClient().chat(stream=True) for async streaming"
key_files:
  created:
    - "services/api/app/services/conversation/__init__.py"
    - "services/api/app/services/conversation/config.py"
    - "services/api/app/services/conversation/base.py"
    - "services/api/app/services/conversation/ollama_provider.py"
    - "services/api/app/services/conversation/openai_provider.py"
    - "services/api/app/services/conversation/prompt.py"
    - "services/api/tests/services/test_conversation_service.py"
  modified:
    - "services/api/tests/services/test_conversation_prompt.py"
decisions:
  - "build_messages() supports both session-based (production) and keyword-arg (test) calling conventions to satisfy pre-written test signature"
  - "tiktoken cl100k_base encoding used as llama3 approximation per RESEARCH.md Assumption A1"
  - "openai lazy import inside stream_chat to avoid hard dependency at import time"
metrics:
  duration: "~30 minutes"
  completed: "2026-05-26"
  tasks_completed: 2
  files_created: 7
  files_modified: 1
---

# Phase 13 Plan 03: Conversation Service Layer Summary

**One-liner:** Switchable LLM provider pattern (Ollama default, OpenAI opt-in) with tiktoken token-budget history and graceful ignorance prompt injection using ollama.AsyncClient streaming.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 (RED) | TDD — failing tests for conversation service | 792e912 | tests/services/test_conversation_service.py |
| 1 (GREEN) | Create conversation service package — config, base, providers | 613c1f6 | conversation/__init__.py, config.py, base.py, ollama_provider.py, openai_provider.py |
| 2 (GREEN) | Create prompt builder with token budget and graceful ignorance | 4ca22ff | conversation/prompt.py, test_conversation_prompt.py |

## What Was Built

### Conversation Service Package (`services/api/app/services/conversation/`)

**`config.py`** — `ConversationConfig` (Pydantic model) cloned from `EmbeddingConfig`:
- Fields: `provider` (ollama/openai), `model` (default: llama3.2), `base_url`, `num_ctx` (default: 4096), `allow_paid_provider`
- `model_validator` prevents openai provider without explicit opt-in
- `load_conversation_config()` reads `STORYTELLER_CONVERSATION_PROVIDER`, `STORYTELLER_CONVERSATION_MODEL`, `STORYTELLER_CONVERSATION_BASE_URL`

**`base.py`** — Provider Protocol and factory:
- `ConversationError(RuntimeError)` — raised on unknown provider
- `ConversationProvider(Protocol)` — `provider_name` property + `stream_chat()` async iterator
- `get_conversation_provider(config)` — factory dispatching to Ollama or OpenAI providers

**`ollama_provider.py`** — `OllamaConversationProvider`:
- Async generator `stream_chat()` using `ollama.AsyncClient(host=...).chat(stream=True, options=Options(num_ctx=...))`
- Token-by-token yield with null-token guard

**`openai_provider.py`** — `OpenAIConversationProvider`:
- Lazy `import openai` inside `stream_chat()` to avoid hard dependency at import time
- Async generator using `openai.AsyncOpenAI().chat.completions.create(stream=True)`
- Base URL customization (passes config.base_url unless it's the Ollama default)

**`prompt.py`** — Prompt builder:
- `SYSTEM_PROMPT_TEMPLATE` — minimal persona (character name + summary) with graceful ignorance instruction ("beyond my knowledge" phrase)
- `EMPTY_CONTEXT_NOTE` — injected as context section when no retrieval chunks (CONV-06)
- `build_history_within_budget(messages, budget=4096)` — tiktoken cl100k_base token counting, oldest-first trimming
- `build_messages(session, context_chunks, user_content)` — assembles [system + history + user] messages list

## Verification Results

```
OK provider: ollama
```

```
tests/services/test_conversation_service.py: 12 passed
tests/services/test_conversation_prompt.py: 1 passed
Full suite: 95 passed, 4 skipped, 2 xfailed
```

## Deviations from Plan

### Auto-adjusted implementation

**1. [Rule 2 - Compatibility] build_messages() supports dual calling convention**
- **Found during:** Task 2 implementation
- **Issue:** Pre-written test (`test_graceful_ignorance_phrase`) calls `build_messages(character_name=..., character_summary=..., context_chunks=..., conversation_history=...)` with keyword args and no session/user_content. Plan action describes `build_messages(session, context_chunks, user_content)` for production use. These signatures conflict.
- **Fix:** Implemented `build_messages()` with `session=None` as optional first parameter plus `character_name`, `character_summary`, `conversation_history` keyword-only fallbacks. Both calling conventions work. When `session` is provided, character info comes from `session.character.canonical_name`; otherwise from kwargs.
- **Files modified:** `services/api/app/services/conversation/prompt.py`

**2. [Rule 2 - Test] Removed xfail marker from test_graceful_ignorance_phrase**
- **Found during:** Task 2 after implementation
- **Issue:** `strict=True` xfail causes FAIL when test unexpectedly passes. Acceptance criteria explicitly says "update the test to remove xfail marker".
- **Fix:** Removed `@pytest.mark.xfail(reason="CONV-06: not yet implemented", strict=True)` decorator.
- **Files modified:** `services/api/tests/services/test_conversation_prompt.py`

## TDD Gate Compliance

- RED commit: 792e912 `test(13-03): add failing tests for conversation service package`
- GREEN commit: 613c1f6 `feat(13-03): implement conversation service package`
- GREEN commit: 4ca22ff `feat(13-03): implement prompt builder with token budget and graceful ignorance`

Both RED and GREEN gates are present. Task 2's RED phase used the pre-written test stub (`test_conversation_prompt.py`) as the failing test; no separate commit was needed since the stub predated this plan.

## Known Stubs

None. All implemented functionality is wired and produces real behavior (no hardcoded empty returns).

## Threat Flags

No new network endpoints or auth paths were introduced. The prompt injection mitigation (T-13-03-01) is implemented: user content is always placed in `role="user"` position, never concatenated into the system prompt. Token budget enforcement (T-13-03-02) is implemented via `build_history_within_budget()`.

## Self-Check

### Files Created
- FOUND: services/api/app/services/conversation/__init__.py
- FOUND: services/api/app/services/conversation/config.py
- FOUND: services/api/app/services/conversation/base.py
- FOUND: services/api/app/services/conversation/ollama_provider.py
- FOUND: services/api/app/services/conversation/openai_provider.py
- FOUND: services/api/app/services/conversation/prompt.py
- FOUND: services/api/tests/services/test_conversation_service.py

### Commits
- FOUND: 792e912
- FOUND: 613c1f6
- FOUND: 4ca22ff

## Self-Check: PASSED
