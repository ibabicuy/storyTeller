# Phase 13: Conversation Backend - Context

**Gathered:** 2026-05-21
**Status:** Ready for planning

<domain>
## Phase Boundary

A streaming, knowledge-bounded conversation endpoint that responds in character using only facts the character would know up to a chosen story boundary. Delivers: conversation session persistence (create, resume, list), streaming token-by-token responses, hybrid retrieval (pgvector + tsvector) with chronological boundary enforcement, and character persona prompt construction with graceful ignorance on knowledge gaps.

Requirements covered: CONV-04 (chronological boundary selection), CONV-05 (grounded responses), CONV-06 (in-persona graceful ignorance), CONV-07 (server-side session persistence), CONV-08 (list/resume conversations), RETR-01 (hybrid search), RETR-02 (boundary enforcement via SQL WHERE).

</domain>

<decisions>
## Implementation Decisions

### Persona prompt design
- **D-01:** Minimal persona in system prompt — character name + summary only. Knowledge facts, relationships, and events are injected dynamically per-turn via retrieval results. No static knowledge dump.
- **D-02:** Conversation history sent per-turn is capped by a **4096-token budget** — include as many recent turns as fit within budget, oldest trimmed first.
- **D-03:** LLM provider is **switchable** — Ollama default, OpenAI opt-in via env var. Mirrors the extraction/embedding provider pattern (`STORYTELLER_CONVERSATION_PROVIDER`, `STORYTELLER_CONVERSATION_MODEL`). Uses `ollama.AsyncClient().chat()` for Ollama and equivalent for OpenAI.

### Boundary enforcement
- **D-04:** Chronological boundary is **locked at session creation** — all turns in a session use the same boundary value. No mid-conversation boundary changes.
- **D-05:** **Belt-and-suspenders boundary enforcement** — pre-retrieval SQL WHERE (`chronological_order <= boundary`) filters chunks before vector search, PLUS post-retrieval filter on results to catch edge cases. Guarantees no events past the boundary appear in context.
- **D-06:** Hybrid search strategy (pgvector + PostgreSQL tsvector) is **Claude's discretion** — researcher/planner picks best approach (score fusion, vector-first with text fallback, or other).

### Session persistence
- **D-07:** Conversations scoped **per character per project** — `conversation_session` has `project_id` + `character_record_id` + `chronological_boundary` (int). Multiple sessions per character allowed.
- **D-08:** Store **full messages only** — role (user/assistant) + content text + timestamp per message. No retrieval context or token counts stored. Sufficient for display and history replay.
- **D-09:** Session title **auto-generated from first user message** — truncated to ~50 chars. No manual naming required.

### Claude's Discretion
- Graceful ignorance phrasing — Claude picks best approach for in-persona deflection when retrieval returns no context (CONV-06). Should stay in character and never break fourth wall.
- Hybrid search implementation strategy (RETR-01) — score fusion vs vector-first with text fallback vs other approach
- Exact system prompt template wording and structure
- Streaming chunking granularity (token-by-token vs sentence-level)
- SSE event format and error-mid-stream handling
- Exact conversation_session and conversation_message table schema (column types, constraints)
- num_ctx value for Ollama conversation model
- Endpoint URL structure for conversation API

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition & requirements
- `.planning/ROADMAP.md` — Phase 13 goal, success criteria (5 criteria), CONV-04/05/06/07/08 + RETR-01/02 requirements
- `.planning/REQUIREMENTS.md` — Full requirement definitions for CONV-04 through CONV-08, RETR-01, RETR-02

### Existing retrieval infrastructure (Phase 9, fully built)
- `services/api/app/api/retrieval.py` — Existing retrieval search endpoint using LlamaIndex + PGVectorStore. Pattern to extend for boundary-aware hybrid search.
- `services/api/app/services/indexing/service.py` — Indexing service that creates story_chunk embeddings per revision
- `services/api/app/services/indexing/config.py` — EmbeddingConfig pattern to mirror for ConversationConfig
- `services/api/app/services/indexing/base.py` — EmbeddingProvider base class + get_embedding_provider factory
- `services/api/app/services/indexing/ollama_provider.py` — OllamaEmbeddingProvider (Ollama HTTP calls for embeddings)

### Provider pattern (Phase 3, to clone for conversation)
- `services/api/app/services/extraction/config.py` — ExtractionConfig pattern with STORYTELLER_* env vars
- `services/api/app/services/extraction/base.py` — ExtractionProvider base class
- `services/api/app/services/extraction/ollama_provider.py` — OllamaExtractionProvider (HTTP-based Ollama calls)

### Database & API patterns
- `services/api/app/db/models.py` — Existing ORM model conventions (UUID PKs, TimestampMixin, mapped_column). New conversation tables go here.
- `services/api/app/api/arcs.py` — Recent CRUD router pattern (Phase 11). Conversation router follows same structure.
- `services/api/app/schemas/arcs.py` — Pydantic schema pattern for request/response models
- `services/api/alembic/versions/` — Alembic migration style for new tables

### Prior phase context
- `.planning/phases/09-story-indexing-with-llamaindex/09-CONTEXT.md` — pgvector decisions, embedding provider pattern, LlamaIndex retrieval approach
- `.planning/phases/12-arc-exploration-ui/12-CONTEXT.md` — Exploration workspace tab patterns (Phase 14 will add conversation UI here)

### State decisions from STATE.md
- Streaming via FastAPI StreamingResponse + fetch() ReadableStream (not EventSource)
- ollama.AsyncClient().chat() called directly for generation (LlamaIndex for retrieval only)
- Hybrid search (pgvector + PostgreSQL tsvector) in Phase 13
- Boundary enforcement is a hard SQL WHERE on chronological_order

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `retrieval.py` — Existing `POST /api/projects/{id}/retrieval/search` endpoint. Vector search with LlamaIndex PGVectorStore already working. Extend for boundary-aware hybrid search.
- `EmbeddingConfig` / `EmbeddingProvider` / `OllamaEmbeddingProvider` — Clone pattern for `ConversationConfig` / `ConversationProvider` / `OllamaConversationProvider`
- `ExtractionConfig` env var pattern — `STORYTELLER_CONVERSATION_*` follows same naming convention
- `arcs.py` router — Recent CRUD router pattern for conversation session CRUD

### Established Patterns
- Local-first with explicit paid opt-in: default to Ollama, require env var for OpenAI
- Revision-scoped data: story_chunk rows scoped to project_revision_id — retrieval boundary must respect revision scope
- Provider config via env vars: `STORYTELLER_*_PROVIDER`, `STORYTELLER_*_MODEL`, `STORYTELLER_*_BASE_URL`
- FastAPI router registration in `app/main.py`
- Pydantic CamelModel for request/response schemas

### Integration Points
- `app/db/models.py` — Add ConversationSession + ConversationMessage models
- `app/api/` — New `conversations.py` router
- `app/main.py` — Register conversation router
- `app/services/` — New conversation service (retrieval + prompt construction + LLM call + streaming)
- `alembic/versions/` — New migration for conversation tables
- Existing `retrieval.py` search logic — reuse/extend for boundary-aware hybrid retrieval

</code_context>

<specifics>
## Specific Ideas

- The provider pattern is well-established (extraction, embedding) — conversation provider should feel like a natural third instance of the same pattern.
- Boundary is locked at session creation to maintain persona consistency — a character shouldn't suddenly "know more" mid-conversation.
- Token budget (4096) for history means the system naturally handles long conversations without context overflow.
- Auto-generated session titles from first message keeps the UX frictionless for Phase 14's conversation list UI.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within Phase 13 scope.

</deferred>

---

*Phase: 13-conversation-backend*
*Context gathered: 2026-05-21*
