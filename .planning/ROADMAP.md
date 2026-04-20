# Roadmap: Narrative Intelligence Platform

## Overview

This roadmap delivers an exploration-first lore product in the order the architecture requires: establish a canonical evidence-bearing project model, add durable ingestion and reprocessing, make extraction reviewable and correctable, then ship the character and timeline explorer before introducing relationship-heavy and knowledge-state views. The sequence is intentionally trust-first so fans can inspect and refine story data instead of being asked to believe opaque model output.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Canonical Story Foundation** - Establish the persistent evidence-first project model that all later extraction and exploration depend on.
- [x] **Phase 2: Ingestion Orchestration** - Accept supported story inputs, track processing, and support reprocessing within a single project.
- [x] **Phase 3: Reviewable Extraction** - Produce structured characters, events, locations, and organizations as reviewable narrative records.
- [x] **Phase 4: Manual Curation** - Let users correct extracted records and preserve those corrections as canonical project data.
- [ ] **Phase 5: Exploration UI** - Ship the main character, timeline, evidence, search, filter, and spoiler-aware exploration surfaces.
- [x] **Phase 6: Relationship & Knowledge Views** - Add connected relationship navigation and the first scoped character knowledge-state view.
- [x] **Phase 7: UI Polish & Interactivity** - Elevate the visual quality, animation, and interactive feel of all existing surfaces into a cohesive, production-grade design.
- [x] **Phase 8: Graph Visualization** - Add 2D and 3D interactive graph views for character relationships and event timelines, Obsidian-style canvas navigation.
- [ ] **Phase 9: Story Indexing with LlamaIndex** - Index canonical story text with LlamaIndex to provide a reusable retrieval interface (chunks, embeddings, semantic search) that downstream extraction and agents can consume.
- [ ] **Phase 10: Prompt Engineering & Experimentation** - Integrate LangChain agents on top of the LlamaIndex retrieval interface and use LangSmith to track prompt experiments, enabling measurable iteration on extraction quality.

## Phase Details

### Phase 1: Canonical Story Foundation
**Goal**: Users can create and reopen a persistent story project built on a canonical, evidence-first narrative model.
**Depends on**: Nothing (first phase)
**Requirements**: INGEST-01, EXTRACT-04, EXTRACT-05
**Success Criteria** (what must be TRUE):
  1. User can create a new project by uploading a story file or pasting story text.
  2. Extracted narrative records in the project retain linked source evidence that later views can inspect.
  3. User can reopen a previously processed project in a later session and find the same saved story data.
**Plans**: 5 plans
Plans:
- [x] 01-01-PLAN.md — Bootstrap the workspace, migration tooling, and local PostgreSQL/browser test scaffold.
- [x] 01-02-PLAN.md — Lock the camelCase API contracts, upload-aware migration, and Wave 0 tests.
- [x] 01-03-PLAN.md — Implement canonical backend persistence, real single-file upload storage, and FastAPI endpoints.
- [x] 01-04-PLAN.md — Build the Next.js project-first creation flow for pasted text and uploaded-file intake.
- [x] 01-05-PLAN.md — Implement autosave UX and deterministic reopen-to-overview behavior.

### Phase 2: Ingestion Orchestration
**Goal**: Users can send supported story inputs through a durable processing workflow and rerun that workflow without fragmenting project history.
**Depends on**: Phase 1
**Requirements**: INGEST-02, INGEST-03, INGEST-04
**Success Criteria** (what must be TRUE):
  1. User can submit PDF, DOCX, EPUB, TXT, and pasted text through the same story-ingestion flow.
  2. User can see processing status from ingestion start through extraction completion.
  3. User can rerun processing for an existing project without creating a duplicate project.
**Plans**: 3 plans
Plans:
- [x] 02-01-PLAN.md — Lock durable processing-run persistence, status contracts, and rerun-safe activation semantics.
- [x] 02-02-PLAN.md — Implement adapter-based normalization plus the FastAPI lifespan worker and transactional queue claims.
- [x] 02-03-PLAN.md — Wire project-centered submit, polling status, and rerun behavior into the existing overview API and web flow.

### Phase 3: Reviewable Extraction
**Goal**: The system can turn a story into structured narrative records that are ready for user review rather than opaque raw output.
**Depends on**: Phase 2
**Requirements**: EXTRACT-01, EXTRACT-02, EXTRACT-03
**Success Criteria** (what must be TRUE):
  1. Story processing produces structured character records for the project.
  2. Story processing produces structured event records for the project.
  3. Story processing produces structured location and organization records for the project.
**Plans**: 3 plans
Plans:
- [x] 03-01-PLAN.md — Lock extraction config, typed result envelopes, and reviewable record response contracts with Wave 0 tests.
- [x] 03-02-PLAN.md — Implement provider-backed extraction orchestration, revision-scoped persistence, and best-effort evidence linking.
- [x] 03-03-PLAN.md — Expose active-revision reviewable list endpoints for characters, events, and locations/organizations.

### Phase 4: Manual Curation
**Goal**: Users can correct extraction mistakes and keep those corrections as the trusted project state.
**Depends on**: Phase 3
**Requirements**: CURATE-01, CURATE-02, CURATE-03, CURATE-04, CURATE-05
**Success Criteria** (what must be TRUE):
  1. User can edit an extracted character record through a correction form and the change persists.
  2. User can edit an extracted event record through a correction form and the change persists.
  3. User can merge duplicate extracted characters into one canonical character record.
  4. User can edit or remove an incorrect extracted relationship.
  5. Manual corrections remain available when the project is reopened.
**Plans**: 4 plans
Plans:
- [x] 04-01-PLAN.md — Add the canonical curated-record layer and evidence-backed character/event read contracts.
- [x] 04-02-PLAN.md — Implement character/event curation mutations and canonical-over-baseline persistence.
- [x] 04-03-PLAN.md — Add duplicate merge lineage and stable-ID relationship correction routes.
- [x] 04-04-PLAN.md — Build the overview-integrated curation workspace and browser happy-path verification.
**UI hint**: yes

### Phase 5: Exploration UI
**Goal**: Fans and lore explorers can inspect a story through fast, evidence-backed character and timeline interfaces.
**Depends on**: Phase 4
**Requirements**: CHAR-01, CHAR-02, TIME-01, TIME-02, TIME-03, TIME-04, EXP-01, EXP-02, EXP-04
**Success Criteria** (what must be TRUE):
  1. User can browse a visual character view and open a character page with aliases, summary, related entities, and source evidence.
  2. User can browse extracted events in a timeline interface that makes event ordering and metadata explorable.
  3. User can filter timeline and exploration views by character, location, or story section when that data exists.
  4. User can inspect source evidence for timeline events and search across characters, events, locations, organizations, and aliases within the project.
  5. User can limit exploration to a selected chapter, episode, or equivalent story-progress boundary to reduce spoilers.
**Plans**: 4 plans
Plans:
- [ ] 05-01-PLAN.md — Lock shared backend exploration contracts for characters, timeline, search, filters, and spoiler boundaries.
- [ ] 05-02-PLAN.md — Build the project-scoped character atlas and evidence-backed character detail surface.
- [ ] 05-03-PLAN.md — Build the readable timeline explorer and inline evidence drawer.
- [ ] 05-04-PLAN.md — Connect shared search, filters, spoiler boundaries, and browser verification across exploration views.
**UI hint**: yes

### Phase 6: Relationship & Knowledge Views
**Goal**: Users can navigate the connected story graph and inspect the first scoped knowledge-state view without leaving the exploration context.
**Depends on**: Phase 5
**Requirements**: CHAR-03, REL-01, REL-02, KNOW-01, EXP-03
**Success Criteria** (what must be TRUE):
  1. User can navigate from a character to related events and relationships without losing project context.
  2. User can inspect extracted relationships and the narrative evidence supporting each relationship.
  3. User can view the extracted knowledge state for a character within the supported v1 scope.
**Plans**: 2 plans
Plans:
- [x] 06-01-PLAN.md — Extend backend API with structured relationship list endpoint, knowledge facts assembly, and TypeScript contracts.
- [x] 06-02-PLAN.md — Build frontend Relationships tab, character detail relationship/knowledge sections, and cross-entity navigation with back history.
**UI hint**: yes

### Phase 7: UI Polish & Interactivity
**Goal**: All exploration and curation surfaces are visually polished, animated, and feel cohesive — the product matches the quality of the story data it presents.
**Depends on**: Phase 6
**Requirements**: UI-01, UI-02, UI-03
**Success Criteria** (what must be TRUE):
  1. Character atlas, timeline, relationships tab, curation workspace, and evidence drawer share a consistent, intentional visual language (typography, color, spacing, elevation).
  2. Interactive transitions — panel opens, card selections, drawer animations, tab switches — use smooth micro-animations that reinforce spatial context.
  3. The product feels cohesive and production-grade across all views, with no jarring style inconsistencies between phases.
**Plans**: 6 plans
Plans:
- [x] 07-01-PLAN.md — Foundations: install Tailwind v4 + shadcn + Motion + Palette B active, ship /dev/palettes preview, add motion tokens/variants, create Wave 0 smoke + seed resolver.
- [x] 07-02-PLAN.md — Migrate app shell + ProjectOverview + light-pass home/create-form/source-input-panel to shadcn primitives + Palette B tokens; delete `.shell*`, `.panel`, `.button`, `.field`, `.meta-grid`, `.status` from globals.css.
- [ ] 07-03-PLAN.md — Exploration workspace: install Tabs/ScrollArea/Select, extract shared RelationshipRow, migrate tab shell to controlled shadcn Tabs + AnimatePresence crossfade, upgrade motion + reduced-motion smoke.
- [ ] 07-04-PLAN.md — Exploration bodies: migrate Atlas + Timeline + Relationships view + Character Detail + Knowledge Section + Evidence Drawer (Card + Motion, NOT Sheet) + filters + spoiler boundary + back button; add detail/drawer/cohesion smoke.
- [ ] 07-05-PLAN.md — Curation workspace: install Dialog/AlertDialog/Tooltip/Skeleton, migrate record list + detail editor + relationship section + Merge Dialog (shadcn Dialog, destructive Confirm); delete all `.curation-*` rules.
- [ ] 07-06-PLAN.md — Consistency sweep: final globals.css legacy deletion, visual-snapshot eye-test for 10 surfaces + axe-core a11y audit, full cohesion journey test, supersede 06-UI-SPEC.md, finalize 07-VALIDATION.md (nyquist_compliant: true).
**UI hint**: yes

### Phase 8: Graph Visualization
**Goal**: Users can explore the story's character relationships and event timeline as an interactive 2D or 3D graph, Obsidian-canvas style, within the existing project context.
**Depends on**: Phase 6
**Requirements**: GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04
**Success Criteria** (what must be TRUE):
  1. User can view all character relationships as an interactive 2D force-directed graph inside the project exploration workspace.
  2. User can switch to a 3D graph mode for both the character relationship graph and the event timeline graph.
  3. Clicking a node in the graph opens the entity's detail panel without leaving the graph view — navigation stays in context.
  4. The graph respects shared search, filter, and spoiler-boundary state from the rest of the exploration workspace.
**Plans**: 3 plans
Plans:
- [x] 08-01-PLAN.md — Install react-force-graph and create Playwright test stubs for GRAPH-01 through GRAPH-04.
- [ ] 08-02-PLAN.md — Implement ProjectGraphCanvas (SSR-safe renderer), ProjectGraphView (tab owner + toggles + side panel), ProjectGraphEventCard, and integrate Graph tab into workspace.
- [ ] 08-03-PLAN.md — Phase gate: full automated test run, build confirmation, manual 3D visual verification, and validation sign-off.
**UI hint**: yes

### Phase 9: Story Indexing with LlamaIndex
**Goal**: Canonical story text is indexed with LlamaIndex and exposed through a reusable retrieval interface so downstream extraction, agents, and exploration features can query the story semantically instead of re-reading raw text.
**Depends on**: Phase 3
**Requirements**: INDEX-01, INDEX-02, INDEX-03
**Success Criteria** (what must be TRUE):
  1. Story text is chunked, embedded, and persisted to a LlamaIndex-backed store per project revision.
  2. Backend exposes a retrieval interface (semantic search + chunk fetch) that other services can call to pull relevant story passages for a query.
  3. Re-ingestion re-indexes the story and invalidates the previous index without leaving orphaned embeddings.
**Plans**: 4 plans
Plans:
- [ ] 09-01-PLAN.md — Foundation: llama-index packages + pgvector/pgvector:pg18 image + Ollama docker-compose service + EmbeddingConfig/Provider layer + Alembic migration 0002 + Wave 0 test stubs.
- [ ] 09-02-PLAN.md — Indexing core: chunker.py (SentenceSplitter + section labels) + service.py (index_story, retrieve_context_for_extraction, drop_revision_index) + extend ingestion pipeline with indexing stage + fallback logic.
- [ ] 09-03-PLAN.md — Retrieval API: POST /api/projects/{id}/retrieval/search endpoint with DoS mitigations + register router + fill in retrieval test stubs.
- [ ] 09-04-PLAN.md — Validation gate: full pytest suite green + [BLOCKING] Alembic migration applied + docker-compose verification + VALIDATION.md sign-off.

### Phase 10: Prompt Engineering & Experimentation
**Goal**: Replace ad-hoc prompt strings with a LangChain-based extraction pipeline that consumes the Phase 9 LlamaIndex retrieval interface, and use LangSmith to track prompt experiments — enabling measurable iteration on extraction quality.
**Depends on**: Phase 9
**Requirements**: PROMPT-01, PROMPT-02, PROMPT-03
**Success Criteria** (what must be TRUE):
  1. Extraction uses a LangChain chain (prompt template + output parser) that retrieves story context through the LlamaIndex interface instead of raw string concatenation.
  2. Prompt variants can be defined, run against a test corpus, and compared via LangSmith tracing or a local evaluation harness.
  3. Extraction accuracy (measured by validation pass rate and record completeness) improves over the baseline prompt through at least one tracked experiment iteration.
**Plans**: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Canonical Story Foundation | 5/5 | Complete | 2026-04-10 |
| 2. Ingestion Orchestration | 3/3 | Complete | 2026-04-10 |
| 3. Reviewable Extraction | 3/3 | Complete | 2026-04-11 |
| 4. Manual Curation | 4/4 | Complete | 2026-04-11 |
| 5. Exploration UI | 4/4 | Executed | - |
| 6. Relationship & Knowledge Views | 2/2 | Complete | 2026-04-15 |
| 7. UI Polish & Interactivity | 0/6 | Not started | - |
| 8. Graph Visualization | 1/3 | In Progress|  |
| 9. Story Indexing with LlamaIndex | 0/4 | Not started | - |
| 10. Prompt Engineering & Experimentation | 0/TBD | Not started | - |
