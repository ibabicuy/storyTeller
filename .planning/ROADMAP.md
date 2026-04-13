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
- [ ] **Phase 6: Relationship & Knowledge Views** - Add connected relationship navigation and the first scoped character knowledge-state view.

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
**Plans**: TBD
**UI hint**: yes

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5 → 6

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Canonical Story Foundation | 5/5 | Complete | 2026-04-10 |
| 2. Ingestion Orchestration | 3/3 | Complete | 2026-04-10 |
| 3. Reviewable Extraction | 3/3 | Complete | 2026-04-11 |
| 4. Manual Curation | 4/4 | Complete | 2026-04-11 |
| 5. Exploration UI | 4/4 | Executed | - |
| 6. Relationship & Knowledge Views | 0/TBD | Not started | - |
