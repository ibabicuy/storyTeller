# Requirements: Narrative Intelligence Platform

**Defined:** 2026-04-09
**Core Value:** Make complex fictional narratives explorable and understandable by turning raw story text into a living story graph that users can inspect and refine.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Ingestion

- [ ] **INGEST-01**: User can create a project by uploading a story file or pasting story text.
- [x] **INGEST-02**: User can submit PDF, DOCX, EPUB, TXT, and pasted text as story inputs.
- [x] **INGEST-03**: User can see processing status for an uploaded story from ingestion through extraction completion.
- [x] **INGEST-04**: User can re-run story processing for an existing project without creating a duplicate project.

### Extraction

- [x] **EXTRACT-01**: System extracts characters from the uploaded story into structured records.
- [x] **EXTRACT-02**: System extracts events from the uploaded story into structured records.
- [x] **EXTRACT-03**: System extracts locations and organizations from the uploaded story into structured records.
- [ ] **EXTRACT-04**: System stores supporting source evidence for extracted narrative records.
- [ ] **EXTRACT-05**: System preserves project data and extracted records across sessions.

### Character Views

- [ ] **CHAR-01**: User can view a character page with name, aliases, summary, related entities, and source evidence.
- [ ] **CHAR-02**: User can browse a visual character view showing extracted characters for the story.
- [x] **CHAR-03**: User can navigate from a character to related events and relationships.

### Timeline and Events

- [ ] **TIME-01**: User can view extracted events in a timeline interface.
- [ ] **TIME-02**: User can browse a visual event view that makes event ordering and metadata explorable.
- [ ] **TIME-03**: User can filter timeline events by character, location, or story section when that data exists.
- [ ] **TIME-04**: User can inspect source evidence for a timeline event.

### Relationships and Knowledge

- [x] **REL-01**: User can view extracted relationships between characters and other story entities.
- [x] **REL-02**: User can inspect what narrative evidence supports an extracted relationship.
- [x] **KNOW-01**: User can view the extracted knowledge state for a character within the scope supported by v1 extraction.

### Exploration

- [ ] **EXP-01**: User can search across extracted characters, events, locations, organizations, and aliases within a project.
- [ ] **EXP-02**: User can filter exploration views to narrow results to a relevant subset of the story.
- [x] **EXP-03**: User can navigate between connected characters, events, and relationships without losing project context.
- [ ] **EXP-04**: User can limit exploration to a selected chapter, episode, or equivalent story progress boundary to avoid spoilers.

### Manual Curation

- [x] **CURATE-01**: User can edit an extracted character record to correct mistakes.
- [x] **CURATE-02**: User can edit an extracted event record to correct mistakes.
- [x] **CURATE-03**: User can merge duplicate extracted characters when the system created multiple records for the same person.
- [x] **CURATE-04**: User can edit or remove an incorrect extracted relationship.
- [x] **CURATE-05**: User can save manual corrections so they remain available when the project is reopened.

### Visual & Interaction Quality

- [ ] **UI-01**: All exploration and curation surfaces share a consistent visual language — typography, color, spacing, and elevation are intentional and cohesive.
- [ ] **UI-02**: Interactive transitions (panel opens, card selections, drawer animations, tab switches) use smooth micro-animations that reinforce spatial context.
- [ ] **UI-03**: The product feels production-grade across all views with no jarring style inconsistencies between phases.

### Graph Visualization

- [ ] **GRAPH-01**: User can view character relationships as an interactive 2D force-directed graph within the project exploration workspace.
- [ ] **GRAPH-02**: User can switch between 2D and 3D graph modes for the character relationship graph and the event timeline graph.
- [ ] **GRAPH-03**: Clicking a node in the graph opens the entity detail panel without leaving the graph view.
- [ ] **GRAPH-04**: The graph respects shared search, filter, and spoiler-boundary state from the rest of the exploration workspace.

### Story Indexing

- [ ] **INDEX-01**: Story text is chunked, embedded, and persisted to a LlamaIndex-backed store per project revision.
- [ ] **INDEX-02**: Backend exposes a retrieval interface (semantic search + chunk fetch) that other services can call to pull relevant story passages for a query.
- [ ] **INDEX-03**: Re-ingestion re-indexes the story and invalidates the previous index without leaving orphaned embeddings.

### Prompt Engineering & Experimentation

- [ ] **PROMPT-01**: Extraction uses a LangChain chain (prompt template + output parser) that retrieves story context through the LlamaIndex interface instead of raw string concatenation.
- [ ] **PROMPT-02**: Prompt variants can be defined, run against a test corpus, and compared via LangSmith tracing or a local evaluation harness.
- [ ] **PROMPT-03**: Extraction accuracy improves over the baseline prompt through at least one tracked experiment iteration.

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Narrative Intelligence

- **INTEL-01**: User can query grounded story facts in natural language and receive cited answers.
- **INTEL-02**: System flags contradictions or ambiguities as review signals with supporting evidence.
- **INTEL-03**: System models deeper character knowledge-state transitions over time beyond the initial v1 scope.
- **INTEL-04**: System groups events into arcs, subplots, factions, or themes automatically.

### Sharing and Comparison

- **SHARE-01**: User can publish a read-only lore atlas for a project.
- **SHARE-02**: User can compare multiple adaptations or editions of the same story.

### Collaboration and Authoring

- **COLLAB-01**: Multiple users can collaborate on the same project with edit controls and history.
- **COLLAB-02**: User can chat with AI character personas grounded in project data.
- **COLLAB-03**: User can use writer-facing authoring workflows for drafting or narrative planning.

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Automatic plot-hole detection as a definitive MVP promise | Too error-prone before the canonical narrative model and correction loop are proven trustworthy |
| AI character roleplay chat in v1 | Pulls the product away from trustworthy narrative exploration and toward hallucination-heavy interaction |
| Open public wiki editing in v1 | Adds moderation, permissions, and canon-governance complexity before the single-user workflow is stable |
| Real-time collaborative editing in v1 | High implementation complexity and not required to validate the core exploration workflow |
| Writer-focused drafting suite in v1 | Expands into a different market before the fan/lore exploration use case is validated |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| INGEST-01 | Phase 1 | Pending |
| INGEST-02 | Phase 2 | Complete |
| INGEST-03 | Phase 2 | Complete |
| INGEST-04 | Phase 2 | Complete |
| EXTRACT-01 | Phase 3 | Complete |
| EXTRACT-02 | Phase 3 | Complete |
| EXTRACT-03 | Phase 3 | Complete |
| EXTRACT-04 | Phase 1 | Pending |
| EXTRACT-05 | Phase 1 | Pending |
| CHAR-01 | Phase 5 | Pending |
| CHAR-02 | Phase 5 | Pending |
| CHAR-03 | Phase 6 | Complete |
| TIME-01 | Phase 5 | Pending |
| TIME-02 | Phase 5 | Pending |
| TIME-03 | Phase 5 | Pending |
| TIME-04 | Phase 5 | Pending |
| REL-01 | Phase 6 | Complete |
| REL-02 | Phase 6 | Complete |
| KNOW-01 | Phase 6 | Complete |
| EXP-01 | Phase 5 | Pending |
| EXP-02 | Phase 5 | Pending |
| EXP-03 | Phase 6 | Complete |
| EXP-04 | Phase 5 | Pending |
| CURATE-01 | Phase 4 | Complete |
| CURATE-02 | Phase 4 | Complete |
| CURATE-03 | Phase 4 | Complete |
| CURATE-04 | Phase 4 | Complete |
| CURATE-05 | Phase 4 | Complete |
| INDEX-01 | Phase 9 | Pending |
| INDEX-02 | Phase 9 | Pending |
| INDEX-03 | Phase 9 | Pending |
| PROMPT-01 | Phase 10 | Pending |
| PROMPT-02 | Phase 10 | Pending |
| PROMPT-03 | Phase 10 | Pending |

**Coverage:**
- v1 requirements: 34 total
- Mapped to phases: 34
- Unmapped: 0

---
*Requirements defined: 2026-04-09*
*Last updated: 2026-04-14 after Phase 9 (LlamaIndex) + Phase 10 (LangChain) split*
