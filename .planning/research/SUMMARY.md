# Research Summary — v1.1 Story Arcs & Character Conversations

**Synthesized:** 2026-05-07
**Sources:** STACK.md, FEATURES.md, ARCHITECTURE.md, PITFALLS.md
**Milestone:** v1.1 Story Arcs & Character Conversations (Narrative Intelligence Platform)

---

## Executive Summary

v1.1 adds two related but separable capabilities on top of a validated v1.0 foundation: arc extraction (grouping extracted events into narrative threads) and character conversations (streaming, knowledge-scoped in-character chat). The existing architecture supports both with minimal new dependencies — one new Python library (`ollama>=0.5`), zero new npm packages, and two new database tables. All the hard infrastructure (pgvector indexing, LlamaIndex retrieval, the curated-record overlay system, spoiler-boundary filtering, SSE support in FastAPI) is already present. The primary engineering challenge is not plumbing — it is correctness: arc grouping quality and conversation knowledge-boundary enforcement are both easy to get technically "working" while remaining fundamentally broken for the target audience.

The fan and lore-explorer audience has a low tolerance for two specific failures: spoiler leakage (a character referencing events beyond the selected narrative boundary) and invented facts (the character confabulating plausible-sounding lore not in the story data). Both failures are trust-breaking in ways that are hard to recover from. Research confirms that standard RAG plus a lite persona prompt is insufficient — knowledge-boundary enforcement must be a hard WHERE clause on retrieval, not just a prompt instruction, and the system prompt must be engineered specifically around character knowledge gaps. This means conversation correctness must be designed and tested before the conversation UI ships, not after.

Arc extraction carries its own correctness risk: without explicit constraints, LLMs over-segment stories into one arc per chapter, producing a redundant copy of the event timeline with no analytical value. The arc extraction prompt and heuristic grouper must encode what a narrative arc means (a conflict, transformation, or goal spanning multiple scenes) and enforce minimum arc span length. Schema design must protect user-curated arc names and groupings from being overwritten on reprocessing — the same curated-record-overlay discipline that worked for events must be applied to arcs from day one.

---

## Key Findings

### Stack Additions (from STACK.md)

**Add exactly one new library:**

| Library | Version | Purpose |
|---------|---------|---------|
| `ollama` | `>=0.5,<0.7` | Structured-output arc extraction via `format=<json-schema>` (v0.5+) and async token streaming via `AsyncClient` |

**Use existing libraries in new ways:**

| Existing Library | New Usage |
|-----------------|-----------|
| `fastapi.sse.EventSourceResponse` (FastAPI 0.135, already pinned) | SSE streaming for conversation endpoint — no `sse-starlette` needed |
| `LlamaIndex MetadataFilter(operator=LTE)` (llama-index-core 0.14) | Filter conversation retrieval to `narrative_order <= boundary`; confirmed supported on flat PGVector tables |
| SQLAlchemy + Alembic (existing) | Two new tables: `story_arc`, `story_arc_event` |

**Do not add:** `sse-starlette`, `instructor`, LangChain, Redis, Celery, WebSockets, sentence-transformers, or `pydantic-ai`. Each is either redundant with existing stack or out of scope.

**Frontend:** Zero new npm packages. SSE consumed via native `fetch()` + `ReadableStream` (not `EventSource` — which only supports GET).

**Known issue to avoid:** `ContextChatEngine.stream_chat` drops the `system_prompt` parameter in some LlamaIndex versions (issue #11777). Recommended pattern: use LlamaIndex for retrieval only, then call `ollama.AsyncClient().chat()` directly for generation — more predictable, no chat engine abstraction, consistent with the existing extraction path.

---

### Feature Table Stakes vs. Differentiators (from FEATURES.md)

**Table stakes — must ship for v1.1 to be coherent:**

Arc side:
- Arcs auto-detected during processing (name, summary, ordered event list)
- Arcs visible in timeline view and project overview counts
- Arc spoiler boundary respect (no arc names/events beyond user's read position)
- Create/rename/delete arcs manually; add/remove events from arcs
- Many-to-many arc membership (events belong to multiple arcs)

Conversation side:
- Chat entry point from character detail page
- Character responds in first person using extracted name and traits
- Knowledge boundary enforcement (character only knows events up to selected `narrative_order`)
- Explicit in-character fallback for unknown information ("I haven't heard of that")
- Conversation persists within a session (client-side state only)
- Boundary label visible in conversation UI at all times

**Differentiators — valuable, defer if time-constrained:**

- Source citation in conversation responses (requires structured RAG output; activates the v1.0 RAG pipeline fully)
- Arc entry point for conversations (arc endpoint = `narrative_order_end`)
- Event entry point for conversations (event's own `narrative_order`)
- Relationship-aware character voice
- Arc comparison view (frontend only, no backend needed)
- Confidence indicator on thin retrieval

**Anti-features — explicitly out of scope:**

- Open-ended creative roleplay or scene generation
- Server-side persistent conversation history across sessions
- Character-to-character dialogue generation
- Auto-arc reset on reprocessing (must protect user curation)
- Free-form "ask the story anything" chat mixed with character chat (keep as separate Story Search surface)

**Grounding vs. hallucination distinction:** Character hallucination (generating facts inconsistent with a defined character's knowledge) is distinct from standard LLM hallucination. Standard RAG does not prevent it. The system prompt must be structured around the character's exact knowledge state and must include scripted in-character refusal patterns for gaps.

---

### Architecture Decisions (from ARCHITECTURE.md)

**New tables — 2 total, 1 migration:**

`story_arc`: `id`, `project_id`, `name`, `description`, `origin` (`extracted|manual`), `narrative_order_start`, `narrative_order_end`, `created_at`, `updated_at`

`story_arc_event`: `arc_id`, `curated_record_id` (not `narrative_record_id` — curated records survive reruns), `position`

Using `curated_record_id` as the join target is the correct choice. `NarrativeRecord` rows are revision-scoped and replaced on rerun; `CuratedRecord` rows survive via the `source_record_id` chain.

**Pipeline extension point:** Arc extraction runs as a new step in `ingestion_pipeline.py` between `persist_extraction_result()` and `complete_run()`. It reads the already-parsed `ExtractionEnvelope` from memory (no second DB query). Default strategy is heuristic sliding-window grouping; LLM-guided grouping is gated behind `STORYTELLER_ARC_EXTRACTION=llm`.

**Conversation context assembly:** Built entirely from existing tables via SQL — no new tables. Query `CuratedRecord` for character summary and `attributes_json`, filter `knowledgeFacts` by `narrativeOrder <= boundary`, query `NarrativeRecord` events where character is in `participants[]` and `narrativeOrder <= boundary`. The boundary filter is a SQLAlchemy JSON cast query against the existing `attributes_json["narrativeOrder"]` column.

**Streaming:** FastAPI `StreamingResponse(media_type="text/event-stream")` with an async generator calling `ollama.AsyncClient().chat(stream=True)`. Frontend uses `fetch()` + `response.body.getReader()`.

**New API surface:**
- `GET/POST/PATCH/DELETE /api/projects/{project_id}/arcs` + event membership sub-routes
- `POST /api/projects/{project_id}/characters/{record_id}/conversation` (streaming SSE)

**Modified components (not replaced):** `ingestion_pipeline.py`, `app/main.py`, `app/db/models.py`, `project-exploration-workspace.tsx`, `project-character-detail.tsx`, `project-timeline-view.tsx`, `contracts.ts`, `projects.ts`

**Build order rationale:** DB + extraction pipeline first (everything downstream depends on arc data). Arc API second (unblocks UI and conversation boundary-picker). Arc UI third (validates data model, no streaming risk). Conversation backend fourth (correctness-critical, test in isolation). Conversation UI fifth. Timeline arc badges and polish last.

---

### Critical Pitfalls (from PITFALLS.md)

**Critical — must be addressed before features ship:**

1. **Ollama silent context truncation** — Default `num_ctx` is 2048. A persona + retrieved facts + conversation history hits this easily. Ollama silently drops leading context with no warning; the character loses their persona mid-session. Prevention: set `num_ctx=8192` per-request on conversation endpoints, implement a token budget tracker, cap history at 6-10 turns. Test in Docker Compose environment — RAM impact is +2-4 GB.

2. **Knowledge boundary enforcement prompt-only, not retrieval-level** — A system prompt instruction to "only answer up to event X" does not stop the model from using out-of-boundary retrieved chunks. Prevention: enforce `narrative_order <= boundary` as a hard WHERE clause on every pgvector similarity query used for conversations. Add an integration test with a canary event past the boundary.

3. **Arc over-segmentation** — LLMs default to one arc per chapter without explicit constraints. Prevention: provide explicit min/max arc counts in the extraction prompt (4-8 arcs for 30 events), define what a narrative arc means in the prompt, log the ratio of detected arcs to total events (flag if ratio > 0.5).

4. **Re-extraction overwrites user-curated arcs** — Reprocessing must not destroy manual arc names. Prevention: `origin` column (`extracted|manual`) must be in the schema from the start; re-extraction only deletes and reinserts `origin='extracted'` arcs, never `origin='manual'`.

5. **Conversation hallucination from retrieval miss** — When retrieval returns no relevant chunks, llama3.2 fills the gap from training data. Prevention: explicit in-character "I don't know" instruction in system prompt, similarity threshold check (flag responses where top chunk cosine < 0.65), consider hybrid vector + full-text retrieval (PostgreSQL `tsvector`) which improves recall from ~62% to ~84%.

**Moderate:**

- **LlamaIndex `ChatMemoryBuffer` ValueError** — Default token limit crashes at session start with rich persona prompts. Set `token_limit` to match `num_ctx`, pre-trim retrieved facts to fit budget.
- **Streaming blocks FastAPI event loop if not async** — Use `astream_chat` not `stream_chat`; return `StreamingResponse` with async generator. Test that other endpoints remain responsive during a streaming conversation.
- **Events passed to arc extraction in DB insertion order, not narrative order** — Always sort by `narrative_order` before passing to the arc grouper.

**Minor but schema-critical:**
- Arc assignment must validate `project_id` ownership server-side
- Embedding model for conversation retrieval must match the model used during indexing (`nomic-embed-text`); enforce via a shared config constant

---

## Implications for Roadmap

### Suggested Phase Structure (6 phases)

**Phase 1: DB Foundation + Arc Extraction Pipeline**
- Rationale: Everything depends on arc data existing in the DB. Get arcs persisted and queryable before building any surface that reads them.
- Delivers: `story_arc` + `story_arc_event` tables, SQLAlchemy models, Alembic migration, heuristic arc grouper, pipeline wired in `ingestion_pipeline.py`
- Pitfalls: schema must include `origin` field from day one; sort events by `narrative_order` before grouping; delete-and-reinsert only `origin='extracted'` on rerun
- Research flag: Standard patterns — no additional research needed

**Phase 2: Arc CRUD API**
- Rationale: Prerequisite for both the arc UI and the conversation boundary-picker. Can be developed in parallel with conversation backend once Phase 1 is complete.
- Delivers: All arc and arc-event endpoints, Pydantic schemas, registered in `main.py`
- Pitfalls: validate `project_id` ownership on event assignment server-side
- Research flag: Standard patterns

**Phase 3: Arc Exploration UI**
- Rationale: Self-contained UI slice with no streaming risk. Validates the arc data model and provides immediate user value before the harder conversation feature.
- Delivers: `ProjectArcsView`, "Arcs" tab in workspace, arc CRUD client functions, `contracts.ts` additions, arc badges on timeline events
- Pitfalls: surface `origin` in UI with distinct visual treatment for auto vs. manual arcs
- Research flag: Standard patterns

**Phase 4: Conversation Backend**
- Rationale: The correctness-critical piece. Context assembly, knowledge-boundary filtering, and streaming must be verified in isolation (curl/pytest) before the UI is wired. This is where the most trust-breaking failures originate.
- Delivers: `app/services/conversation/` module, `app/api/conversation.py` SSE endpoint, `ollama` library added to `pyproject.toml`
- Pitfalls: retrieval-layer boundary filter (not prompt-only), `num_ctx=8192`, token budget tracker, async generator for streaming, in-character refusal instruction in system prompt, canary integration test for boundary enforcement, embedding model config constant
- Research flag: NEEDS ATTENTION — system prompt structure and retrieval threshold tuning before implementation begins

**Phase 5: Conversation UI**
- Rationale: Frontend for the verified streaming backend. The main novel pattern is `fetch()` + `ReadableStream`; everything else follows established project patterns.
- Delivers: `ProjectConversationPanel` (drawer), "Chat" button on character detail, `streamCharacterConversation()` API client, boundary selector populated from timeline events, client-side conversation history state
- Pitfalls: use `fetch()` + `ReadableStream` not `EventSource`; display boundary label prominently; cap history client-side before sending
- Research flag: Standard patterns

**Phase 6 (Polish): Arc Entry Points + Conversation UX**
- Rationale: Enhancements that enrich existing surfaces but are not required for the core value proposition.
- Delivers: Arc and event entry points for conversations, arc endpoint as boundary option, confidence indicator on thin retrieval, arc comparison view
- Pitfalls: arc-endpoint boundary = `narrative_order_end` of arc's events (derive, don't hardcode)
- Research flag: Standard patterns

---

## Confidence Assessment

| Area | Confidence | Basis |
|------|------------|-------|
| Stack additions | HIGH | Official Ollama docs, FastAPI changelog, confirmed LlamaIndex API |
| Features (table stakes) | HIGH | Grounded in v1.0 system constraints and cited academic research on character hallucination |
| Architecture (new tables + pipeline) | HIGH | Based on direct code inspection of existing codebase |
| Architecture (conversation context assembly) | HIGH | Direct inspection of `attributes_json` structure and existing boundary filter |
| Arc extraction quality | MEDIUM | Prompt engineering effort required; exact prompt design is an open question |
| Conversation grounding | MEDIUM-HIGH | Prevention strategies well-researched; implementation correctness depends on execution discipline |
| Integration pitfalls | HIGH | From official issue trackers and peer-reviewed research |
| Arc detection pitfalls | MEDIUM | From academic sources on segmentation subjectivity |

---

## Open Questions That Affect Requirements

1. **Arc extraction strategy: heuristic vs. LLM?** ARCHITECTURE.md recommends heuristic sliding-window as default with LLM gated behind an env flag. The heuristic grouper's output quality on real story data is unknown. Should v1.1 requirements include a quality validation step (manual review of arc groupings on a test story) before shipping to users?

2. **Hybrid retrieval for conversations: v1.1 or defer?** PITFALLS.md notes hybrid vector + full-text retrieval improves recall from ~62% to ~84%. Requires adding a `tsvector` column and a new Alembic migration. Decision: implement in Phase 4, or ship with pure vector retrieval and revisit if hallucination rate is unacceptable?

3. **Character voice description: extracted, user-editable, or derived at conversation time?** PITFALLS.md flags that persona prompts currently only encode facts, not voice. Options: (a) user-editable field in character detail UI, (b) lightweight extraction step during ingestion, (c) derive from LLM at conversation time using existing facts. Decision needed before the conversation system prompt is designed.

4. **Re-extraction arc diff UX: show diff or silent replace?** PITFALLS.md recommends showing users a diff of changed auto-arcs. ARCHITECTURE.md recommends silent delete-and-reinsert of `origin='extracted'`. For v1.1, silent replace is simpler; diff UX is a v1.2 consideration. Confirm this tradeoff is acceptable.

5. **Conversation session state: fully stateless or any server-side object?** FEATURES.md says client-side history only. PITFALLS.md mentions zombie sessions and database-backed history for TTL. Confirm: is the conversation endpoint fully stateless (full history in request body each turn), with no server-side session object at all?

6. **`num_ctx` upper bound in Docker Compose?** `num_ctx=8192` adds 2-4 GB RAM. The Docker Compose environment has an unknown VRAM/RAM ceiling. Needs a concrete measurement before the conversation endpoint is committed to a specific context window value.

---

## Sources (Aggregated)

| Source | Confidence | Used For |
|--------|-----------|---------|
| Ollama structured outputs docs | HIGH | Arc extraction `format` parameter |
| ollama-python GitHub README | HIGH | `AsyncClient` streaming pattern |
| FastAPI 0.135 changelog | MEDIUM | Built-in SSE `EventSourceResponse` |
| LlamaIndex MetadataFilters docs | MEDIUM | `narrative_order <= boundary` filter |
| LlamaIndex issue #9519 | HIGH | HNSW flat-table filter limitation |
| LlamaIndex issue #11777 | HIGH | `ContextChatEngine` `system_prompt` streaming bug |
| LlamaIndex issue #10517 | HIGH | FastAPI streaming integration |
| LlamaIndex ChatMemoryBuffer discussion #10607 | HIGH | `token_limit` ValueError |
| Ollama issue #6286, HN thread | MEDIUM-HIGH | Silent context truncation behavior |
| arxiv 2503.04817 | MEDIUM | Multi-agent arc extraction patterns |
| arxiv 2409.16727 (RoleBreak) | HIGH | Character hallucination vs. standard hallucination |
| ACL 2022.wnu-1.1 | HIGH | Arc segmentation subjectivity |
| Anthropic Persona Vectors | HIGH | Persona-specific guardrails |
| SCORE arxiv 2503.23512 | HIGH | Story coherence and retrieval enhancement |
| Hybrid search pgvector benchmark | MEDIUM | RRF fusion recall improvement |
| Direct code inspection (services/api, apps/web) | HIGH | All architecture findings |

---

*Research synthesized for milestone v1.1 roadmap and requirements definition.*
*Synthesizer: gsd-research-synthesizer*
