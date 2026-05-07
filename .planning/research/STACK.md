# Technology Stack — v1.1 Additions

**Project:** Narrative Intelligence Platform v1.1 (Story Arcs + Character Conversations)
**Researched:** 2026-05-07
**Scope:** NEW additions only. Existing v1.0 stack is validated and unchanged.

---

## Existing Stack (Do Not Re-Research)

Validated in production as of v1.0 (2026-04-22):

- **Backend:** FastAPI 0.135, SQLAlchemy 2.0.49, Alembic 1.18, psycopg 3.2, pgvector 0.4
- **AI/ML:** LlamaIndex core 0.14, llama-index-embeddings-ollama 0.9, llama-index-vector-stores-postgres 0.8, Ollama (llama3.2 model, nomic-embed-text embeddings)
- **Frontend:** Next.js 16.1 (Turbopack), React 19, Tailwind v4, shadcn, pnpm monorepo
- **Infra:** Docker Compose, PostgreSQL + pgvector

---

## What v1.1 Needs

Three new technical capabilities:

1. **Arc extraction** — structured-output LLM call during ingestion to auto-detect narrative arcs.
2. **Arc management CRUD** — new tables and standard FastAPI routes; no new libraries.
3. **Character conversations** — streaming SSE chat grounded in character knowledge, bounded by a `narrative_order` metadata filter on the existing LlamaIndex index.

---

## New Backend Dependency

### `ollama` Python library — `>=0.5,<0.7`

**Purpose:** Replaces hand-rolled `urllib` HTTP calls in `ollama_provider.py`. Required for two new capabilities: structured-output arc extraction and async streaming character conversations.

**Why add it now:**

The existing `OllamaExtractionProvider` posts raw JSON to `/api/generate` using Python stdlib `urllib` with `"format": "json"`. This works for batch extraction but has two problems for v1.1:

1. Arc extraction needs schema-constrained output — the model must return a specific `arcs: [{name, description, event_canonical_names}]` shape. The `format=<json-schema>` parameter (available since Ollama v0.5.0, released December 2024) enforces this at the Ollama level, eliminating manual JSON parsing and schema coercion. The `ollama` Python library exposes this directly as `format=ArcEnvelope.model_json_schema()`.

2. Character conversations need token-by-token streaming. Consuming Ollama's NDJSON streaming format correctly in asyncio without the official client is non-trivial. `ollama.AsyncClient().chat(stream=True)` returns a proper `AsyncIterator[ChatResponse]` that pipes directly into FastAPI's SSE generator.

**Version:** `>=0.5,<0.7`. Version 0.5.0 introduced `format=<json-schema>` structured outputs. Latest as of research: 0.6.2. The 0.6.x series adds tool/web-search features not needed here — pinning below 0.7 avoids pulling in unneeded transitive changes.

```toml
# pyproject.toml — single new line
"ollama>=0.5,<0.7",
```

**Usage for arc extraction (sync, inside ingestion pipeline):**

```python
import ollama
from pydantic import BaseModel

class ArcRecord(BaseModel):
    name: str
    description: str
    event_canonical_names: list[str]

class ArcExtractionEnvelope(BaseModel):
    arcs: list[ArcRecord]

client = ollama.Client(host=config.base_url)
response = client.chat(
    model=config.model,
    messages=[{"role": "user", "content": arc_prompt}],
    format=ArcExtractionEnvelope.model_json_schema(),
    options={"temperature": 0},
)
parsed = ArcExtractionEnvelope.model_validate_json(response.message.content)
```

**Usage for conversation streaming (async):**

```python
from ollama import AsyncClient

async def stream_tokens(messages: list[dict]) -> AsyncIterator[str]:
    client = AsyncClient(host=config.base_url)
    async for chunk in await client.chat(model=config.model, messages=messages, stream=True):
        if chunk.message.content:
            yield chunk.message.content
```

Confidence: HIGH — confirmed via official Ollama structured outputs docs and ollama-python GitHub README.

---

## No New Dependency: SSE Streaming

FastAPI 0.135 (already pinned in pyproject.toml) ships built-in `EventSourceResponse` and `ServerSentEvent` importable from `fastapi.sse`. This covers the streaming conversation endpoint with no additional package.

```python
from fastapi.sse import EventSourceResponse, ServerSentEvent

@router.post("/api/projects/{project_id}/conversations/stream")
async def stream_conversation(project_id: str, body: ConversationRequest):
    async def generator():
        async for token in conversation_service.stream(body):
            yield ServerSentEvent(data=json.dumps({"token": token}))
        yield ServerSentEvent(event="done", data="{}")
    return EventSourceResponse(generator())
```

FastAPI's built-in implementation serializes on the Rust side and sends automatic 15-second keep-alive pings, which prevents proxy timeouts during long llama3.2 generations. Confidence: MEDIUM — confirmed by FastAPI changelog and community reports; built-in added in 0.135.0.

---

## No New Dependency: Arc Management CRUD

Arc management (create, rename, assign events, delete) is standard SQLAlchemy + Alembic + FastAPI. Two new tables:

- `story_arc` — `id`, `project_id`, `name`, `description`, `arc_type` (`auto_detected` | `user_defined`), `created_at`, `updated_at`
- `arc_event_link` — `arc_id`, `narrative_record_id`, `position` (ordering within arc)

One new Alembic migration, new repository, new router. No new Python packages.

---

## Existing Dependencies Used in New Ways

### LlamaIndex MetadataFilters — knowledge boundary enforcement

**Package:** `llama-index-core>=0.14` (already installed)

**New usage:** The retrieval endpoint at `/api/projects/{id}/retrieval/search` already uses `index.as_retriever()`. For character conversations, add a `MetadataFilters` constraint to enforce the knowledge boundary — only retrieve story chunks from before or at the selected narrative moment:

```python
from llama_index.core.vector_stores import MetadataFilter, MetadataFilters, FilterOperator

filters = MetadataFilters(filters=[
    MetadataFilter(
        key="narrative_order",
        value=boundary_event_order,
        operator=FilterOperator.LTE,  # filter to chunks at or before this event
    )
])
retriever = index.as_retriever(similarity_top_k=8, filters=filters)
```

`FilterOperator.LTE` (`<=`) is confirmed supported in LlamaIndex's PGVectorStore integration. Confidence: MEDIUM.

**Required indexing change:** The existing `chunker.py` stores `chunk_index`, `char_offset_start`, `char_offset_end`, and `section_label` in node metadata. Arc boundary enforcement requires adding `narrative_order` (integer) to chunk metadata at index time. This is a change to `indexing/service.py`, not a new library. The `narrative_order` value is derived from event records ordered by their position in the story.

**Known limitation:** HNSW-indexed PGVector tables do not correctly apply metadata filters (LlamaIndex GitHub issue #9519). The project uses flat table indexing for small corpora, so this limitation does not apply. If the project migrates to HNSW for performance, this filter approach must be revisited. Confidence: MEDIUM.

### LlamaIndex ContextChatEngine — optional character persona grounding

**Package:** `llama-index-core>=0.14` (already installed)

`ContextChatEngine.from_defaults(retriever=filtered_retriever, system_prompt=persona_prompt)` provides a convenient abstraction for retrieval-augmented chat with injected context.

**Known issue:** `ContextChatEngine` with `stream_chat` discards the `system_prompt` parameter in some versions (GitHub issue #11777, March 2024). The workaround is to inject persona context via `prefix_messages` or build context directly into the prompt template.

**Recommended alternative if the issue reproduces:** Build the conversation message array directly and call `ollama.AsyncClient().chat()` without LlamaIndex's chat engine layer. This is more predictable for streaming and consistent with how extraction already works. The conversation service would construct:

1. System message: character persona (name, role, personality from `NarrativeRecord.attributes_json`)
2. System message: retrieved story chunks (from the metadata-filtered LlamaIndex retriever)
3. User/assistant messages: conversation history
4. User message: current question

This hybrid approach — use LlamaIndex for retrieval only, Ollama client for generation — avoids the chat engine abstraction entirely and removes the streaming system-prompt bug.

---

## Frontend — No New npm Packages

Character conversation UI consumes the SSE stream using the browser's native `EventSource` API or `fetch` with a `ReadableStream`. No new npm packages.

`EventSource` only supports GET requests. Since the conversation request body is non-trivial (character ID, boundary event ID, history), the recommended pattern is:

1. POST to `/api/projects/{id}/conversations` with the full request body → receive a short-lived `session_token`.
2. GET `/api/projects/{id}/conversations/{session_token}/stream` as an `EventSource`.

This avoids encoding large bodies in query strings and keeps the SSE endpoint as a standard GET. No library needed.

```typescript
// No new package — native EventSource API
const source = new EventSource(
  `/api/projects/${projectId}/conversations/${sessionToken}/stream`
)
source.onmessage = (e) => appendToken(JSON.parse(e.data).token)
source.addEventListener('done', () => source.close())
source.onerror = () => source.close()
```

---

## What NOT to Add

| Library | Why Not |
|---------|---------|
| `sse-starlette` | Redundant — FastAPI 0.135 ships `fastapi.sse.EventSourceResponse` built-in |
| `instructor` | Redundant — Ollama 0.5+ `format=<json-schema>` handles structured output natively |
| LangChain | Already using LlamaIndex; two competing orchestration layers with no benefit |
| `httpx` (direct) | The `ollama` library uses `httpx` internally; do not add it separately |
| Redis / Celery | Conversation sessions are stateless per request; no async task queue needed |
| WebSockets | SSE is sufficient for unidirectional LLM token streaming; WebSockets add bidirectional complexity not needed here |
| Sentence-transformers / sklearn | LLM-based arc grouping is consistent with existing extraction; embedding-based clustering adds ML dependencies for marginal gain |
| `pydantic-ai` | No agent orchestration needed; direct Ollama calls are sufficient |

---

## Updated pyproject.toml

```toml
dependencies = [
  "alembic>=1.18,<1.19",
  "fastapi>=0.135,<0.136",
  "llama-index-core>=0.14,<0.15",
  "llama-index-embeddings-ollama>=0.9,<1.0",
  "llama-index-embeddings-openai>=0.6,<0.7",
  "llama-index-vector-stores-postgres>=0.8,<0.9",
  "ollama>=0.5,<0.7",            # NEW — AsyncClient streaming + structured output for arcs
  "pgvector>=0.4,<0.5",
  "python-multipart>=0.0.20,<0.1",
  "psycopg[binary]>=3.2,<3.3",
  "pytest>=8.4,<8.5",
  "sqlalchemy>=2.0.49,<2.1",
  "uvicorn>=0.38,<0.39"
]
```

One new dependency. Everything else is existing packages used in new ways.

---

## Integration Point Map

| Capability | Library/API | Where in Codebase | Confidence |
|------------|-------------|-------------------|------------|
| Arc structured extraction | `ollama>=0.5` `format=<json-schema>` | New step in `ingestion_pipeline.py` after event extraction | HIGH |
| Streaming conversation endpoint | `fastapi.sse.EventSourceResponse` (built-in) | New router, e.g. `app/api/conversations.py` | MEDIUM |
| Ollama async token stream | `ollama.AsyncClient().chat(stream=True)` | New `services/conversation/` service | HIGH |
| Knowledge boundary filtering | `LlamaIndex MetadataFilter(operator=LTE)` on `narrative_order` | `indexing/service.py` (add metadata) + conversation retriever | MEDIUM |
| Character persona grounding | `ContextChatEngine` or direct Ollama messages | Conversation service | MEDIUM (system_prompt streaming bug risk; direct Ollama call preferred) |
| Arc CRUD | SQLAlchemy + Alembic migration | New `story_arc` + `arc_event_link` tables, new repository | HIGH |
| Frontend SSE | Native `EventSource` API | New conversation component | HIGH |

---

## Sources

- [Ollama Structured Outputs](https://docs.ollama.com/capabilities/structured-outputs) — `format=<json-schema>` confirmed, added in v0.5.0
- [ollama/ollama-python GitHub](https://github.com/ollama/ollama-python) — `AsyncClient` streaming pattern
- [ollama PyPI](https://pypi.org/project/ollama/) — version 0.6.2 current as of May 2026
- [FastAPI SSE built-in](https://fastapi.tiangolo.com/tutorial/server-sent-events/) — `fastapi.sse.EventSourceResponse` in 0.135+
- [LlamaIndex ContextChatEngine](https://docs.llamaindex.ai/en/stable/api_reference/chat_engines/context/) — `from_defaults` parameters
- [LlamaIndex MetadataFilters](https://docs.llamaindex.ai/en/v0.10.17/api/llama_index.core.vector_stores.MetadataFilters.html) — `FilterOperator.LTE` confirmed
- [LlamaIndex PGVector metadata filter bug](https://github.com/run-llama/llama_index/issues/9519) — HNSW limitation; flat tables unaffected
- [ContextChatEngine system_prompt streaming issue](https://github.com/run-llama/llama_index/issues/11777) — known bug, documented
