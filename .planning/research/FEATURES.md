# Feature Landscape: Story Arcs & Character Conversations (v1.1)

**Domain:** Narrative intelligence — arc extraction + knowledge-scoped in-character chat
**Researched:** 2026-05-07
**Milestone context:** Adding to an existing extraction and exploration platform (v1.0 already ships characters, events, locations, orgs, relationships, knowledge facts, RAG indexing)

---

## Existing System Constraints (Dependencies)

Arc and conversation features build directly on v1.0 structures. Knowing what exists prevents re-inventing and informs what the new features can assume:

| Existing Asset | What the New Features Can Use |
|----------------|-------------------------------|
| `NarrativeRecord` with `record_type="event"` + `narrative_order` int | Arc events come from here; order is the spoiler boundary key |
| `NarrativeRecord` with `record_type="character"` + `knowledgeFacts` (already displayed in character detail) | Character persona built from these facts scoped by `narrative_order` |
| `CuratedRecord` overlay system | Arc records follow the same curated-record pattern; manual edits preserve extraction history |
| `EvidenceLink` + `SourceSpan` with `excerpt_text` | Source excerpts back arc summaries and conversation citations |
| `spoiler_boundary` filter on exploration | Arc endpoint = spoiler boundary; conversation knowledge scope reuses this mechanism |
| LlamaIndex + pgvector RAG pipeline (wired, not active by default) | Conversation retrieval backend; retrieval_context must be activated per query |
| `ProcessingRun` stage pipeline | Arc extraction runs inside the existing extraction stage; no new pipeline architecture needed |

---

## Table Stakes

Features users expect from arc browsing and in-character chat. Missing any of these makes the product feel broken or unsafe.

### Arc Extraction

| Feature | Why Expected | Complexity | Dependency on Existing System |
|---------|--------------|------------|-------------------------------|
| Arcs detected automatically during processing | Users expect AI to do the initial grouping work, not start from blank | Medium | Runs in extraction stage alongside character/event extraction; uses extracted events as input |
| Each arc has a name, summary, and ordered event list | Users need to identify and navigate arcs; a nameless list of events is unusable | Low | Arc = NarrativeRecord(record_type="arc") with `events` list in attributes_json |
| Arcs surface in the timeline view alongside events | Timeline is the primary navigation surface; arcs without timeline presence are invisible | Medium | Timeline filter/layer on existing event timeline |
| Arc count and names visible on project overview | Users need to know how many arcs were found before diving in | Low | Project overview card already shows extraction counts |
| Arcs respect spoiler boundary | Arc list must not reveal arc names/events beyond the user's chosen read position | Low | Reuse `_within_spoiler_boundary()` on arc `narrative_order` |

### Arc Management

| Feature | Why Expected | Complexity | Dependency |
|---------|--------------|------------|------------|
| Create arc manually (name + optional description) | AI extraction misses subplots; users must be able to add what is missing | Low | New arc NarrativeRecord + CuratedRecord, same pattern |
| Add/remove events from an arc | Core grouping action; without it arc management is read-only | Medium | Many-to-many join between arc and event records |
| Rename and re-describe arcs | AI names are generic; users need ownership of naming | Low | CuratedRecord overlay edit (already works for characters/events) |
| See which events belong to which arc(s) | Events can belong to multiple arcs (e.g., an event in both the romance subplot and the main quest) | Low | Event detail shows arc membership badges |
| Delete an arc (without deleting its events) | Users need to reject bad AI groupings | Low | Soft delete on CuratedRecord; events remain |

### Character Conversations

| Feature | Why Expected | Complexity | Dependency |
|---------|--------------|------------|------------|
| Chat entry point from character detail page | The natural place users encounter a character; "Talk to this character" is an obvious CTA | Low | Character detail already exists; add conversation button |
| Character responds in first person, using their name and traits | Users expect immersion; third-person narration breaks the illusion | Low | System prompt with character identity from extracted attributes |
| Knowledge boundary: character only knows events up to the selected narrative point | This is the core safety contract of the feature; without it the character reveals spoilers or invents facts | High | Filter events/facts by `narrative_order <= boundary`; pass only those to context |
| Fallback response when asked about unknown information | Without this, the LLM invents facts (hallucination); the character must say "I don't know that yet" in a way that stays in character | High | Explicit instruction in system prompt; no RAG result = no confident answer |
| Conversation persists within a session | Users ask multi-turn questions; each turn must see prior exchange | Low | Client-side conversation state; no server persistence needed for v1.1 |
| Clear label showing character name and narrative boundary | Users need to know the knowledge scope at all times; ambiguity erodes trust | Low | UI header on conversation panel showing "Talking to [Character] as of [Event/Arc]" |

---

## Differentiators

Features that set this product apart from generic AI chat. Not expected at launch, but valued by lore-explorer users.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Citation of source events in conversation responses | "I know this because of [event excerpt]" proves the character is grounded in the text, not hallucinating | High | Requires structured RAG output with evidence links; citations rendered as collapsible source excerpts |
| Arc entry point for conversations | Start a conversation scoped to an entire arc endpoint, not just a single event — "talk to this character at the end of the betrayal arc" | Medium | Arc endpoint = max narrative_order of arc's events; reuses conversation machinery |
| Event entry point for conversations | "What were you thinking at [event name]?" — conversation scoped exactly to that narrative moment | Medium | Event detail page entry point; narrative_order = that event's order |
| Relationship-aware character voice | Character references their known relationships naturally ("Mirelle and I disagree on…") | Medium | Pass character's relationship records (filtered by boundary) into context |
| Arc comparison view | Show two arcs side-by-side on the timeline to see overlap and divergence | Medium | Purely frontend; useful for complex multi-protagonist stories |
| Confidence indicator on conversation responses | Visual signal when retrieved context is thin (few matching facts) vs. rich | Medium | Based on retrieval hit count; low hits = hedged response + indicator |

---

## Anti-Features

Things to explicitly NOT build in v1.1. Each has a reason and a safer alternative.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Open-ended creative roleplay / scene generation | Scope creep into generative fiction; breaks the lore-grounded contract; high moderation risk | Keep character answers factual and bounded; reject requests for "write a scene where you…" |
| Persistent conversation history across sessions (server-side) | Auth, storage, privacy complexity for marginal v1.1 value | Session-scoped memory only; if persistence is added, tie it to a v1.2 user accounts milestone |
| Character-to-character dialogue generation | Users ask one character about another — answering that is fine; generating a dialogue between two characters is generative fiction | Scope to single-character Q&A only |
| Auto-arc assignment on every reprocessing run | Forces user curation choices to reset whenever re-extraction runs | Arc records use CuratedRecord overlays; re-extraction creates new NarrativeRecord arcs but does not overwrite user curation |
| Arc-based plot hole detection | Requires cross-arc consistency reasoning; too unreliable without proven extraction quality | Listed in PROJECT.md as out of scope; defer to v1.2+ |
| "Improve arc" or "suggest missing events" AI action | Generative story editing is not the product shape for v1.1 | Provide AI extraction; user curates manually |
| Free-form "ask the story anything" chat surface mixed with character chat | Blurs boundary between character chat and RAG query; confuses users about what mode they are in | Expose RAG query as a separate, clearly labeled "Story Search" surface (already in v1.1 requirements) |

---

## What "Grounded" Means vs. "Hallucinated"

This distinction is the most critical quality gate for character conversations.

### Grounded Response

A response is grounded when every claim the character makes can be traced back to:
1. An extracted event the character participated in (filtered by `narrative_order <= boundary`)
2. A knowledge fact extracted for that character (filtered by `narrative_order <= boundary`)
3. A relationship record involving that character (filtered by `narrative_order <= boundary`)
4. A direct quote or paraphrase of a source excerpt (linked via EvidenceLink)

Grounded responses may still be expressed creatively in the character's voice, but the underlying facts come from the indexed story, not from the LLM's training data.

### Hallucinated Response

A response is hallucinated when the character:
- States facts not in their extracted knowledge (e.g., knows about an event they did not participate in, especially beyond the boundary)
- Invents details about themselves, other characters, or locations that differ from the extracted records
- Correctly refuses to answer out-of-scope questions but then answers anyway ("I should not know this, but...")
- Breaks character by referencing the story as a story ("As a character in this narrative...")

### Why Standard RAG Is Not Enough (HIGH confidence)

Research distinguishes character hallucination — generating responses inconsistent with a defined character's identity or knowledge — from standard LLM hallucination. Standard RAG mitigates factual hallucination by retrieving external knowledge, but character hallucination requires persona-specific guardrails: the model must be explicitly constrained to only claim knowledge it was given, and must have scripted in-character refusal patterns for gaps. Common techniques like general RAG plus a light persona prompt are insufficient; the system prompt must be structured around the character's exact knowledge state.

### Prevention Approach

System prompt structure required:

```
You are [character name]. [1-2 sentence identity from extracted profile].
You only know what you have personally experienced or been told about up to [boundary description].
Specifically, you know about: [bullet list of filtered events and facts].
Your known relationships: [filtered relationship list].
If asked about something not in your knowledge, say so in character.
Say "I have not heard of that" or "That has not reached me yet" rather than breaking character.
Never invent facts. Never refer to yourself as fictional.
```

Retrieval requirement: Every conversation turn must retrieve filtered narrative chunks (events, facts, relationships where `narrative_order <= boundary`) before generating. Without retrieval, the LLM defaults to training data and hallucination risk increases sharply.

In-character refusal pattern: "I haven't heard of that" or "That sounds like something I haven't encountered" is better than breaking character with "I don't have information about that." The system prompt must give the character permission and specific phrasing for graceful ignorance.

---

## Feature Dependencies

```
event records (narrative_order) ──────> arc extraction input
event records (narrative_order) ──────> conversation knowledge boundary filter
character records ─────────────────── > conversation persona (name, traits, relationships)
knowledge_fact records ────────────── > conversation context (filtered by boundary)
relationship records ──────────────── > conversation context (filtered by boundary)
EvidenceLink + SourceSpan ─────────── > citation rendering in conversation responses
LlamaIndex RAG pipeline ───────────── > conversation retrieval (must be activated, currently opt-in)
arc records ────────────────────────── > arc entry point for conversations (arc endpoint = max narrative_order of arc events)
spoiler_boundary filter ───────────── > reused as conversation knowledge boundary mechanism
```

---

## Arc Grouping UX Patterns

Based on research into existing tools (Aeon Timeline, Milanote) and NLP arc detection systems:

**Filter-based assignment (recommended for v1.1):** Show all events in the timeline; user filters by arc and sees which events belong. Assignment happens via event detail (checkbox/select). This is Aeon Timeline V3's approach and is the lowest-friction implementation against the existing timeline.

**Drag-to-arc (defer):** Aeon Timeline V2 had drag-drop event-to-arc. This is desirable but requires a more complex split-panel layout. Defer to a later polish phase.

**AI arc naming conventions (inform extraction prompt):** Academic research on automated arc detection (multi-agent NLP, 2025) shows arcs cluster around character-focused threads (per-character arcs), relationship dynamics, and thematic/professional storylines. The extraction prompt should detect at least: main plot arc, per-protagonist character arc, and named subplots. Arcs should output: title, description, ordered list of event IDs with per-event progression notes.

**Many-to-many arc membership:** Events belong to multiple arcs. A betrayal event may be part of both the "Alliance arc" and "Mirelle's character arc." The data model must allow this (join table, not a single arc_id on events).

---

## MVP Recommendation for v1.1

Prioritize in this order:

1. **Arc extraction in pipeline** — auto-detect arcs during processing; store as NarrativeRecord(record_type="arc") with ordered event list. No arc = no arc management. This is the prerequisite for everything else.
2. **Arc browsing** — arc list view, arc detail with event list, arc labels on timeline. Read-only first.
3. **Arc management** — create/rename/delete arcs, add/remove events. Enables curation of AI output.
4. **Character conversation from character detail** — the primary entry point; scoped to "latest known" by default (max narrative_order of that character's events).
5. **Knowledge boundary selection** — user picks the narrative point (event or arc endpoint) before or during conversation. The boundary label must be displayed prominently.
6. **In-character refusal for unknown facts** — system prompt must include explicit graceful-ignorance instructions. Non-negotiable for trust.

Defer to later polish:

- Source citation in conversation responses (desirable but requires structured RAG output; the RAG pipeline must first be activated and verified working)
- Event and arc entry points for conversation (add after character-detail entry point is stable)
- Drag-drop arc assignment UI
- Confidence indicator on responses
- Arc comparison view

---

## Complexity Notes

| Feature Area | Complexity Driver |
|--------------|------------------|
| Arc extraction prompt | Medium — must reliably cluster events without over-splitting into trivial arcs or under-splitting into one blob; prompt engineering effort required |
| Knowledge boundary filtering | Medium-High — must filter across three record types (events, facts, relationships) consistently; boundary = narrative_order int, but events with null narrative_order need a handling rule |
| Conversation grounding (preventing hallucination) | High — character hallucination is distinct from standard LLM hallucination; RAG alone is insufficient; requires system prompt discipline + retrieval activation + explicit negative instructions |
| Conversation multi-turn state | Low — client-side state; FastAPI endpoint receives full conversation history per turn |
| Arc many-to-many data model | Medium — needs a new join table (arc_events or similar); CuratedRecord overlay for arcs needs to carry event membership list |
| LlamaIndex retrieval activation | Medium — pipeline is wired but retrieval_context must be explicitly requested; conversation service must call retrieval with boundary filter metadata before each LLM call |

---

## Sources

- Multi-Agent System for AI-Assisted Extraction of Narrative Arcs (2025): https://arxiv.org/html/2503.04817v1 — HIGH confidence
- RoleBreak: Character Hallucination as a Jailbreak Attack in Role-Playing Systems: https://arxiv.org/html/2409.16727v1 — HIGH confidence (distinguishes character hallucination from standard hallucination)
- Persona Vectors — Anthropic Research: https://www.anthropic.com/research/persona-vectors — HIGH confidence
- SCORE: Story Coherence and Retrieval Enhancement for AI Narratives (2025): https://arxiv.org/html/2503.23512v1 — HIGH confidence
- Advanced RAG with Metadata Filtering (LlamaIndex): https://akash-mathur.medium.com/advanced-rag-optimizing-retrieval-with-additional-context-metadata-using-llamaindex-aeaa32d7aa2f — MEDIUM confidence
- Aeon Timeline arc management UX: https://forum.timeline.app/t/drag-drop-events-to-story-arcs-in-timeline/395 — MEDIUM confidence
- Designing Character in AI — persona-driven LLM system lessons: https://medium.com/@mervebdurna/designing-character-in-ai-lessons-learned-from-building-a-persona-driven-llm-system-47e595b79c43 — MEDIUM confidence

---
*Feature research for: v1.1 Story Arcs and Character Conversations*
*Researched: 2026-05-07*
