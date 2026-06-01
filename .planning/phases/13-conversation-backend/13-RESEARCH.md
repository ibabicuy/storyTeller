# Phase 13: Conversation Backend - Research

**Researched:** 2026-05-22
**Domain:** FastAPI streaming + Ollama async chat + pgvector hybrid search + SQLAlchemy ORM session persistence
**Confidence:** HIGH

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**D-01:** Minimal persona in system prompt — character name + summary only. Knowledge facts, relationships, and events injected dynamically per-turn via retrieval results. No static knowledge dump.

**D-02:** Conversation history sent per-turn is capped by a **4096-token budget** — include as many recent turns as fit within budget, oldest trimmed first.

**D-03:** LLM provider is **switchable** — Ollama default, OpenAI opt-in via env var. Mirrors the extraction/embedding provider pattern (`STORYTELLER_CONVERSATION_PROVIDER`, `STORYTELLER_CONVERSATION_MODEL`). Uses `ollama.AsyncClient().chat()` for Ollama and equivalent for OpenAI.

**D-04:** Chronological boundary is **locked at session creation** — all turns in a session use the same boundary value. No mid-conversation boundary changes.

**D-05:** **Belt-and-suspenders boundary enforcement** — pre-retrieval SQL WHERE (`chronological_order <= boundary`) filters chunks before vector search, PLUS post-retrieval filter on results to catch edge cases. Guarantees no events past the boundary appear in context.

**D-06:** Hybrid search strategy (pgvector + PostgreSQL tsvector) is Claude's discretion — researcher/planner picks best approach.

**D-07:** Conversations scoped **per character per project** — `conversation_session` has `project_id` + `character_record_id` + `chronological_boundary` (int).

**D-08:** Store **full messages only** — role (user/assistant) + content text + timestamp per message. No retrieval context or token counts stored.

**D-09:** Session title **auto-generated from first user message** — truncated to ~50 chars.

### Claude's Discretion

- Graceful ignorance phrasing for in-persona deflection when retrieval returns no context (CONV-06)
- Hybrid search implementation strategy (RETR-01) — score fusion vs vector-first with text fallback vs other approach
- Exact system prompt template wording and structure
- Streaming chunking granularity (token-by-token vs sentence-level)
- SSE event format and error-mid-stream handling
- Exact conversation_session and conversation_message table schema (column types, constraints)
- num_ctx value for Ollama conversation model
- Endpoint URL structure for conversation API

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within Phase 13 scope.

</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| CONV-04 | User selects a chronological story boundary before conversation — limits character knowledge to what they experienced up to that in-world point | Boundary stored at session creation in `conversation_session.chronological_boundary`; D-04 locks boundary for all turns |
| CONV-05 | Character responses are grounded in extracted knowledge facts, relationships, and events up to the selected chronological boundary | Hybrid retrieval with boundary WHERE clause on `narrative_record.chronological_order`; retrieved context injected into per-turn prompt |
| CONV-06 | Character responds in-persona; uses graceful ignorance phrases when hitting knowledge gaps | System prompt includes explicit instruction for in-persona deflection when context is empty |
| CONV-07 | Conversation history is saved server-side and resumable | `conversation_session` + `conversation_message` tables; session GET endpoint reconstructs history |
| CONV-08 | User can view and resume previous conversations from within the project | `GET /api/projects/{id}/conversations` lists sessions; `GET .../conversations/{id}` returns session with messages |
| RETR-01 | Story retrieval uses hybrid search (pgvector similarity + PostgreSQL full-text) for improved recall | PGVectorStore `hybrid_search=True` + `VectorStoreQueryMode.HYBRID` — tsvector column already present when flag enabled |
| RETR-02 | Retrieval enforces chronological boundary via SQL WHERE on chronological_order before returning context | Two-step: (1) query `narrative_record` WHERE `chronological_order <= boundary` to get allowed node IDs, then (2) PGVectorStore `customize_query_fn` injects matching WHERE on metadata_ |

</phase_requirements>

---

## Summary

Phase 13 builds the conversation backend: session CRUD (create/list/get/append message), per-turn streaming response via SSE, boundary-enforced hybrid retrieval, and character persona prompt construction. All foundational patterns exist in the codebase — this phase clones and composes them rather than inventing from scratch.

The most nuanced sub-problem is **boundary enforcement during retrieval**. The `chronological_order` field lives on `narrative_record` (events), NOT inside the PGVectorStore chunk metadata. This means the boundary cannot be applied as a simple metadata filter inside PGVectorStore. The correct strategy is a two-step approach: first query `narrative_record` for events within boundary to get their canonical names or section labels, then use PGVectorStore's `customize_query_fn` or post-retrieval filtering to exclude out-of-bounds chunks. Post-retrieval filtering (D-05 "belt-and-suspenders") is the safe fallback.

The streaming path uses FastAPI 0.135's native `EventSourceResponse` + `ServerSentEvent` from `fastapi.sse` (already in the installed package). The `ollama.AsyncClient` (v0.6.1 installed) provides `async def chat(stream=True)` returning an `AsyncIterator[ChatResponse]` — each chunk has a `message.content` token fragment. OpenAI async streaming follows the same `async for chunk in client.chat.completions.create(stream=True)` pattern.

**Primary recommendation:** Use LlamaIndex PGVectorStore with `hybrid_search=True` for retrieval, `VectorStoreQueryMode.HYBRID` for the retriever, and `customize_query_fn` for pre-retrieval boundary injection. Use `fastapi.sse.EventSourceResponse` + `ServerSentEvent` for streaming. Follow the extraction/embedding provider pattern for ConversationProvider.

---

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Session persistence (create/list/get) | API / Backend | Database / Storage | Server-side DB; boundary and character locked at creation |
| Message storage (append/read) | Database / Storage | API / Backend | Append-only writes; read for history replay |
| Hybrid retrieval (vector + text) | API / Backend | Database / Storage | LlamaIndex orchestrates; PostgreSQL executes |
| Boundary enforcement (SQL WHERE) | Database / Storage | API / Backend | Hard filter in SQL; code enforces pre- and post-retrieval |
| Prompt construction | API / Backend | — | Assembles persona + context + history per-turn |
| LLM call + streaming | API / Backend | — | Ollama/OpenAI call; streaming response propagated |
| SSE token forwarding | API / Backend | Frontend Server (SSR) | FastAPI yields SSE chunks; Next.js fetch() reads ReadableStream |

---

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| fastapi | 0.135.3 (installed) | SSE streaming, router, Depends | Already in project; 0.135 adds native `fastapi.sse` module |
| ollama | 0.6.1 (installed) | `AsyncClient().chat(stream=True)` for LLM generation | Project-established pattern (D-03) |
| sqlalchemy | 2.0.49 (installed) | ORM for conversation_session + conversation_message | Project-established pattern |
| llama-index-vector-stores-postgres | 0.8.x (installed) | PGVectorStore with `hybrid_search=True` | Phase 9 established; hybrid search built-in |
| llama-index-core | 0.14.x (installed) | VectorStoreIndex, VectorIndexRetriever, VectorStoreQueryMode | Phase 9 established |
| alembic | 1.18.x (installed) | Migration for new conversation tables | Project-established pattern |

[VERIFIED: .venv/lib/python3.12/site-packages/ directory listing]

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| tiktoken | 0.12.0 (installed) | Token counting for 4096-token history budget | D-02 budget enforcement |
| pytest-asyncio | 1.3.0 (installed) | Async test support | Testing streaming generator logic |
| httpx | 0.28.1 (installed) | AsyncClient in tests | Already available for async test fixtures |

[VERIFIED: .venv site-packages directory listing]

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `fastapi.sse.EventSourceResponse` | Raw `StreamingResponse` with `text/event-stream` | EventSourceResponse is cleaner, handles encoding; raw is more portable but more boilerplate |
| `customize_query_fn` for boundary | Post-retrieval Python filter only | Post-only misses the "pre-retrieval SQL WHERE" requirement in D-05; both needed |
| LlamaIndex hybrid retriever | Raw SQLAlchemy hybrid query | LlamaIndex already set up; raw SQL hybrid is possible but bypasses established pattern |

**Installation:** No new packages needed — all dependencies already installed.

---

## Architecture Patterns

### System Architecture Diagram

```
POST /api/projects/{id}/conversations            -- create session
 |
 +-> ConversationRepository.create_session()
      stores: project_id, character_record_id, chronological_boundary, title=None

POST /api/projects/{id}/conversations/{sid}/messages   -- send message + stream response
 |
 +-> Load session (validate project + session belong together)
 +-> Append user message to conversation_message
 +-> ConversationService.stream_turn()
      |
      +-- 1. BoundaryRetriever.retrieve(query, boundary, revision_id)
      |        |
      |        +-- Query narrative_record WHERE chronological_order <= boundary
      |        |    returns: set of canonical_names/section_labels in boundary
      |        +-- PGVectorStore(hybrid_search=True) + VectorStoreQueryMode.HYBRID
      |        |    with customize_query_fn injecting metadata WHERE clause
      |        +-- Post-retrieval filter: drop any chunk where section implies out-of-boundary
      |        returns: list[ChunkText]
      |
      +-- 2. PromptBuilder.build_messages(session, history, context_chunks, character)
      |        system:  "{character.name} persona + graceful ignorance instruction"
      |        context: retrieved chunks as injected knowledge
      |        history: last N turns within 4096-token budget (tiktoken counted)
      |        user:    current message
      |
      +-- 3. ConversationProvider.stream_chat(messages)
      |        OllamaConversationProvider: AsyncClient().chat(stream=True)
      |        async for chunk -> yield token fragment
      |
      +-- 4. SSE yield loop
               yield ServerSentEvent(data={"token": fragment})  per token
               yield ServerSentEvent(event="done", data={})     on completion
               yield ServerSentEvent(event="error", data={"detail": ...})  on error
               Append accumulated assistant message to conversation_message

GET /api/projects/{id}/conversations             -- list sessions
GET /api/projects/{id}/conversations/{sid}       -- get session + messages
DELETE /api/projects/{id}/conversations/{sid}    -- delete session
```

### Recommended Project Structure

```
services/api/app/
├── api/
│   └── conversations.py          # Router: session CRUD + streaming message endpoint
├── repositories/
│   └── conversations.py          # SQLAlchemy CRUD for conversation_session/message
├── services/
│   └── conversation/
│       ├── __init__.py
│       ├── config.py             # ConversationConfig (mirrors EmbeddingConfig pattern)
│       ├── base.py               # ConversationProvider Protocol + get_conversation_provider()
│       ├── ollama_provider.py    # OllamaConversationProvider
│       ├── openai_provider.py    # OpenAIConversationProvider
│       ├── retrieval.py          # BoundaryRetriever (hybrid search + boundary filter)
│       └── prompt.py             # PromptBuilder (persona + context + history assembly)
├── schemas/
│   └── conversations.py          # Pydantic request/response schemas
└── db/
    └── models.py                 # Add ConversationSession + ConversationMessage models
alembic/versions/
└── 0004_conversation_tables.py   # New migration
```

### Pattern 1: ConversationConfig (mirrors EmbeddingConfig)

**What:** Pydantic config loaded from env vars using same naming convention as embedding/extraction providers.
**When to use:** Every ConversationProvider construction.

```python
# Source: services/api/app/services/indexing/config.py (pattern cloned)
# services/api/app/services/conversation/config.py

from __future__ import annotations
import os
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

ConversationProviderName = Literal["ollama", "openai"]

class ConversationConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    provider: ConversationProviderName = "ollama"
    model: str = "llama3.2"
    base_url: str = Field(
        default="http://ollama:11434",
        validation_alias="baseUrl",
        serialization_alias="baseUrl",
    )
    num_ctx: int = 4096  # Ollama context window; tune based on RAM measurement
    allow_paid_provider: bool = Field(
        default=False,
        validation_alias="allowPaidProvider",
        serialization_alias="allowPaidProvider",
    )

    @model_validator(mode="after")
    def validate_provider_safety(self) -> "ConversationConfig":
        if self.provider == "openai" and not self.allow_paid_provider:
            raise ValueError("Paid providers require allowPaidProvider=true.")
        return self

def load_conversation_config() -> ConversationConfig:
    provider = os.getenv("STORYTELLER_CONVERSATION_PROVIDER", "ollama")
    allow_paid = provider == "openai"
    return ConversationConfig(
        provider=provider,
        model=os.getenv("STORYTELLER_CONVERSATION_MODEL", "llama3.2"),
        **{"baseUrl": os.getenv("STORYTELLER_CONVERSATION_BASE_URL", "http://ollama:11434")},
        **{"allowPaidProvider": allow_paid},
    )
```

[VERIFIED: cloned from services/api/app/services/indexing/config.py pattern]

### Pattern 2: Ollama Async Streaming

**What:** `ollama.AsyncClient().chat()` with `stream=True` returns an `AsyncIterator[ChatResponse]`. Each `ChatResponse` has `.message.content` (token fragment). When `.done` is True, streaming is complete.
**When to use:** OllamaConversationProvider.stream_chat()

```python
# Source: ollama 0.6.1 installed package — _client.py AsyncClient.chat()
# services/api/app/services/conversation/ollama_provider.py

import ollama
from collections.abc import AsyncIterator

class OllamaConversationProvider:
    @property
    def provider_name(self) -> str:
        return "ollama"

    async def stream_chat(
        self,
        messages: list[dict],
        config: "ConversationConfig",
    ) -> AsyncIterator[str]:
        client = ollama.AsyncClient(host=config.base_url)
        async for chunk in await client.chat(
            model=config.model,
            messages=messages,
            stream=True,
            options=ollama.Options(num_ctx=config.num_ctx),
        ):
            token = chunk.message.content
            if token:
                yield token
```

[VERIFIED: ollama._client.py AsyncClient.chat() signature; ollama._types.Options.num_ctx field]

### Pattern 3: FastAPI SSE Streaming Endpoint

**What:** FastAPI 0.135 native `EventSourceResponse` + `ServerSentEvent` from `fastapi.sse`. Path operation yields `ServerSentEvent` objects. Framework handles SSE encoding automatically.
**When to use:** `POST /api/projects/{id}/conversations/{sid}/messages`

```python
# Source: fastapi.sse module (0.135.3 installed)
# services/api/app/api/conversations.py

from fastapi import APIRouter
from fastapi.sse import EventSourceResponse, ServerSentEvent

router = APIRouter(prefix="/api/projects", tags=["conversations"])

@router.post(
    "/{project_id}/conversations/{session_id}/messages",
    response_class=EventSourceResponse,
)
async def send_message(
    project_id: UUID,
    session_id: UUID,
    body: MessageSendRequest,
    session: Session = Depends(get_session),
) -> EventSourceResponse:
    # validate session belongs to project
    # persist user message
    # run retrieval + prompt build
    async def generate():
        try:
            async for token in provider.stream_chat(messages, config):
                yield ServerSentEvent(data={"token": token})
            # persist accumulated assistant message
            yield ServerSentEvent(event="done", data={})
        except Exception as exc:
            yield ServerSentEvent(event="error", data={"detail": str(exc)})

    return EventSourceResponse(generate())
```

[VERIFIED: fastapi.sse module source at .venv/lib/python3.12/site-packages/fastapi/sse.py]

### Pattern 4: Hybrid Retrieval with Boundary Enforcement

**What:** Two-step approach. Step 1: SQL WHERE on `narrative_record` to identify what events are in boundary. Step 2: PGVectorStore with `hybrid_search=True` + `VectorStoreQueryMode.HYBRID` for recall improvement. Post-retrieval filter drops chunks belonging to out-of-boundary sections.

**Key insight:** `chronological_order` is on `narrative_record` (events), NOT stored in the LlamaIndex chunk metadata. The chunk metadata only has `chunk_index`, `char_offset_start`, `char_offset_end`, `section_label`. There is no direct FK link from chunk to event. The practical approach for D-05 is:

- **Pre-retrieval:** Query narrative_record for events with `chronological_order <= boundary` — extract their `section_label` values.
- **Retrieval filter:** Use PGVectorStore `MetadataFilters` to only return chunks whose `section_label` is in the allowed set (if section labels are granular enough).
- **Post-retrieval (belt):** Drop any retrieved chunk that is unambiguously associated with events beyond boundary.

Alternatively — and more reliably — simply perform hybrid retrieval without boundary filter at the vector level, then post-filter retrieved chunks by checking if their `section_label` appears in the allowed set. This is simpler and satisfies D-05's "belt-and-suspenders" by having the SQL WHERE on `narrative_record` as the pre-step and Python filtering as the post-step.

```python
# services/api/app/services/conversation/retrieval.py
# [VERIFIED: PGVectorStore.from_params() hybrid_search parameter; VectorIndexRetriever params]

from llama_index.core import VectorStoreIndex
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.core.indices.vector_store.retrievers.retriever import VectorIndexRetriever
from llama_index.core.vector_stores.types import VectorStoreQueryMode

def build_hybrid_vector_store(db_url: str, revision_id: str, embed_dim: int) -> PGVectorStore:
    # hybrid_search=True creates text_search_tsv computed column (tsvector)
    return PGVectorStore.from_params(
        ...,
        table_name=f"story_chunk_{revision_id.replace('-', '_')}",
        embed_dim=embed_dim,
        hybrid_search=True,
        text_search_config="english",
        hnsw_kwargs={"hnsw_ef_search": 40, "hnsw_dist_method": "vector_cosine_ops"},
    )

async def retrieve_bounded_context(
    query: str,
    boundary: int,
    revision_id: str,
    project_id: UUID,
    db_session: Session,
    embedding_config: EmbeddingConfig,
    top_k: int = 5,
) -> list[str]:
    # Pre-retrieval: get section_labels of events within boundary
    allowed_sections = _get_allowed_sections(db_session, project_id, boundary)

    # Hybrid retrieval
    vector_store = build_hybrid_vector_store(...)
    index = VectorStoreIndex.from_vector_store(vector_store, embed_model=embed_model)
    retriever = VectorIndexRetriever(
        index=index,
        similarity_top_k=top_k * 2,  # over-fetch, then post-filter
        vector_store_query_mode=VectorStoreQueryMode.HYBRID,
        sparse_top_k=top_k * 2,
    )
    nodes = retriever.retrieve(query)

    # Post-retrieval boundary filter
    return [
        n.node.text for n in nodes
        if _is_within_boundary(n.node.metadata.get("section_label"), allowed_sections)
    ][:top_k]
```

[VERIFIED: PGVectorStore base.py hybrid_search flow; VectorIndexRetriever parameter names; chunk metadata fields from chunker.py]

### Pattern 5: ORM Models for Conversation Tables

**What:** SQLAlchemy 2.x mapped_column style, UUID PKs, TimestampMixin — matching existing models.py conventions.

```python
# services/api/app/db/models.py additions
# [VERIFIED: existing model patterns in models.py]

class ConversationSession(Base, TimestampMixin):
    __tablename__ = "conversation_session"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    character_record_id: Mapped[UUID] = mapped_column(
        ForeignKey("narrative_record.id", ondelete="CASCADE")
    )
    chronological_boundary: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)

    project: Mapped["Project"] = relationship()
    character: Mapped["NarrativeRecord"] = relationship()
    messages: Mapped[list["ConversationMessage"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.created_at",
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_message"
    __table_args__ = (
        CheckConstraint(
            "role in ('user', 'assistant')",
            name="ck_conversation_message_role",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversation_session.id", ondelete="CASCADE")
    )
    role: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    session: Mapped["ConversationSession"] = relationship(back_populates="messages")
```

[VERIFIED: models.py conventions — UUID PKs, TimestampMixin, mapped_column, CheckConstraint style]

### Pattern 6: Token Budget Enforcement (D-02)

**What:** Use tiktoken to count tokens; include as many recent turns as fit under 4096-token budget; oldest trimmed first.

```python
# services/api/app/services/conversation/prompt.py
# [VERIFIED: tiktoken 0.12.0 available in venv]

import tiktoken

_enc = tiktoken.get_encoding("cl100k_base")  # compatible with llama3 family

def _count_tokens(text: str) -> int:
    return len(_enc.encode(text))

def build_history_within_budget(
    messages: list["ConversationMessage"],
    budget: int = 4096,
) -> list[dict]:
    """Return most-recent messages that fit within token budget. Oldest trimmed first."""
    result = []
    used = 0
    for msg in reversed(messages):
        tokens = _count_tokens(msg.content) + 4  # ~4 overhead per message
        if used + tokens > budget:
            break
        result.append({"role": msg.role, "content": msg.content})
        used += tokens
    return list(reversed(result))
```

[VERIFIED: tiktoken installed at 0.12.0; cl100k_base encoding supports llama3 tokenizer approximately]

### Pattern 7: Graceful Ignorance (CONV-06)

**What:** System prompt instructs the character to deflect in-persona when no relevant context is retrieved. The service detects empty retrieval and appends a context note.

```python
# [ASSUMED] — phrasing is Claude's discretion per CONTEXT.md

SYSTEM_PROMPT_TEMPLATE = """You are {character_name}. {character_summary}

Stay in character at all times. Speak as {character_name} would speak.
You only know what you have personally experienced up to this point in the story.
If asked about something you have no knowledge of, say so in character — use phrases
like "I'm afraid I don't know of such a thing" or "That is beyond my knowledge" rather
than confabulating or breaking character. Never acknowledge being an AI or a fictional character.

{context_section}"""

EMPTY_CONTEXT_NOTE = (
    "You have no specific recollections relevant to this topic. "
    "Respond with an in-character acknowledgement of ignorance."
)
```

### Anti-Patterns to Avoid

- **Storing boundary in message rows:** Boundary is locked at session level (D-04). Do NOT store it per-message — it wastes space and enables drift.
- **Blocking async from sync session generator:** The existing `get_session()` yields a sync Session. For the streaming endpoint, use `run_in_executor` or separate the DB operations from the stream. DB writes (append message) should happen before and after streaming, not during the async generator.
- **Using EventSource (client-side SSE):** STATE.md confirms `fetch() ReadableStream` on frontend, not `EventSource`. This means `EventSourceResponse` is the right server-side choice; the frontend does NOT auto-reconnect.
- **Running vector search during async generator:** Retrieval is sync (LlamaIndex uses sync SQLAlchemy). Do retrieval BEFORE starting the async generator. Only the LLM call goes inside the generator.
- **Enabling hybrid_search on existing non-hybrid index:** Existing story_chunk tables were created without `hybrid_search=True` (text_search_tsv column absent). The new PGVectorStore for conversation retrieval must either re-create the table with hybrid=True OR use raw SQL for the tsvector column. See critical finding below.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| SSE encoding/framing | Custom `data: ...\n\n` string builder | `fastapi.sse.EventSourceResponse` + `ServerSentEvent` | FastAPI 0.135 has native SSE with correct encoding, keep-alive pings (15s interval), multiline data handling |
| Token counting | Custom word-count heuristic | `tiktoken` (already installed, cl100k_base) | Accurate token counts for Ollama/OpenAI models; approximate for llama3 but far better than character counting |
| Hybrid search merge/dedup | Custom result merging | LlamaIndex `_dedup_results()` internal to PGVectorStore | PGVectorStore already does dense+sparse merge and deduplication in `_hybrid_query()` |
| Provider switch logic | Custom if/else in endpoint | `get_conversation_provider()` factory (pattern from `get_embedding_provider`) | Established pattern keeps providers swappable without touching endpoint code |
| History truncation | Custom token estimator | tiktoken with fixed encoding | Deterministic; avoids context overflow errors at LLM call time |

**Key insight:** Every hard sub-problem in this phase (SSE, token budget, hybrid search merge) is already solved by installed libraries — the work is wiring them together following established project patterns.

---

## Critical Finding: Hybrid Search Requires Table Re-creation

The story_chunk tables created in Phase 9 were built with `hybrid_search=False` (PGVectorStore default). This means they **do not have the `text_search_tsv` computed column**. Enabling `hybrid_search=True` on an existing table will fail — PGVectorStore attempts `CREATE TABLE` but the table already exists without the tsvector column.

**Verification:** The chunker metadata (`chunk_index`, `char_offset_start`, `char_offset_end`, `section_label`) does not include `chronological_order`, confirming boundaries must be enforced via the `narrative_record` table join.

**Resolution options:**
1. **Re-run indexing with `hybrid_search=True`** — drop and re-create story_chunk tables (this is what `drop_revision_index()` + a fresh index run would do). Requires new active revision.
2. **Add tsvector column via Alembic** — `ALTER TABLE data_story_chunk_{rev} ADD COLUMN text_search_tsv TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', text)) STORED`. Drawback: revision IDs are dynamic, so migration must query for existing tables.
3. **Bypass LlamaIndex for full-text search** — run a separate raw SQL `to_tsquery` query against the existing chunk tables, merge with vector results manually. Avoids table schema change.

**Recommended approach (Claude's discretion):** Option 3 — raw SQL full-text search merged with LlamaIndex vector results. This avoids schema migration complexity and works with existing tables. The raw SQL approach mirrors what PGVectorStore `_hybrid_query` does internally.

[VERIFIED: PGVectorStore base.py lines 170-230 confirm hybrid_search flag controls column creation; chunker.py confirms no chronological_order in chunk metadata]

---

## Common Pitfalls

### Pitfall 1: Sync DB session in async streaming generator

**What goes wrong:** The existing `get_session()` creates a sync SQLAlchemy Session. If you try to use it inside an `async def generate()` generator for streaming, you will deadlock or get session-expired errors when the generator resumes after an await.

**Why it happens:** SQLAlchemy sync sessions are not thread-safe and not async-compatible. Inside an async generator that yields tokens, the event loop may switch tasks between yields.

**How to avoid:** Separate the DB work into two sync phases — (1) before streaming starts: load session, append user message, run retrieval; (2) after generator exhausts: append assistant message. Use a separate DB session call for the post-streaming write, or pass the accumulated content back to the caller after `async for` completes.

**Warning signs:** `DetachedInstanceError`, `sqlalchemy.exc.InvalidRequestError`, or silent message loss.

### Pitfall 2: Boundary enforcement with NULL chronological_order

**What goes wrong:** Events extracted before Phase 10 arc extraction may have `chronological_order = NULL`. A WHERE clause `chronological_order <= boundary` silently excludes NULL rows in PostgreSQL (NULL comparisons return NULL, not TRUE).

**Why it happens:** `narrative_record.chronological_order` is nullable (see models.py). Arc extraction assigns values, but only after processing runs.

**How to avoid:** In the boundary filter query, handle NULLs explicitly: `WHERE chronological_order IS NOT NULL AND chronological_order <= boundary` OR treat NULL as "always include" depending on product intent. If NULLs mean "unordered" (not yet processed), safest is to exclude them to prevent unknown-boundary content leaking.

**Warning signs:** Character knows about events that were never arc-extracted.

### Pitfall 3: Streaming endpoint not concurrency-safe

**What goes wrong:** FastAPI's default Uvicorn worker handles concurrent requests in one thread using asyncio. A long-blocking sync call (e.g., LlamaIndex retrieval using sync SQLAlchemy) inside an async endpoint blocks the entire event loop.

**Why it happens:** The `VectorStoreIndex.as_retriever().retrieve()` call is synchronous. If called directly in an `async def` endpoint, it blocks the event loop during retrieval.

**How to avoid:** Use `asyncio.get_event_loop().run_in_executor(None, retriever.retrieve, query)` to offload sync retrieval to a thread pool, or use `anyio.to_thread.run_sync()`. This keeps other endpoints responsive during streaming (success criterion 1).

**Warning signs:** Other API endpoints become unresponsive while a conversation is streaming.

### Pitfall 4: SSE mid-stream error handling

**What goes wrong:** If the LLM call fails mid-stream (e.g., Ollama goes down), the generator raises an exception. The SSE connection is already open — the HTTP 200 is already sent. The client will see a truncated stream, not an error HTTP status.

**Why it happens:** HTTP status is sent before the generator starts (on EventSourceResponse creation). Errors after the first yield cannot change the status code.

**How to avoid:** Wrap the generator body in `try/except`. On exception, `yield ServerSentEvent(event="error", data={"detail": str(exc)})` before returning. The client must listen for `event: error` SSE events and handle them.

**Warning signs:** Frontend shows partial or no response with no error indicator.

### Pitfall 5: Character record FK must point to character-type NarrativeRecord

**What goes wrong:** `conversation_session.character_record_id` FK points to `narrative_record.id`. If the supplied ID belongs to a non-character record (event, location), the session will be semantically wrong but the DB will accept it (no type CHECK on FK).

**Why it happens:** `narrative_record.record_type` is not enforced at the FK level — it's a text column with no DB constraint linking to session FK.

**How to avoid:** Validate in the repository layer: `session.get(NarrativeRecord, character_record_id)` then assert `.record_type == 'character'` before creating the session. Return 422 if not.

---

## Code Examples

### Creating a ConversationSession (repository pattern)

```python
# services/api/app/repositories/conversations.py
# [VERIFIED: pattern from repositories/arcs.py]

from uuid import UUID, uuid4
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app.db.models import ConversationSession, ConversationMessage

def create_session(
    db: Session,
    *,
    project_id: UUID,
    character_record_id: UUID,
    chronological_boundary: int,
    title: str | None = None,
) -> ConversationSession:
    session = ConversationSession(
        id=uuid4(),
        project_id=project_id,
        character_record_id=character_record_id,
        chronological_boundary=chronological_boundary,
        title=title,
    )
    db.add(session)
    db.flush()
    return session

def append_message(
    db: Session,
    *,
    session_id: UUID,
    role: str,
    content: str,
) -> ConversationMessage:
    msg = ConversationMessage(
        id=uuid4(),
        session_id=session_id,
        role=role,
        content=content,
    )
    db.add(msg)
    db.flush()
    return msg

def get_session_with_messages(
    db: Session,
    *,
    project_id: UUID,
    session_id: UUID,
) -> ConversationSession | None:
    return db.execute(
        select(ConversationSession)
        .options(selectinload(ConversationSession.messages))
        .where(ConversationSession.id == session_id)
        .where(ConversationSession.project_id == project_id)
    ).scalar_one_or_none()
```

### Alembic Migration Pattern (follows 0003_arc_data_foundation.py)

```python
# alembic/versions/0004_conversation_tables.py
# [VERIFIED: migration pattern from 0003_arc_data_foundation.py]

revision = "0004_conversation_tables"
down_revision = "0003_arc_data_foundation"

def upgrade() -> None:
    op.create_table(
        "conversation_session",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("project_id", pg.UUID(as_uuid=True),
                  sa.ForeignKey("project.id", ondelete="CASCADE"), nullable=False),
        sa.Column("character_record_id", pg.UUID(as_uuid=True),
                  sa.ForeignKey("narrative_record.id", ondelete="CASCADE"), nullable=False),
        sa.Column("chronological_boundary", sa.Integer(), nullable=False),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_conversation_session_project_id",
                    "conversation_session", ["project_id"])
    op.create_index("ix_conversation_session_character_record_id",
                    "conversation_session", ["character_record_id"])

    op.create_table(
        "conversation_message",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("session_id", pg.UUID(as_uuid=True),
                  sa.ForeignKey("conversation_session.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("role in ('user', 'assistant')",
                           name="ck_conversation_message_role"),
    )
    op.create_index("ix_conversation_message_session_id",
                    "conversation_message", ["session_id"])
```

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Raw `StreamingResponse` for SSE | `fastapi.sse.EventSourceResponse` + `ServerSentEvent` | FastAPI 0.115+ | Native SSE with keep-alive; no manual `data: ...\n\n` encoding |
| `sse-starlette` third-party package | `fastapi.sse` (built-in) | FastAPI 0.135 | One less dependency; same functionality |
| LlamaIndex `ServiceContext` (deprecated) | `Settings` global config | LlamaIndex 0.10+ | `Settings.llm = None` already used in chunker.py |
| PGVectorStore sync-only | PGVectorStore async methods (`_aquery_with_score`, `_async_hybrid_query`) | 0.8.x | Async retrieval available but not yet used in project |

**Deprecated/outdated:**
- `llama_index.core.ServiceContext`: Replaced by `Settings`; already handled in chunker.py
- `EventSource` (browser API) for POST endpoints: Not supported by EventSource spec; project uses `fetch()` ReadableStream per STATE.md

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | tiktoken cl100k_base is a reasonable approximation for llama3 token counts | Pattern 6 | Token budget may be slightly off; llama3 uses a different tokenizer. Actual count could be 5-10% different. Low risk — 4096 has enough headroom. |
| A2 | Graceful ignorance phrasing in system prompt template | Pattern 7 | Wrong tone or too verbose — planner should treat wording as a starting point, not final |
| A3 | `character_record_id` FK should reference `narrative_record` (not `curated_record`) | ORM model | If Phase 14 UI uses `curated_record` IDs to identify characters, FK must change. STATE.md does not clarify which ID the frontend will send. |

---

## Open Questions (RESOLVED)

1. **Which character record ID does Phase 14 pass: `narrative_record.id` or `curated_record.id`?**
   - What we know: CONTEXT.md D-07 says `character_record_id` but doesn't specify which table. Both `narrative_record` and `curated_record` can represent characters.
   - What's unclear: Phase 14 will start a conversation from the character detail page — that page uses `curated_record` IDs in URLs (per exploration API).
   - Recommendation: Use `curated_record.id` for `character_record_id` FK in `conversation_session`. The curated record has the canonical_name and summary needed for the persona prompt. Add this as a clarification for the planner.
   - **RESOLVED:** Use `curated_record.id`. Plan 13-02 Task 1 creates the FK on `conversation_session.character_record_id` pointing to `curated_record.id`; `build_messages()` accesses `session.character.canonical_name` and `session.character.summary` via the `CuratedRecord` relationship.

2. **Can existing story_chunk tables support hybrid search without re-indexing?**
   - What we know: Existing tables lack the `text_search_tsv` column. Option 3 (raw SQL full-text merged with vector) avoids re-indexing.
   - Recommendation: Implement raw SQL full-text search side-by-side with vector search; merge and dedup in Python. Document this as the RETR-01 implementation approach.
   - **RESOLVED:** Option 3 (raw SQL full-text search merged with vector results in Python). Plan 13-04 Task 1 implements this approach — a separate `to_tsquery` query against existing chunk tables merged with LlamaIndex vector results, avoiding any schema migration.

3. **How should the boundary relate to `chronological_order` values that are project-relative integers?**
   - What we know: `chronological_order` is an integer set by arc extraction (1-based, incremented per event). Boundary is stored as an integer in `conversation_session`.
   - What's unclear: The UI must present meaningful boundary options. Whether boundary = max `chronological_order` of a specific event, or a scalar the user types, is a Phase 14 concern — Phase 13 just needs to store and filter by it.
   - Recommendation: Accept any integer as boundary; enforced via `WHERE chronological_order <= boundary`.
   - **RESOLVED:** Phase 14 concern only. Phase 13 accepts any integer as boundary and passes it through directly via `WHERE chronological_order <= boundary`. No conversion or validation beyond `ge=0` on the schema field.

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| ollama Python package | Conversation LLM calls | Yes | 0.6.1 | — |
| fastapi.sse module | SSE streaming | Yes | 0.135.3 | Raw StreamingResponse |
| tiktoken | Token budget (D-02) | Yes | 0.12.0 | — |
| pytest-asyncio | Async tests | Yes | 1.3.0 | — |
| PostgreSQL (pgvector) | Vector store | Available when Docker Compose running | pg18+pgvector | SQLite (tests only) |
| Ollama service | LLM generation | Available when Docker Compose running | — | Mock in tests |

[VERIFIED: .venv/lib/python3.12/site-packages/ directory listing]

---

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 8.4.2 |
| Config file | `services/api/pyproject.toml` (`[tool.pytest.ini_options]`) |
| Quick run command | `cd services/api && python -m pytest tests/api/test_conversations.py tests/repositories/test_conversations.py -x` |
| Full suite command | `cd services/api && python -m pytest tests/ -x` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| CONV-04 | Session creation stores chronological_boundary; subsequent turns use it | unit | `pytest tests/repositories/test_conversations.py::test_session_boundary_stored -x` | Wave 0 |
| CONV-05 | Retrieved context only includes events within boundary | unit | `pytest tests/services/test_conversation_retrieval.py::test_boundary_filters_context -x` | Wave 0 |
| CONV-06 | Empty retrieval yields in-persona ignorance phrase in response | unit | `pytest tests/services/test_conversation_prompt.py::test_graceful_ignorance_phrase -x` | Wave 0 |
| CONV-07 | Session persisted; subsequent GET returns session with messages | unit | `pytest tests/api/test_conversations.py::test_session_persisted_after_message -x` | Wave 0 |
| CONV-08 | GET /conversations lists all sessions for project | unit | `pytest tests/api/test_conversations.py::test_list_sessions_for_project -x` | Wave 0 |
| RETR-01 | Hybrid search returns results not found by vector-only (canary keyword test) | unit | `pytest tests/services/test_conversation_retrieval.py::test_hybrid_recall_improvement -x` | Wave 0 |
| RETR-02 | Event past boundary never appears in retrieved context | unit | `pytest tests/services/test_conversation_retrieval.py::test_canary_event_excluded -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `cd services/api && python -m pytest tests/api/test_conversations.py tests/repositories/test_conversations.py tests/services/test_conversation_retrieval.py tests/services/test_conversation_prompt.py -x`
- **Per wave merge:** `cd services/api && python -m pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps

- [ ] `tests/api/test_conversations.py` — covers CONV-07, CONV-08
- [ ] `tests/repositories/test_conversations.py` — covers CONV-04
- [ ] `tests/services/test_conversation_retrieval.py` — covers CONV-05, RETR-01, RETR-02
- [ ] `tests/services/test_conversation_prompt.py` — covers CONV-06
- [ ] `tests/services/__init__.py` — likely exists, verify

---

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | Auth deferred per project pattern |
| V3 Session Management | partial | Server-side sessions are ID-referenced; no auth token yet — same pattern as existing endpoints |
| V4 Access Control | no | Ownership enforcement deferred (same accepted risk as T-09-03-04) |
| V5 Input Validation | yes | Query string: max_length on user message content; boundary: integer validation; character_record_id: UUID format |
| V6 Cryptography | no | No key material |

### Known Threat Patterns for FastAPI + LLM streaming

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Prompt injection via user message | Tampering | System prompt position (role: system) is authoritative; user content injected as role: user. Ollama/OpenAI treat roles separately. |
| Oversized user message causing slow embedding + LLM call | DoS | `max_length` field validator on message content (e.g., 2000 chars) — mirrors retrieval.py `max_length=1000` |
| SSE connection held open indefinitely | DoS | Ollama `num_predict` cap on response length; client-side timeout in Phase 14 |
| Out-of-boundary canary in context (spoiler leak) | Information Disclosure | D-05 belt-and-suspenders: SQL WHERE + post-retrieval Python filter |

---

## Sources

### Primary (HIGH confidence)
- `services/api/.venv/lib/python3.12/site-packages/fastapi/sse.py` — EventSourceResponse, ServerSentEvent, format_sse_event, ServerSentEvent.data
- `services/api/.venv/lib/python3.12/site-packages/ollama/_client.py` — AsyncClient.chat() signature, stream=True, AsyncIterator[ChatResponse]
- `services/api/.venv/lib/python3.12/site-packages/ollama/_types.py` — Options.num_ctx field
- `services/api/.venv/lib/python3.12/site-packages/llama_index/vector_stores/postgres/base.py` — PGVectorStore hybrid_search parameter, _hybrid_query, text_search_tsv computed column, customize_query_fn
- `services/api/.venv/lib/python3.12/site-packages/llama_index/core/indices/vector_store/retrievers/retriever.py` — VectorIndexRetriever parameters: vector_store_query_mode, sparse_top_k
- `services/api/app/db/models.py` — ORM model conventions, TimestampMixin, UUID PK, existing tables
- `services/api/app/services/indexing/config.py` — EmbeddingConfig pattern to clone
- `services/api/app/services/indexing/chunker.py` — chunk metadata keys (confirms no chronological_order)
- `services/api/app/api/arcs.py` — Router + repository pattern to follow
- `services/api/app/main.py` — Router registration pattern
- `services/api/alembic/versions/0003_arc_data_foundation.py` — Alembic migration pattern

### Secondary (MEDIUM confidence)
- `services/api/pyproject.toml` — all installed package versions confirmed
- `services/api/tests/api/test_retrieval.py` — test pattern using `app.dependency_overrides`
- `services/api/tests/api/test_project_arcs.py` — integration test pattern with real session

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all packages verified against installed .venv
- Architecture: HIGH — patterns verified against existing codebase files
- Hybrid search boundary: HIGH — PGVectorStore source read directly; chunk metadata confirmed no chronological_order
- SSE streaming: HIGH — fastapi.sse module source read directly
- Pitfalls: HIGH for async/sync boundary; MEDIUM for prompt injection mitigations
- Graceful ignorance phrasing: LOW — Claude's discretion, content not verified

**Research date:** 2026-05-22
**Valid until:** 2026-06-22 (stable library versions; Ollama API unlikely to change)
