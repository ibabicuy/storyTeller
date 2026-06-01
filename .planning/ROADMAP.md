# Roadmap: Narrative Intelligence Platform

## Milestones

- ✅ **v1.0 MVP** — Phases 1–9 (shipped 2026-04-22)
- 🚧 **v1.1 Story Arcs & Character Conversations** — Phases 10–15 (in progress)

## Phases

<details>
<summary>✅ v1.0 MVP (Phases 1–9) — SHIPPED 2026-04-22</summary>

- [x] **Phase 1: Canonical Story Foundation** - 5/5 plans — completed 2026-04-10
- [x] **Phase 2: Ingestion Orchestration** - 3/3 plans — completed 2026-04-10
- [x] **Phase 3: Reviewable Extraction** - 3/3 plans — completed 2026-04-11
- [x] **Phase 4: Manual Curation** - 4/4 plans — completed 2026-04-11
- [x] **Phase 5: Exploration UI** - 4/4 plans — completed 2026-04-11
- [x] **Phase 6: Relationship & Knowledge Views** - 2/2 plans — completed 2026-04-11
- [x] **Phase 7: UI Polish & Interactivity** - 6/6 plans — completed 2026-04-11
- [x] **Phase 8: Graph Visualization** - 3/3 plans — completed 2026-04-11
- [x] **Phase 9: Story Indexing with LlamaIndex** - 4/4 plans — completed 2026-04-21

Full phase details: `.planning/milestones/v1.0-ROADMAP.md`

</details>

### 🚧 v1.1 Story Arcs & Character Conversations (In Progress)

**Milestone Goal:** Users can extract and organize story arcs, then have grounded in-character conversations scoped to a narrative moment.

- [x] **Phase 10: Arc Data Foundation** - DB schema, migration, extraction pipeline wired (completed 2026-05-08)
- [x] **Phase 11: Arc CRUD API** - Full arc management endpoints for create, rename, delete, event membership (completed 2026-05-08)
- [ ] **Phase 12: Arc Exploration UI** - Arcs tab, arc browsing, narrative/chronological timeline toggle
- [ ] **Phase 13: Conversation Backend** - Hybrid retrieval, knowledge boundary enforcement, streaming SSE endpoint
- [ ] **Phase 14: Conversation UI** - Streaming chat panel from character detail, session persistence and resumption
- [ ] **Phase 15: Arc & Event Conversation Entry Points** - Conversation start from arc and event context

## Phase Details

### Phase 10: Arc Data Foundation
**Goal**: Story arcs exist in the database and are auto-populated during processing, ready for any surface to consume
**Depends on**: Phase 9 (LlamaIndex story indexing)
**Requirements**: ARC-01, ARC-03, ARC-08
**Success Criteria** (what must be TRUE):
  1. Processing a story document produces `story_arc` rows in the database, each with a name, description, and boundary markers
  2. Events in a processed story have a `chronological_order` value extracted from in-world time markers, distinct from their narrative position
  3. An event can belong to multiple arcs simultaneously via `story_arc_event` rows with no data integrity errors
  4. Re-processing a story replaces auto-extracted arcs without deleting manually created arcs (origin field enforced)
**Plans**: 3 plans

Plans:
- [x] 10-01-PLAN.md — Test stubs (Wave 0 Nyquist: 7 failing test stubs for ARC-01, ARC-03, ARC-08)
- [x] 10-02-PLAN.md — Schema migration (0003_arc_data_foundation) + SQLAlchemy models (StoryArc, StoryArcEvent, chronological_order)
- [x] 10-03-PLAN.md — Arc extraction service (heuristic + LLM grouper) + pipeline hook + [BLOCKING] migration apply

### Phase 11: Arc CRUD API
**Goal**: Users can manage arcs programmatically — the full API surface for arc and event-membership operations is available and tested
**Depends on**: Phase 10
**Requirements**: ARC-04, ARC-05, ARC-06
**Success Criteria** (what must be TRUE):
  1. A new named arc can be created for a project via API and retrieved in subsequent list calls
  2. An event can be added to an arc and removed from it without affecting other arc memberships for that event
  3. An arc can be renamed and the new name is reflected in all subsequent reads
  4. An arc can be deleted and all its event-membership rows are removed with it
**Plans**: 3 plans

Plans:
- [x] 11-01-PLAN.md — Wave 0 test stubs (10 failing tests for ARC-04, ARC-05, ARC-06)
- [x] 11-02-PLAN.md — Pydantic schemas (arcs.py) + SQLAlchemy repository (arcs.py)
- [x] 11-03-PLAN.md — FastAPI arc router (7 endpoints) + main.py registration

### Phase 12: Arc Exploration UI
**Goal**: Users can see, browse, and navigate story arcs in the project workspace and toggle the timeline between narrative and chronological order
**Depends on**: Phase 11
**Requirements**: ARC-02, ARC-07
**Success Criteria** (what must be TRUE):
  1. The project workspace has an Arcs tab where all arcs for the project are listed with their member events
  2. Selecting an arc shows which events belong to it, distinguishing auto-extracted arcs from manually created ones
  3. The timeline view has a toggle that switches event ordering between narrative order (story position) and chronological order (in-world time)
  4. User can create, rename, and delete arcs and add/remove events from arcs directly in the UI
**Plans**: 5 plans

Plans:
- [x] 12-01-PLAN.md — Wave 0: failing pytest stubs for chronologicalOrder in timeline response (ARC-07)
- [x] 12-02-PLAN.md — Wave 1: backend chronologicalOrder schema extension + frontend arc contracts + API client functions
- [x] 12-03-PLAN.md — Wave 2: ProjectArcsView + ProjectArcCard + ProjectArcEventPicker components (ARC-02)
- [x] 12-04-PLAN.md — Wave 2: ProjectTimelineView order toggle + arc-name badges (ARC-07)
- [x] 12-05-PLAN.md — Wave 3: Workspace wiring — 5th Arcs tab + eventArcMap + grid-cols-5

### Phase 13: Conversation Backend
**Goal**: A streaming, knowledge-bounded conversation endpoint exists that responds in character using only facts the character would know up to a chosen story boundary
**Depends on**: Phase 10
**Requirements**: CONV-04, CONV-05, CONV-06, CONV-07, CONV-08, RETR-01, RETR-02
**Success Criteria** (what must be TRUE):
  1. A conversation endpoint streams token-by-token responses as server-sent events; other API endpoints remain responsive during streaming
  2. Character responses reference only events and knowledge facts with chronological_order at or before the selected boundary — a canary event past the boundary never appears in responses
  3. When retrieval returns no relevant context, the character responds with an in-persona "I don't know" phrase rather than confabulating plausible lore
  4. Conversation sessions are persisted server-side; a session can be retrieved and a subsequent message appended to the existing history
  5. Hybrid search (pgvector similarity + PostgreSQL full-text) is used for all conversation retrieval, improving recall over vector-only search
**Plans**: 5 plans

Plans:
**Wave 1**
- [x] 13-01-PLAN.md — Wave 0: failing test stubs for all 7 requirements (CONV-04/05/06/07/08, RETR-01/02)
- [x] 13-02-PLAN.md — Wave 1: ConversationSession + ConversationMessage ORM models + Alembic migration 0004
- [x] 13-03-PLAN.md — Wave 1: Conversation service layer — config, provider protocol, Ollama/OpenAI providers, prompt builder

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 13-04-PLAN.md — Wave 2: Boundary-aware hybrid retrieval service (pre-SQL filter + vector + raw FTS + post-filter)

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 13-05-PLAN.md — Wave 3: Pydantic schemas + repository + conversations API router (5 endpoints) + main.py registration

### Phase 14: Conversation UI
**Goal**: Users can open a chat panel from the character detail page, send messages, see streaming responses, and resume previous conversations
**Depends on**: Phase 13
**Requirements**: CONV-01, CONV-07, CONV-08
**Success Criteria** (what must be TRUE):
  1. A "Chat" button on the character detail page opens a conversation panel pre-populated with the character's name and the selected knowledge boundary
  2. Messages stream token-by-token into the chat panel using fetch() + ReadableStream; the boundary label is always visible
  3. Previous conversations for a project are listed and can be resumed, restoring the full prior message history
  4. Conversation history sent per-turn is capped client-side to prevent context overflow
**Plans**: TBD
**UI hint**: yes

### Phase 15: Arc & Event Conversation Entry Points
**Goal**: Users can start a character conversation from an arc or a specific event, with the knowledge boundary pre-set to that arc's end or event's position
**Depends on**: Phase 14
**Requirements**: CONV-02, CONV-03
**Success Criteria** (what must be TRUE):
  1. A specific event in the timeline has a "Chat" action that opens a conversation with the knowledge boundary pre-set to that event's chronological position
  2. An arc detail view has a "Chat" action that opens a conversation with the boundary pre-set to the chronological endpoint of the arc's events
  3. The pre-set boundary from an arc or event entry point is visible and editable in the conversation panel before sending the first message
**Plans**: TBD
**UI hint**: yes

## Progress

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 1. Canonical Story Foundation | v1.0 | 5/5 | Complete | 2026-04-10 |
| 2. Ingestion Orchestration | v1.0 | 3/3 | Complete | 2026-04-10 |
| 3. Reviewable Extraction | v1.0 | 3/3 | Complete | 2026-04-11 |
| 4. Manual Curation | v1.0 | 4/4 | Complete | 2026-04-11 |
| 5. Exploration UI | v1.0 | 4/4 | Complete | 2026-04-11 |
| 6. Relationship & Knowledge Views | v1.0 | 2/2 | Complete | 2026-04-11 |
| 7. UI Polish & Interactivity | v1.0 | 6/6 | Complete | 2026-04-11 |
| 8. Graph Visualization | v1.0 | 3/3 | Complete | 2026-04-11 |
| 9. Story Indexing with LlamaIndex | v1.0 | 4/4 | Complete | 2026-04-21 |
| 10. Arc Data Foundation | v1.1 | 3/3 | Complete    | 2026-05-08 |
| 11. Arc CRUD API | v1.1 | 3/3 | Complete    | 2026-05-08 |
| 12. Arc Exploration UI | v1.1 | 5/5 | Complete    | 2026-05-26 |
| 13. Conversation Backend | v1.1 | 5/5 | Complete    | 2026-05-27 |
| 14. Conversation UI | v1.1 | 0/? | Not started | - |
| 15. Arc & Event Conversation Entry Points | v1.1 | 0/? | Not started | - |
