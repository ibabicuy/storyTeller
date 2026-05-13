# Domain Pitfalls

**Domain:** Narrative intelligence platforms — v1.1 arc detection and knowledge-scoped character conversations
**Researched:** 2026-05-07
**Confidence:** HIGH (integration pitfalls), MEDIUM (arc detection patterns), HIGH (Ollama/LlamaIndex specifics)

> This document covers pitfalls specific to adding arc extraction and character conversations to the existing v1.0 system. For foundational extraction and schema pitfalls from v1.0, see git history for the 2026-04-09 version of this file.

---

## Critical Pitfalls

### Pitfall 1: Ollama silently truncates context with no warning

**What goes wrong:**
Ollama's default `num_ctx` is 2048 tokens. When a character conversation prompt — system persona, retrieved knowledge chunks, conversation history, and the user turn — exceeds this limit, Ollama silently drops leading context. The model answers as if the system prompt and early retrieved facts never existed. Responses become generic and off-character without any error signal.

**Why it happens:**
Llama3.2 in Ollama ships with `num_ctx: 2048` as a conservative RAM-safe default. A knowledge-scoped conversation for even a moderately complex character can easily hit this: a persona prompt (300 tokens) + three retrieved knowledge chunks (900 tokens) + three prior turns of conversation history (600 tokens) = 1800 tokens before the user question. Adding a question and answer quickly exceeds 2048.

**Consequences:**
Character says things they should not know, forgets their persona mid-conversation, contradicts earlier answers in the same session, and gives generic LLM responses rather than character-voiced ones. This is the most damaging trust failure for fans because it feels like hallucination but is actually a silent truncation.

**Prevention:**
- Set `num_ctx` explicitly per-request to at least 8192 for conversation endpoints. Document that this increases RAM by ~2-4 GB.
- Implement a token budget tracker: count tokens for system prompt + retrieved context + history before the Ollama call, and truncate history from the oldest end (not the context) if budget is tight.
- Never let conversation history grow unbounded. Cap at a rolling window (e.g., last 6 turns) before token counting.
- Test with VRAM-limited environments (the Docker Compose stack) — if `num_ctx` is raised too high without enough VRAM, inference becomes extremely slow or crashes.

**Detection:**
- Responses stop referencing character-specific facts after a few turns.
- The character's voice changes mid-session.
- Running the same query with a fresh session gives a different answer.
- Adding logging of actual token counts passed to Ollama reveals truncation.

**Phase to address:** Arc & Conversation foundation — before any conversation endpoint ships.

---

### Pitfall 2: Knowledge boundary enforcement implemented only in the prompt, not in retrieval

**What goes wrong:**
The system instructs the LLM via system prompt to "only answer as if you are [character] up to event [X]." But the RAG retrieval step fetches chunks from the full story without filtering by `narrative_order`. The LLM receives chunks containing future events, then partially uses or leaks them even when instructed not to. Fans notice immediately when a character references something they could not have known.

**Why it happens:**
It is easy to add `"only use your knowledge up to chapter N"` to the system prompt. It is harder to filter `WHERE narrative_order <= X` in the pgvector similarity query. Teams skip retrieval-level filtering and assume prompt instructions are sufficient. They are not — LLMs will use retrieved context they are instructed to ignore, especially smaller models like llama3.2.

**Consequences:**
A character in Chapter 3 references the villain's true identity revealed in Chapter 20. Fans who are mid-read see a spoiler. Trust breaks immediately and permanently for lore-sensitive users. This is the most brand-damaging failure for the fan audience.

**Prevention:**
- Enforce `narrative_order <= boundary_point` as a hard filter on every pgvector similarity search used for character conversations. This is a WHERE clause on the vector query, not a prompt instruction.
- The existing `narrative_order` column on events is the correct mechanism. Wire it into retrieval before wiring it into prompts.
- Filter applies to: events, character knowledge facts, relationship facts — any table used as RAG source.
- Add an integration test: insert a post-boundary event with distinctive content, run a conversation at the boundary, assert that distinctive content never appears in the response.

**Detection:**
- Log retrieved chunk IDs and their `narrative_order` values for every conversation request. Check that none exceed the requested boundary.
- Include a "canary" event past the boundary in test fixtures and scan responses for canary keywords.

**Phase to address:** Character conversation foundation — retrieval layer must be gated before conversations are wired up.

---

### Pitfall 3: Arc over-segmentation — every chapter becomes its own arc

**What goes wrong:**
The LLM is asked to detect narrative arcs from a list of events. It returns 40 arcs for a 40-chapter book — one per chapter — because chapter boundaries are the most obvious segmentation signal available. The arcs are technically correct but useless: they add no analytical value over the existing chapter/event timeline.

**Why it happens:**
Without explicit grouping criteria, LLMs default to the finest-grain segmentation that fits the data. Academic research confirms that event boundary detection is "inherently subjective" and that LLMs without guidance over-segment. The model treats every tonal shift or setting change as an arc boundary rather than looking for thematic narrative beats.

**Consequences:**
Users see an arc list that mirrors the event timeline exactly. Arc extraction adds UI complexity without adding insight. Users stop using arcs. The manual arc management feature becomes the only useful arc entry point, which means auto-extraction provided no value.

**Prevention:**
- Prompt arc extraction with explicit minimum and maximum arc counts relative to event count. For 30 events, prompt for 4-8 arcs by default.
- Define arc in the prompt: "A narrative arc groups events around a single conflict, goal, or transformation. It should span multiple scenes and have a clear beginning tension and resolution or turning point."
- Use a two-pass approach: first extract candidate arc summaries from event descriptions, then cluster candidates into arcs with a merging step.
- Expose arc granularity as a user-configurable parameter so fans can tune it to their reading of the story.

**Detection:**
- Log the ratio of detected arcs to total events. If ratio > 0.5, flag for review.
- Compare arc span lengths — if median arc covers only 1-2 events, extraction is over-segmented.

**Phase to address:** Arc extraction design — define arc prompt and constraints before writing the extraction call.

---

### Pitfall 4: Arc extraction re-runs do not preserve user-curated arcs

**What goes wrong:**
A user extracts arcs, renames them, merges some, and adds manual arcs. Then they reprocess the story (perhaps with corrected events). Arc extraction runs again and overwrites all manual curation. The user loses their work.

**Why it happens:**
Arc extraction is treated like event extraction — a pipeline step that produces a fresh result on every run. But arcs are a higher-level editorial layer. The same re-extraction-destroys-edits failure mode documented in v1.0 PITFALLS (Pitfall 6) recurs here at the arc level.

**Consequences:**
Users stop curating arcs because they cannot trust the results will survive. Arc management becomes an anxiety-inducing feature rather than a trusted one.

**Prevention:**
- Distinguish auto-extracted arcs from user-curated arcs in the schema. Add a `source` field: `auto | user | merged`.
- On re-extraction, only replace arcs with `source = auto`. Never touch arcs with `source = user` or `source = merged`.
- When auto-arcs change significantly, show a diff to the user and let them decide which auto-arcs to accept, ignore, or merge with existing curation.
- This is the same pattern as the v1.0 curated-record overlay — apply it to the arc table.

**Detection:**
- After any reprocessing, check that user-created arcs still exist with their original names and event groupings.
- Add a migration test: create arc, rename it, re-extract, assert arc still exists.

**Phase to address:** Arc management schema design — source flag must be in the schema from the start.

---

### Pitfall 5: Character conversations hallucinate facts not in retrieved context

**What goes wrong:**
The character is asked a question about story events. The RAG retrieval returns no relevant chunks (retrieval miss), but the LLM fills the gap from its training data about the story or from plausible-sounding invention. The character invents events, relationships, or facts that do not exist in the story data. For fan lore explorers, invented facts are worse than silence.

**Why it happens:**
Semantic search has documented recall gaps — retrieval quality in pure vector search sits around 60-65% precision. For niche or very specific lore questions, the embedding similarity may not surface the right chunks. The LLM, seeing sparse context, generates a confident-sounding answer from parametric memory rather than admitting it does not know. Smaller models like llama3.2 are particularly prone to confident confabulation when context is thin.

**Consequences:**
A fan asks about a specific event. The character invents a plausible but wrong answer. The fan reports it as a bug. If it happens repeatedly, the "knowledge-grounded conversations" feature is perceived as a hallucination machine.

**Prevention:**
- Include an explicit instruction in the system prompt: "If the retrieved story data does not contain information to answer this question, say: 'I don't have clear memory of that' rather than speculating."
- Add a retrieval confidence check: if top retrieved chunk similarity score is below a threshold (e.g., cosine < 0.65), inject a "low confidence" flag into the prompt and instruct the character to hedge.
- Surface retrieved source citations in the conversation UI so users can verify what the character is basing its answer on.
- Consider a hybrid retrieval strategy: combine pgvector similarity search with keyword/full-text search (PostgreSQL `tsvector`) for exact name matches and proper nouns. Hybrid retrieval (RRF fusion) improves recall from ~62% to ~84% in documented benchmarks.

**Detection:**
- Build a test set of lore questions with known answers. Measure citation accuracy.
- Log similarity scores for all retrieved chunks. Monitor for sessions with low average similarity — those are high-hallucination-risk sessions.

**Phase to address:** Character conversation retrieval design — before conversations ship.

---

### Pitfall 6: LlamaIndex ChatMemoryBuffer token limit raises ValueError and crashes the conversation

**What goes wrong:**
LlamaIndex's `ChatMemoryBuffer` has a default token limit. When `initial_token_count` (system prompt + history) exceeds this limit, LlamaIndex raises a `ValueError` rather than gracefully truncating. The conversation endpoint returns a 500 error. This is a documented bug in LlamaIndex GitHub issues.

**Why it happens:**
The default token limit in `ChatMemoryBuffer` is conservative. Long system prompts (character persona + knowledge facts) push initial token count above the limit before any user message is added. The crash happens at session start, not after multiple turns.

**Consequences:**
Conversations for complex characters or characters with many retrieved facts crash immediately. The feature appears broken despite correct implementation.

**Prevention:**
- Set `token_limit` on `ChatMemoryBuffer` to match the Ollama `num_ctx` you have configured (e.g., 8192).
- Implement token counting before creating the `ChatMemoryBuffer`: measure system prompt + initial context length, and trim retrieved facts to fit within budget before instantiating the buffer.
- Add a try/except around buffer creation that catches `ValueError` and falls back to a shorter context window rather than a 500 error.

**Detection:**
- Test conversation startup with a character who has many extracted knowledge facts.
- Add integration test: create a conversation at the maximum supported narrative boundary for a story with many events.

**Phase to address:** Character conversation API implementation.

---

## Moderate Pitfalls

### Pitfall 7: Arc boundaries defined by event list order, not by narrative_order

**What goes wrong:**
Arc extraction is given events in database insertion order or by ID. Events in database order may not reflect narrative order (flashbacks, parallel timelines). Arcs then span the wrong events. A "climax arc" might include events from the beginning and end of the story if the database was populated non-sequentially.

**Prevention:**
Always sort events by `narrative_order` before passing to arc extraction. The `narrative_order` column exists for this reason. Make this the only supported event ordering for arc extraction inputs.

**Phase to address:** Arc extraction implementation.

---

### Pitfall 8: Streaming responses break if FastAPI endpoint is not implemented as async generator

**What goes wrong:**
The character conversation endpoint needs to stream tokens back to the browser for a chat-like feel. A blocking implementation where `Workflow.run()` is awaited in a non-async context blocks the entire FastAPI process, making all other API endpoints unresponsive while a conversation is in progress.

**Why it happens:**
LlamaIndex streaming requires correct async generator syntax. A common mistake is wrapping the synchronous `stream_chat` in a thread rather than using `astream_chat`. The LlamaIndex GitHub issue tracker has multiple reports of streaming hanging with FastAPI due to this.

**Prevention:**
- Use `astream_chat` (async) not `stream_chat` (sync) when integrating with FastAPI.
- Return a `StreamingResponse` with an async generator from the FastAPI endpoint.
- Test that other endpoints remain responsive during a streaming conversation — this is the acceptance criteria.

**Phase to address:** Character conversation streaming implementation.

---

### Pitfall 9: Arc detection prompt is sensitive to event description quality

**What goes wrong:**
Arc extraction quality degrades sharply when event descriptions are brief (one sentence) or generic. The LLM cannot detect thematic patterns from "John talks to Mary" repeated across 15 events. Arcs become arbitrary groupings with no narrative coherence.

**Why it happens:**
Arc detection is a downstream task that depends on extraction quality from Phase 1-3 (v1.0). If event descriptions are thin, the LLM doing arc detection has insufficient signal.

**Prevention:**
- Before arc extraction, check median event description length. If below a threshold (e.g., 50 characters), warn the user that arc quality may be low and suggest re-processing with richer prompts.
- Arc extraction prompt should instruct the model to use character motivations and relationships (also extracted) not just event descriptions.
- Provide the LLM with event summaries that include: participating characters, their known goals at that point, and the consequence of the event.

**Phase to address:** Arc extraction prompt design.

---

### Pitfall 10: Character persona prompt does not encode character voice, only facts

**What goes wrong:**
The system prompt for a character conversation includes extracted facts (what they know, their relationships) but not voice characteristics (how they speak, their worldview, their emotional register). The character sounds like a fact-dispenser rather than a character.

**Why it happens:**
Voice characteristics are not extracted by v1.0 extraction — only events, relationships, and knowledge facts are stored. When building the persona prompt, builders use only what is in the database.

**Consequences:**
Even with perfect knowledge-scoping, the conversation feels hollow. Fans who care about character voice find it off-putting. The feature works technically but fails experientially.

**Prevention:**
- Add a `voice_description` field to the character model — a brief extracted or user-editable characterization of how the character speaks and thinks.
- During persona prompt construction, include the voice description alongside knowledge facts.
- If no voice description exists, include a minimal fallback: first-person voice framed as the character speaking from memory, not as a factual report.
- Allow users to edit the character's voice description from the character detail page.

**Phase to address:** Character conversation prompt design.

---

## Minor Pitfalls

### Pitfall 11: Embedding model mismatch between indexing and retrieval queries

**What goes wrong:**
Story chunks are indexed with `nomic-embed-text` during v1.0 Phase 9. If the conversation retrieval step uses a different embedding model (or a different version), similarity scores are computed in incompatible vector spaces. Retrieved chunks are wrong and similarity scores are meaningless.

**Prevention:**
Hardcode the embedding model name in a single configuration constant shared by both indexing and retrieval paths. Add a startup assertion that the embedding model in the vector index metadata matches the configured retrieval model.

**Phase to address:** Character conversation retrieval implementation.

---

### Pitfall 12: Arc CRUD API does not validate event membership before assignment

**What goes wrong:**
A user assigns an event to an arc. The arc belongs to project A. The event belongs to project B. The API accepts the assignment without a project ownership check. Events from different projects appear in the same arc.

**Prevention:**
Arc assignment must validate that the event's `project_id` matches the arc's `project_id`. This is a backend validation, not a UI concern. Add this as a constraint at the service layer, not just as a UI filter.

**Phase to address:** Arc management API implementation.

---

### Pitfall 13: Conversation session has no timeout, holding Ollama context indefinitely

**What goes wrong:**
A conversation session is started but the user navigates away. The session object persists in memory, holding the LlamaIndex chat engine and Ollama connection alive. Under concurrent usage, multiple zombie sessions exhaust memory.

**Prevention:**
Implement a TTL on conversation sessions. After N minutes of inactivity (e.g., 30 minutes), clean up the session. Store conversation history in the database, not in-process memory, so sessions can be reconstructed if the user returns.

**Phase to address:** Character conversation session management.

---

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| Arc extraction LLM call | Over-segmentation into one arc per event | Explicit min/max arc count in prompt, definition of arc provided |
| Arc extraction LLM call | Ignores narrative_order, uses DB insertion order | Sort events by narrative_order before passing to LLM |
| Arc extraction LLM call | Thin event descriptions degrade arc quality | Check description length, include character motivations in context |
| Arc schema design | Re-extraction destroys user-curated arcs | Add `source` field (auto/user/merged), protect user arcs from overwrite |
| Arc schema design | No arc-to-event ordering within an arc | Store arc-event assignments with position/order field |
| Character conversation retrieval | Knowledge boundary leak (future events surface) | WHERE narrative_order <= boundary on every vector query |
| Character conversation retrieval | Retrieval miss leads to hallucination | Hybrid retrieval (vector + full-text), similarity threshold check |
| Character conversation retrieval | Wrong embedding model used at query time | Single shared embedding model constant, startup assertion |
| Character conversation API | Ollama silent truncation | Set num_ctx >= 8192 per-request, implement token budget tracker |
| Character conversation API | LlamaIndex ChatMemoryBuffer ValueError | Set token_limit to match num_ctx, pre-trim context to fit |
| Character conversation API | Streaming blocks FastAPI process | Use astream_chat + StreamingResponse async generator |
| Character conversation API | Zombie sessions exhausting memory | Session TTL + database-backed history storage |
| Character persona prompt | Character sounds like a fact sheet | Include voice_description field, first-person framing |
| Arc management UI | User cannot tell auto vs. manual arcs | Surface `source` field in UI, distinct visual treatment |

---

## Trust Risks for Fan Audience

These are specific failure modes that break trust with fans and lore explorers, ordered by severity.

| Risk | Trust Impact | Root Cause | Prevention |
|------|-------------|------------|------------|
| Character references future events (spoiler) | CRITICAL — irreversible for some users | Retrieval not filtered by narrative_order | Hard WHERE clause on narrative_order at retrieval layer |
| Character invents story facts that are wrong | HIGH — repeated incidents kill feature adoption | Retrieval miss + LLM confabulation | Hybrid retrieval, similarity threshold, explicit "I don't know" instruction |
| Character changes voice mid-session (persona drift) | HIGH — fans notice character accuracy immediately | Ollama context truncation mid-session | Token budget management, num_ctx configuration |
| Arc names make no sense relative to story | MEDIUM — lowers arc feature value | Over-segmentation or thin event descriptions | Arc granularity controls, description quality check |
| User loses manually named arcs after reprocessing | MEDIUM — teaches users not to trust the system | Re-extraction overwrites curated arcs | source field + protected arc types |
| Character answers with generic LLM voice | MEDIUM — feature feels cheap | Missing voice_description in persona prompt | Add voice characterization to character model |
| Conversation crashes at session start | LOW (visible as bug, not as trust erosion) | ChatMemoryBuffer token limit ValueError | Token budget check before buffer creation |

---

## Integration-Specific Warnings

### Ollama + llama3.2 in Docker Compose

- Default `num_ctx` is 2048. For conversations, this is too small. Set to 8192 minimum.
- Increasing `num_ctx` from 2048 to 8192 adds ~2-4 GB RAM consumption. Test in the Docker Compose environment before committing.
- Ollama does not return a warning when context is truncated. Instrument the token count yourself.
- If VRAM is insufficient for the requested `num_ctx`, Ollama inference slows dramatically or fails silently. Cap at a value tested in the target Docker environment.
- Ollama's streaming API works but requires specific integration with LlamaIndex's async interface. Use `astream_chat`, not `stream_chat`.

### LlamaIndex + pgvector

- `ChatMemoryBuffer.token_limit` must be set to match `num_ctx`. Default mismatch causes ValueError at session start with rich persona prompts.
- pgvector similarity search does not support WHERE on metadata columns by default — you must use the filter parameter in LlamaIndex's vector store query or write raw SQL with WHERE clause before similarity computation.
- The existing `narrative_order` on events is the correct filter column. Verify the LlamaIndex query path passes this filter through to the SQL layer, not just as a post-filter on results.
- Hybrid search (vector + BM25/full-text) requires PostgreSQL `tsvector` on chunk content. If not already present, add a migration. Hybrid retrieval improves recall from ~62% to ~84%.

### Existing v1.0 RAG Pipeline

- The RAG pipeline is wired but not active by default in extraction (`retrieval_context` must be explicitly requested per PROJECT.md). Do not confuse extraction retrieval with conversation retrieval — these are different call sites.
- The `nomic-embed-text` embedding model used in Phase 9 indexing must be the same model used when embedding conversation queries. Confirm the model name in both the indexer configuration and the conversation retrieval path.

---

## Sources

- Ollama context window issues: https://github.com/ollama/ollama/issues/6286 [HIGH — official issue tracker]
- Ollama num_ctx guide: https://www.serverman.co.uk/ai/ollama/ollama-context-window/ [MEDIUM]
- Ollama context truncation behavior: https://news.ycombinator.com/item?id=42833427 [MEDIUM — corroborated by multiple users]
- LlamaIndex streaming FastAPI issues: https://github.com/run-llama/llama_index/issues/10517 [HIGH — official issue tracker]
- LlamaIndex ChatMemoryBuffer token_limit: https://github.com/run-llama/llama_index/discussions/10607 [HIGH — official community]
- LlamaIndex FastAPI streaming guide: https://www.restack.io/docs/llamaindex-knowledge-llamaindex-fastapi-streaming [MEDIUM]
- RAG hallucination and retrieval gaps: https://www.k2view.com/blog/rag-hallucination/ [MEDIUM]
- Hybrid search pgvector recall improvement: https://dev.to/lpossamai/building-hybrid-search-for-rag-combining-pgvector-and-full-text-search-with-reciprocal-rank-fusion-6nk [MEDIUM]
- Temporal RAG for narrative ordering: https://arxiv.org/html/2507.22917 [HIGH — peer reviewed]
- Character hallucination in roleplay: https://aclanthology.org/2025.coling-main.494.pdf [HIGH — peer reviewed]
- Narrative arc segmentation subjectivity: https://aclanthology.org/2022.wnu-1.1.pdf [HIGH — peer reviewed]
- Multi-agent arc extraction for TV series: https://arxiv.org/html/2503.04817v1 [MEDIUM — recent]
- Story consistency bugs in LLMs: https://arxiv.org/html/2603.05890v1 [HIGH — peer reviewed]
- Fan community trust and AI transparency: https://www.tandfonline.com/doi/full/10.1080/10447318.2025.2531272 [HIGH — peer reviewed]
- RAG retrieval strategy mistakes: https://ranjankumar.in/rag-wrong-retrieval-strategy [MEDIUM]

---
*Pitfalls research for: v1.1 arc detection and character conversations*
*Researched: 2026-05-07*
