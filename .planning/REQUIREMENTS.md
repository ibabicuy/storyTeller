# Requirements: Narrative Intelligence Platform

**Defined:** 2026-05-07
**Core Value:** Make complex fictional narratives explorable and understandable by turning raw story text into a living story graph that users can inspect and refine.

## v1.1 Requirements

Requirements for v1.1 milestone. Each maps to roadmap phases.

### Story Arcs

- [ ] **ARC-01**: System extracts narrative arcs from story events during processing using LLM
- [ ] **ARC-02**: User can browse extracted arcs and see which events belong to each arc
- [ ] **ARC-03**: Events can belong to multiple arcs simultaneously
- [ ] **ARC-04**: User can create a named arc manually
- [ ] **ARC-05**: User can add or remove events from any arc
- [ ] **ARC-06**: User can rename or delete an arc
- [x] **ARC-07**: Timeline view supports both narrative order and chronological order — user can toggle between them
- [ ] **ARC-08**: System extracts chronological ordering from story events during processing (time markers, dates, relative in-world positioning)

### Character Conversations

- [ ] **CONV-01**: User can start a conversation with a character from the character detail page
- [ ] **CONV-02**: User can start a conversation with a character from a specific event
- [ ] **CONV-03**: User can start a conversation with a character scoped to an arc
- [ ] **CONV-04**: User selects a chronological story boundary before conversation — limits character knowledge to what they experienced up to that in-world point
- [ ] **CONV-05**: Character responses are grounded in extracted knowledge facts, relationships, and events up to the selected chronological boundary
- [ ] **CONV-06**: Character responds in-persona; uses graceful ignorance phrases when hitting knowledge gaps
- [ ] **CONV-07**: Conversation history is saved server-side and resumable
- [ ] **CONV-08**: User can view and resume previous conversations from within the project

### Retrieval

- [ ] **RETR-01**: Story retrieval uses hybrid search (pgvector similarity + PostgreSQL full-text) for improved recall
- [ ] **RETR-02**: Retrieval enforces chronological boundary via SQL WHERE on chronological_order before returning context to conversations

## Future Requirements

Deferred to v1.2+.

### Narrative Intelligence

- **INTEL-01**: User can query grounded story facts in natural language and receive cited answers.
- **INTEL-02**: System flags contradictions or ambiguities as review signals with supporting evidence.
- **INTEL-03**: System models deeper character knowledge-state transitions over time beyond the initial v1 scope.
- **INTEL-04**: System groups events into arcs, subplots, factions, or themes automatically.

### Sharing and Comparison

- **SHARE-01**: User can publish a read-only lore atlas for a project.
- **SHARE-02**: User can compare multiple adaptations or editions of the same story.

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Drag-and-drop arc assignment | Polish-phase UX; filter-based assignment is sufficient for v1.1 |
| Arc comparison view | Polish feature; defer to v1.2 |
| Conversation confidence indicators | Requires additional metadata tracking; defer |
| Real-time collaborative conversations | High complexity; not required for single-user validation |
| Conversation export | Not core to fan/lore explorer workflow in v1.1 |
| Hybrid retrieval BM25 (external) | PostgreSQL tsvector covers the need without adding another service |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| ARC-01 | Phase 10 | Pending |
| ARC-03 | Phase 10 | Pending |
| ARC-08 | Phase 10 | Pending |
| ARC-04 | Phase 11 | Pending |
| ARC-05 | Phase 11 | Pending |
| ARC-06 | Phase 11 | Pending |
| ARC-02 | Phase 12 | Pending |
| ARC-07 | Phase 12 | Complete |
| CONV-04 | Phase 13 | Pending |
| CONV-05 | Phase 13 | Pending |
| CONV-06 | Phase 13 | Pending |
| CONV-07 | Phase 13 | Pending |
| CONV-08 | Phase 13 | Pending |
| RETR-01 | Phase 13 | Pending |
| RETR-02 | Phase 13 | Pending |
| CONV-01 | Phase 14 | Pending |
| CONV-02 | Phase 15 | Pending |
| CONV-03 | Phase 15 | Pending |

**Coverage:**
- v1.1 requirements: 18 total
- Mapped to phases: 18 (complete)
- Unmapped: 0

---
*Requirements defined: 2026-05-07*
*Last updated: 2026-05-07 after roadmap creation (Phases 10–15)*
