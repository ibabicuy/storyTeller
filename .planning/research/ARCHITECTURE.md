# Architecture: Arc Extraction + Character Conversations

**Domain:** Narrative Intelligence Platform — v1.1 Story Arcs & Character Conversations
**Researched:** 2026-05-07
**Confidence:** HIGH — all findings derived from direct code inspection of the existing codebase

---

## Existing Architecture Summary (What Already Exists)

Before detailing new components, here is what the pipeline actually does today:

```
SourceDocument
  → normalization adapter (text / epub / docling)
  → index_story() → PGVectorStore (per-revision table: data_story_chunk_{revision_id})
  → retrieve_context_for_extraction() (3 semantic queries: character, event, location_org)
  → extract_narrative_records() → ExtractionEnvelope { records: [...] }
      record_type: "character" | "event" | "location" | "organization"
      attributes_json: arbitrary dict (contains relationships[], knowledgeFacts[], narrativeOrder)
  → persist_extraction_result() → NarrativeRecord rows (one per extracted entity)
  → CuratedRecord overlay (created on first curation action, lazy-upserted)
```

**Key invariant:** `project.active_revision_id` is the single pointer to the canonical dataset. All exploration and curation queries filter by `NarrativeRecord.project_revision_id == project.active_revision_id`.

**narrativeOrder** is stored as an integer inside `attributes_json` on event records (keyed as `narrativeOrder`, `narrative_order`, or `order`). The exploration service parses it at read time via `_parse_narrative_order()`. This field is the spoiler-boundary anchor.

**knowledgeFacts** are already stored in `attributes_json` on character records and surfaced via `ExplorationKnowledgeFact` contracts in the frontend. The `ProjectKnowledgeSection` component renders them today.

---

## New Components Required

### 1. New DB Table: `story_arc`

Arcs need their own first-class table. They are not a new `record_type` on `NarrativeRecord` because:
- Arcs are a grouping construct, not an extracted narrative entity.
- User-created arcs (manual CRUD) must coexist with AI-detected arcs from the same project.
- Arc membership is a many-to-many relationship between arcs and event records.
- Arcs must survive reruns without being wiped by the extraction pipeline.

**Schema:**

```sql
CREATE TABLE story_arc (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id  UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    description TEXT,
    -- origin: 'extracted' (AI-detected) or 'manual' (user-created)
    origin      TEXT NOT NULL DEFAULT 'manual'
        CHECK (origin IN ('extracted', 'manual')),
    -- narrative_order span: nullable, set during extraction or derived from member events
    narrative_order_start  INTEGER,
    narrative_order_end    INTEGER,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_story_arc_project_id ON story_arc(project_id);
```

**Arc membership join table:**

```sql
CREATE TABLE story_arc_event (
    arc_id              UUID NOT NULL REFERENCES story_arc(id) ON DELETE CASCADE,
    curated_record_id   UUID NOT NULL REFERENCES curated_record(id) ON DELETE CASCADE,
    -- position within arc (user-controlled ordering)
    position            INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (arc_id, curated_record_id)
);
```

Why `curated_record_id` not `narrative_record_id`: The curation layer is the stable surface. Narrative records are revision-scoped and can be replaced on rerun. CuratedRecords survive reruns via the `source_record_id` foreign key chain.

### 2. Arc Extraction — Pipeline Extension Point

Arc detection runs **after** `persist_extraction_result()` completes and **before** `complete_run()` promotes the revision. This placement ensures all event records with `narrativeOrder` are available.

**In `ingestion_pipeline.py`, the new step:**

```python
# After persist_extraction_result(), before complete_run():
from app.services.arc_extraction.service import extract_and_persist_arcs
extract_and_persist_arcs(
    session=session,
    project_id=run.project_id,
    project_revision_id=revision.id,
    story_text=focused_text,
    extraction=extraction,   # already-parsed ExtractionEnvelope
)
```

**`app/services/arc_extraction/service.py`** — new file:

The arc extraction service has two strategies:

1. **Heuristic grouping (primary, no extra LLM call):** Group events by their `narrativeOrder` range using a sliding-window approach. Events with consecutive or near-consecutive `narrativeOrder` values and shared participants cluster into candidate arcs. Name each cluster from its first/last event names. This is fast, deterministic, and avoids a second Ollama round-trip.

2. **LLM-guided grouping (optional, future):** Pass the ordered list of event summaries back to the LLM with a dedicated arc-detection prompt. Gate this behind an environment variable (e.g. `STORYTELLER_ARC_EXTRACTION=llm`). Default is heuristic.

The service writes `story_arc` rows with `origin='extracted'` and creates `story_arc_event` memberships. It does NOT touch `curated_record` directly — arcs reference the curated record layer via `upsert_curated_record_from_source_baseline()`.

**New module structure:**

```
app/services/arc_extraction/
    __init__.py
    service.py          # extract_and_persist_arcs()
    heuristic.py        # sliding-window grouper
    persistence.py      # write story_arc + story_arc_event rows
```

### 3. Arc CRUD API — New Router

**New file: `app/api/arcs.py`**

```
GET  /api/projects/{project_id}/arcs                              list arcs
POST /api/projects/{project_id}/arcs                              create manual arc
PATCH /api/projects/{project_id}/arcs/{arc_id}                   rename / update description
DELETE /api/projects/{project_id}/arcs/{arc_id}                  delete arc (not its events)

POST /api/projects/{project_id}/arcs/{arc_id}/events             add event to arc
DELETE /api/projects/{project_id}/arcs/{arc_id}/events/{id}      remove event from arc
PATCH  /api/projects/{project_id}/arcs/{arc_id}/events/{id}      reorder (update position)
```

Register in `app/main.py`:
```python
from app.api.arcs import router as arcs_router
app.include_router(arcs_router)
```

### 4. Character Conversation Service — New Module

**New file: `app/services/conversation/service.py`**

The conversation service assembles context and calls the LLM in streaming mode.

**Context assembly algorithm:**

```python
def assemble_character_context(
    session: Session,
    *,
    project_id: UUID,
    character_record_id: UUID,
    boundary_narrative_order: int | None,
) -> str:
    # 1. Load the character's CuratedRecord (canonical_name, summary, attributes_json)
    # 2. Extract knowledgeFacts from attributes_json
    #    If boundary_narrative_order is set: keep facts where
    #    fact.narrativeOrder <= boundary_narrative_order OR fact has no narrativeOrder
    # 3. Load events where character is in participants[]
    #    Filter by narrativeOrder <= boundary_narrative_order (if set)
    # 4. Load character's relationship list from attributes_json
    # 5. Assemble as structured text for the system prompt
```

The context assembly queries `NarrativeRecord` (filtered by `project_revision_id == project.active_revision_id`) and `CuratedRecord`. No new tables needed.

**System prompt template:**

```
You are {character.canonical_name} from a story.

Your background:
{character.summary}

What you know about the world (up to event order {boundary_narrative_order}):
{filtered_knowledge_facts}

Events you have participated in (up to order {boundary_narrative_order}):
{participant_events}

Your relationships:
{relationship_list}

You speak only from this character's perspective and knowledge. You do not reveal
information the character would not have known at this narrative moment. Respond
in first person as this character.
```

**Streaming endpoint:**

```
POST /api/projects/{project_id}/characters/{record_id}/conversation
Body: {
  message: string,
  boundary_narrative_order?: number | null,   null = no spoiler restriction
  conversation_history?: [{role, content}]    prior turns for multi-turn
}
Response: text/event-stream (SSE)
```

FastAPI supports SSE via `StreamingResponse` with `media_type="text/event-stream"`. The Ollama provider's `/api/generate` endpoint accepts `"stream": true` and returns newline-delimited JSON. The conversation service reads the stream and re-emits SSE `data:` lines.

**New files:**

```
app/services/conversation/
    __init__.py
    service.py           # assemble_character_context(), stream_conversation()
    context_builder.py   # pure functions: filter facts by narrative_order, build prompt
    ollama_provider.py   # streaming Ollama call -> generator of text chunks
app/api/conversation.py  # FastAPI route, StreamingResponse wrapper
```

### 5. Frontend Components — What Gets Added vs Extended

**New tab in `ProjectExplorationWorkspace`:**
- Add `"arcs"` to the `ExplorationView` union type.
- Add a new `TabsTrigger` with a Layers icon and `"Arcs"` label.
- New `ProjectArcsView` component: renders arc list (grouped by origin), allows arc selection, shows member events ordered by position.

**Extended character detail:**
- `ProjectCharacterDetail` gets a "Chat" button that opens a new `ProjectConversationPanel` component.
- `ProjectConversationPanel` is a sheet/drawer containing: a message input, conversation history display, and a `narrativeBoundaryOrder` selector (picker populated from the project's timeline events).

**New `ProjectConversationPanel` component:**
- Renders a chat interface with streaming support using the Fetch API's `ReadableStream`.
- SSE is consumed by reading the response body as a stream, not via `EventSource`, because `EventSource` does not support POST bodies. Use `fetch()` + `response.body.getReader()`.

**New API client functions in `projects.ts`:**
- `createProjectArc(projectId, body)` / `updateProjectArc(...)` / `deleteProjectArc(...)`
- `addEventToArc(projectId, arcId, body)` / `removeEventFromArc(...)`
- `streamCharacterConversation(projectId, characterId, body)` -> returns `ReadableStream`

**New contracts in `contracts.ts`:**
```typescript
export interface StoryArcResponse {
  arcId: string;
  name: string;
  description?: string | null;
  origin: "extracted" | "manual";
  narrativeOrderStart?: number | null;
  narrativeOrderEnd?: number | null;
  eventCount: number;
}

export interface ConversationMessageRequest {
  message: string;
  boundaryNarrativeOrder?: number | null;
  conversationHistory?: Array<{ role: "user" | "assistant"; content: string }>;
}
```

---

## Modified Components

| Component | Change | Reason |
|-----------|--------|--------|
| `ingestion_pipeline.py` | Add arc extraction step after `persist_extraction_result()`, before `complete_run()` | Arc detection needs extracted events persisted first |
| `app/main.py` | Register `arcs_router` and `conversation_router` | New route modules |
| `app/db/models.py` | Add `StoryArc` and `StoryArcEvent` SQLAlchemy models | DB-layer representation of new tables |
| `alembic/versions/` | New migration `0003_story_arcs.py` | Add `story_arc` and `story_arc_event` tables |
| `project-exploration-workspace.tsx` | Add `"arcs"` to `ExplorationView` union and `TabsList` | Surface arc exploration |
| `project-character-detail.tsx` | Add "Chat" button that opens `ProjectConversationPanel` | Conversation entry point from character detail |
| `project-timeline-view.tsx` | Add arc membership badge to each event card | Show which arc(s) each event belongs to |
| `contracts.ts` | Add `StoryArcResponse`, `ConversationMessageRequest`, arc CRUD types | Type-safe API contracts for new endpoints |
| `projects.ts` (API client) | Add arc CRUD functions and `streamCharacterConversation` | Wire new endpoints to frontend |

---

## Knowledge-Boundary Scoping: Exact Approach

The boundary filter uses `narrativeOrder` as the integer fence. Here is the exact algorithm:

**For knowledge facts:** Each fact in `attributes_json.knowledgeFacts[]` may carry a `narrativeOrder` field. The context builder keeps a fact if:
- `fact.narrativeOrder` is absent/null (general character knowledge, always visible), OR
- `fact.narrativeOrder <= boundary_narrative_order`

**For events:** Filter `NarrativeRecord` rows of type `"event"` where:
- The character's `canonical_name` (or alias) appears in `attributes_json.participants[]`, AND
- `COALESCE((attributes_json->>'narrativeOrder')::int, 0) <= boundary_narrative_order`

This is a SQLAlchemy query using JSON cast, not Python-side filtering, because event counts can be large:

```python
from sqlalchemy import cast, Integer, func

session.scalars(
    select(NarrativeRecord)
    .where(NarrativeRecord.project_revision_id == revision_id)
    .where(NarrativeRecord.record_type == "event")
    .where(
        func.coalesce(
            cast(NarrativeRecord.attributes_json["narrativeOrder"].astext, Integer),
            0
        ) <= boundary_narrative_order
    )
)
```

Participant filtering happens in Python after the DB query (JSON array containment is feasible via Postgres `@>` for larger datasets but SQL is sufficient for v1.1 volumes).

**Boundary entry points in the UI:**
- From character detail: user picks a `narrativeOrder` value from a dropdown populated by timeline events.
- From an event card: the event's own `narrativeOrder` is passed as the boundary ("what did this character know as of this event?").
- From an arc: the arc's `narrative_order_end` is passed as the boundary ("what did this character know by the end of this arc?").

---

## Streaming Architecture

Ollama `/api/generate` with `"stream": true` returns newline-delimited JSON where each line is `{"response": "token", "done": false}` until `{"done": true}`.

The existing Ollama provider uses synchronous `urllib.request`. For streaming, use `httpx` (already a transitive dependency in the Python environment) — `httpx.stream("POST", url, json=payload)` returns a context manager that yields response lines.

The FastAPI endpoint wraps this in a `StreamingResponse`:

```python
from fastapi.responses import StreamingResponse

@router.post("/api/projects/{project_id}/characters/{record_id}/conversation")
def stream_conversation(project_id: str, record_id: str, body: ConversationRequest, session=Depends(get_session)):
    context = assemble_character_context(session, ...)

    def event_generator():
        for chunk in stream_ollama_conversation(context=context, message=body.message, history=body.conversation_history):
            yield f"data: {json.dumps({'content': chunk})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

The frontend reads this with:

```typescript
const response = await fetch(url, { method: "POST", body: JSON.stringify(body), headers: { "Content-Type": "application/json" } });
const reader = response.body!.getReader();
const decoder = new TextDecoder();
while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  const lines = decoder.decode(value).split("\n");
  for (const line of lines) {
    if (line.startsWith("data: ") && !line.includes("[DONE]")) {
      const parsed = JSON.parse(line.slice(6));
      appendToConversation(parsed.content);
    }
  }
}
```

`EventSource` is NOT used — it only supports GET requests without bodies.

---

## Data Flow Diagrams

### Arc Extraction Flow

```
ingestion_pipeline.execute_processing_run()
  -> persist_extraction_result()          [existing: writes NarrativeRecord rows]
  -> extract_and_persist_arcs()           [NEW]
       -> heuristic grouper reads events from ExtractionEnvelope (already in memory)
       -> groups by narrativeOrder proximity + shared participants
       -> upsert_curated_record_from_source_baseline() for each event [existing helper]
       -> writes story_arc rows (origin='extracted')
       -> writes story_arc_event rows keyed on curated_record_id
  -> complete_run()                       [existing: promotes revision]
```

### Character Conversation Flow

```
Frontend: user clicks "Chat" on character detail
  -> POST /api/projects/{pid}/characters/{rid}/conversation
       Body: { message, boundaryNarrativeOrder, conversationHistory }

Backend conversation endpoint:
  -> load character CuratedRecord (name, summary, attributes_json)
  -> load knowledgeFacts filtered by narrativeOrder <= boundary
  -> load participant events filtered by narrativeOrder <= boundary
  -> load relationship list from attributes_json
  -> build system prompt from assembled context
  -> call Ollama /api/generate (stream=true) with system prompt + user message + history
  -> StreamingResponse: emit SSE data: lines as Ollama tokens arrive

Frontend:
  -> fetch() + ReadableStream reader
  -> append tokens to conversation display as they arrive
```

### Arc Management Flow (User-Created)

```
Frontend: user creates arc in ProjectArcsView
  -> POST /api/projects/{pid}/arcs  { name, description }
  -> 201 Created with StoryArcResponse

Frontend: user adds event to arc
  -> POST /api/projects/{pid}/arcs/{arcId}/events  { curatedRecordId }
  -> 201 Created

Frontend: user renames arc
  -> PATCH /api/projects/{pid}/arcs/{arcId}  { name }
  -> 200 OK with updated StoryArcResponse
```

---

## Build Order (Phase Sequence Rationale)

### Phase 1: DB + Arc Extraction Pipeline

**What:** Alembic migration for `story_arc` + `story_arc_event` tables; `StoryArc`/`StoryArcEvent` SQLAlchemy models; `app/services/arc_extraction/` module with heuristic grouper; pipeline wired in `ingestion_pipeline.py`.

**Why first:** The arc data model is the dependency everything else needs. The extraction pipeline runs in the background worker so it does not block UI work. Getting arcs into the DB from existing projects (via rerun) validates the grouper before building UI around it.

**Dependency:** Must complete before Phase 2 (Arc API) and Phase 4 (Timeline arc badges).

### Phase 2: Arc CRUD API

**What:** `app/api/arcs.py` router with all arc and arc-event endpoints; Pydantic schemas; register in `main.py`.

**Why second:** Arc API is a prerequisite for both the arc UI (Phase 3) and for the conversation boundary-picker (Phase 4) which exposes arc endpoints as selectable boundaries.

**Dependency:** Requires Phase 1 (models/tables).

### Phase 3: Arcs Tab UI

**What:** `ProjectArcsView` component; "Arcs" tab added to `ProjectExplorationWorkspace`; arc CRUD client functions; arc contracts in `contracts.ts`.

**Why third:** Self-contained UI slice that only consumes the Arc API. No streaming. Provides immediate user value and validates the arc data model before the more complex conversation feature.

**Dependency:** Requires Phase 2 (Arc API).

### Phase 4: Conversation Backend

**What:** `app/services/conversation/` module (context builder, Ollama streaming provider); `app/api/conversation.py` streaming endpoint; `httpx` added as explicit dependency if not already present.

**Why fourth:** The context assembly logic (filtering by narrativeOrder) is the correctness-critical piece of v1.1. Isolating it in a backend phase allows testing the context assembly and streaming in isolation (e.g., via curl or pytest) before wiring the frontend.

**Dependency:** Requires Phase 1 (arc tables exist for arc-as-boundary entry point). Does NOT require Phase 3 (arc UI) since character and event entry points work independently.

### Phase 5: Conversation UI

**What:** `ProjectConversationPanel` component (sheet/drawer); "Chat" button on `ProjectCharacterDetail`; `streamCharacterConversation()` API client; `narrativeBoundaryOrder` selector; conversation history state management.

**Why fifth:** Frontend for the streaming endpoint. Streaming SSE consumption via `fetch()` + `ReadableStream` is the only novel frontend pattern — state management, shadcn drawer, and motion animations follow established project patterns.

**Dependency:** Requires Phase 4 (conversation backend).

### Phase 6 (optional v1.1 polish): Timeline Arc Badges

**What:** Arc membership badges on timeline event cards; arc filter option in `ProjectExplorationFilters`; arc endpoint shown as boundary option in conversation panel.

**Why last:** Enhancement that enriches existing surfaces but is not required for the core arc/conversation value.

---

## Integration Points Summary

| New Feature | Integrates With | Integration Method |
|-------------|----------------|--------------------|
| Arc extraction | `ingestion_pipeline.execute_processing_run()` | New call after `persist_extraction_result()`, before `complete_run()` |
| Arc extraction | `ExtractionEnvelope` (already in memory) | Read `records` to find events; no second DB query needed |
| Arc extraction | `upsert_curated_record_from_source_baseline()` | Lazily creates CuratedRecord for each event so `story_arc_event.curated_record_id` is stable |
| Arc CRUD API | `project.active_revision_id` | Arc membership via the `curated_record` layer, which is revision-stable |
| Conversation context | `CuratedRecord.attributes_json` | `knowledgeFacts[]`, `relationships[]` read directly |
| Conversation context | `NarrativeRecord` (event type) | Filter by `participants[]` and `narrativeOrder <= boundary` |
| Conversation streaming | Ollama `/api/generate` | Same base URL as extraction (`STORYTELLER_OLLAMA_BASE_URL`); `stream=true` |
| Conversation endpoint | FastAPI `StreamingResponse` | `media_type="text/event-stream"` |
| Arc UI | `ProjectExplorationWorkspace` | Add `"arcs"` to `ExplorationView`, new tab trigger and content |
| Conversation UI | `ProjectCharacterDetail` | Add "Chat" button, open `ProjectConversationPanel` drawer |
| Boundary selector | `ExplorationTimelineItemResponse.narrativeOrder` | Populate boundary picker from timeline data already fetched in workspace |

---

## What Does NOT Change

- The `NarrativeRecord` schema (no new `record_type` for arcs).
- The `CuratedRecord` schema (no new columns; arcs reference curated records via the join table).
- The `ProcessingRun.stage` enum — arc extraction is a silent sub-step of the existing `"extracting"` stage, not a new named stage.
- The `ExtractionEnvelope` / extraction types — arc extraction reads the already-parsed envelope, does not extend it.
- The LlamaIndex/pgvector indexing path — conversation context is assembled from curated and narrative records via SQL, not vector retrieval. (Vector retrieval remains for the RAG query surface, a separate v1.1 requirement.)
- The spoiler-boundary filter in `project_exploration.py` (`_within_spoiler_boundary()`) — unchanged; arc filtering is additive.

---

## Risks

**Risk 1: Arc extraction on reruns**
On rerun, new extracted arcs are created. Old `origin='extracted'` arcs are not automatically removed. Decision needed: delete-and-reinsert `origin='extracted'` arcs for the project on each rerun, while leaving `origin='manual'` arcs untouched. This must be done as the first step of `extract_and_persist_arcs()`, before inserting new rows.

**Risk 2: `story_arc_event.curated_record_id` stability across reruns**
On rerun, new `NarrativeRecord` rows are created with new IDs. `CuratedRecord` rows survive, but their `source_record_id` FK points to the now-stale `NarrativeRecord`. This is the same issue that exists today for all manual curation on rerun and is accepted tech debt. Arc event memberships for manual arcs will become stale when source records change. Mitigation for v1.1: treat this as the same accepted risk; document it and revisit if rerun-after-curation becomes a core workflow.

**Risk 3: Sync streaming blocks the event loop**
A sync `StreamingResponse` generator blocks the FastAPI event loop for the duration of each streaming conversation. For v1.1 (local Ollama, single user), this is acceptable. If concurrent use grows, switch the generator to use `asyncio`-native `httpx.AsyncClient` with `async for` iteration.

**Risk 4: Conversation history size growth**
Passing full conversation history on each turn grows the Ollama prompt linearly. Cap history at the last 10 turns server-side, not client-side.

---

## Sources

All findings are HIGH confidence from direct code inspection of the existing codebase:

- `services/api/app/db/models.py` — existing table schema confirmed
- `services/api/app/services/ingestion_pipeline.py` — pipeline stages and extension point confirmed
- `services/api/app/services/extraction/types.py` — `ExtractionEnvelope` structure confirmed
- `services/api/app/services/extraction/persistence.py` — persistence pattern confirmed
- `services/api/app/services/indexing/service.py` — LlamaIndex/pgvector integration confirmed
- `services/api/app/api/retrieval.py` — SSE/streaming endpoint reference pattern confirmed
- `services/api/app/repositories/project_curation.py` — `CuratedRecord` overlay, `knowledgeFacts`, `relationships` patterns confirmed
- `services/api/app/services/project_exploration.py` — `_parse_narrative_order()`, `_within_spoiler_boundary()` confirmed
- `apps/web/src/lib/api/contracts.ts` — `ExplorationKnowledgeFact`, `narrativeOrder` contracts confirmed
- `apps/web/src/components/project/project-exploration-workspace.tsx` — tab structure and `ExplorationView` union confirmed
- `apps/web/src/components/project/project-character-detail.tsx` — character detail layout and extension point confirmed
