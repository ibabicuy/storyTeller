# Project Research Summary

**Project:** Narrative Intelligence Platform
**Domain:** Web-based narrative intelligence platform for story ingestion, extraction, exploration, and correction
**Researched:** 2026-04-09
**Confidence:** HIGH

## Executive Summary

This is an evidence-first narrative analysis product, not a generic AI chat app. The credible way to build it is as a browser-based exploration surface on top of an asynchronous extraction pipeline, with PostgreSQL as the canonical record, provenance on every assertion, and rebuildable projections for graph, timeline, and search views. The research is aligned on one point: the product only becomes trustworthy if extraction output is treated as reviewable structure, not final truth.

The recommended implementation is a split stack: Next.js 16 and React 19 for the UI, FastAPI and Pydantic for the ingestion and domain API, Docling plus structured LLM extraction for document parsing, Temporal for durable reprocessing, PostgreSQL plus pgvector for canonical data, and Neo4j for the operational relationship graph once graph editing becomes real. Architecturally, the order matters more than feature breadth: lock the canonical schema and provenance model first, then ingestion and extraction runs, then reviewable character and event workflows, and only after that build richer timeline, knowledge-state, and graph experiences.

The main risk is overclaiming precision before the narrative model can support it. Timeline certainty, cross-chunk coherence, alias resolution, and knowledge-state reasoning are all failure points that can destroy trust if exposed too early as “facts.” The mitigation is equally clear in the research: event-centered modeling, explicit uncertainty, human-in-the-loop review, versioned edits, targeted reprocessing, and phased rollout of advanced reasoning features after the correction loop is stable.

## Key Findings

### Recommended Stack

The stack recommendation is unusually coherent across the product shape. Use TypeScript and Next.js for the interaction-heavy web app, but keep ingestion, parsing, extraction, and workflow orchestration in Python where the document and LLM ecosystem is materially stronger. Keep Postgres as the source of truth even if Neo4j is introduced early for traversal-heavy views; that preserves auditability, diffability, and rebuildability when extraction logic changes.

The most important stack decision is not “which library” but “which system owns truth.” Postgres should own projects, documents, entities, events, provenance, revisions, and edit history. Neo4j, search, and embedding layers should stay downstream projections. That choice directly supports the correction-heavy MVP and avoids the graph-first anti-pattern called out in the research.

**Core technologies:**
- `Next.js 16.1.x` + `React 19.2.x`: web app shell and interactive explorer UI — current standard for SSR, routing, and rich client views.
- `FastAPI 0.135.x` + `Pydantic 2.12.x`: typed ingestion and domain API — strong fit for schema-heavy extraction and orchestration.
- `PostgreSQL 18.3` + `pgvector 0.8.1`: canonical store plus semantic retrieval — keeps truth, revisions, and retrieval in one operational system.
- `Neo4j 2026.01+`: operational story graph — justified once relationship traversal and graph editing are product surfaces, not just internal data.
- `Temporal 1.23.x` + `Docling 2.78.x`: durable workflows and document parsing — required for long-running, failure-prone story ingestion.
- `@xyflow/react`, `ECharts`, and `TanStack Query`: graph canvas, timeline visualizations, and async client state — pragmatic choices for the exploration UX.

### Expected Features

The MVP is narrower than the long-term platform vision and should stay that way. Launch value comes from upload, extraction, exploration, evidence inspection, correction, and saved projects for a single story. The differentiators that make the product feel like “narrative intelligence” rather than a lore wiki are real, but most of them depend on the base event model and provenance model being reliable first.

The research also makes the v1 anti-scope explicit: avoid persona chat, public collaborative wiki editing, and definitive plot-hole claims. Those features would pull effort away from the one thing this product must prove early: it can turn messy story text into structured narrative data that users can trust enough to correct and keep using.

**Must have (table stakes):**
- Story ingestion and reprocessing — users expect upload plus resumable processing.
- Structured entity and event extraction — the minimum useful substrate for any exploration workflow.
- Linked entity pages and timeline browsing — core navigation model for lore exploration.
- Search, filters, and fast navigation — required for large stories to remain usable.
- Source-grounded evidence display — trust and correction depend on inspectable passages.
- Manual correction and curation — mandatory because extraction quality will be imperfect.
- Persistent projects and saved state — lore exploration is inherently multi-session.
- Basic spoiler-aware exploration controls — enough to limit views by chapter or story progress.

**Should have (competitive):**
- Character knowledge-state tracking — the strongest differentiator and the clearest narrative-intelligence feature.
- Source-grounded narrative Q&A — useful once evidence retrieval is dependable.
- Multi-view synchronization — makes the product feel like one story map rather than isolated tools.
- Contradiction and ambiguity surfacing — valuable if framed as review signals, not verdicts.
- Public read-only lore atlas sharing — useful after private exploration is solid.

**Defer (v2+):**
- Arc and subplot clustering — depends on stronger segmentation and extraction reliability.
- Comparative adaptation or edition views — premature before the single-story workflow is excellent.
- Community editing and real-time collaboration — too much moderation and conflict complexity for MVP.
- Writer-facing authoring tooling and AI character chat — adjacent markets that dilute the core product.

### Architecture Approach

The architecture should be organized around a canonical narrative layer and rebuildable projections. Upload enters an asynchronous ingestion pipeline, documents are parsed and segmented, candidate entities and events are extracted, a resolver normalizes aliases and references, and only then are canonical records written with provenance and review state. Graph views, search, embeddings, and timeline read models are downstream outputs from that canonical layer, not primary stores.

**Major components:**
1. Upload/project experience layer — accepts files, shows processing state, and routes users into review and exploration flows.
2. Ingestion and extraction layer — parses documents, segments narrative structure, runs extraction, and tracks retries and run state.
3. Canonical narrative domain — stores characters, events, relationships, knowledge states, provenance, revisions, and business rules.
4. Review service — supports merge, edit, approve, diff, and evidence inspection with versioned changes.
5. Exploration and projection layer — serves character pages, timelines, graph traversals, and read models optimized for user queries.

### Critical Pitfalls

1. **Treating extraction as truth** — store evidence, confidence, and review state on every assertion, and present results as suggestions until reviewed.
2. **Using binary relationship edges as the canonical model** — represent events as first-class objects with roles, qualifiers, and temporal context, then derive shortcut edges for display.
3. **Flattening narrative time into one timestamp** — model ordering, uncertainty, relative anchors, and narrative order separately from world chronology.
4. **Ignoring document-level reconciliation** — use staged extraction with coreference, alias resolution, overlap windows, and cross-chunk consistency checks.
5. **Separating world state from knowledge state poorly** — keep character beliefs, narrator claims, and world facts as distinct layers so POV and reveal mechanics remain representable.
6. **Shipping editing without versioning and reversible corrections** — make edits auditable, preserve accepted changes across reprocessing, and rebuild projections after corrections.

## Implications for Roadmap

Based on research, suggested phase structure:

### Phase 1: Canonical Schema and Provenance Foundation
**Rationale:** Every later view depends on a stable narrative model; the research explicitly says canonical data model plus provenance comes first.
**Delivers:** Project/document records, source span model, assertion/evidence model, characters, events, relationships, timeline placements, knowledge-state placeholders, audit/version tables.
**Addresses:** Structured extraction, evidence display, persistent projects.
**Avoids:** Treating extraction as truth, binary-edge schema drift, irrecoverable edit history mistakes.

### Phase 2: Ingestion Pipeline and Extraction Run Orchestration
**Rationale:** Reliable upload, parsing, segmentation, and rerunnable workflows are prerequisites for all user-facing exploration.
**Delivers:** Upload flow, object storage integration, Docling-based parsing, story-aware segmentation, extraction-run tracking, async workflow state, retry/reprocess controls.
**Uses:** `FastAPI`, `Temporal`, `Docling`, `PostgreSQL`.
**Implements:** Ingestion orchestrator, parser/segmenter, workflow state management.
**Avoids:** Whole-pipeline reruns for small fixes, opaque parsing failures, chunk-local extraction architecture.

### Phase 3: Entity/Event Extraction, Resolution, and Review
**Rationale:** Reviewable mediocre extraction is more valuable than opaque “smart” extraction. This is the earliest point where users can validate trust.
**Delivers:** Candidate extraction, alias resolution, canonicalization, linked character/event pages, evidence panels, merge/fix workflows, revision-safe manual correction.
**Addresses:** Structured extraction, linked entity pages, manual correction, source-grounded evidence.
**Uses:** `Pydantic`, structured LLM outputs, resolver/normalizer services.
**Implements:** Review service and candidate-to-canonical workflow.
**Avoids:** Duplicate identities, unsupported claims, admin-only correction tooling.

### Phase 4: Exploration MVP
**Rationale:** Once canonical records are editable, build the user-facing exploration surfaces that make the product usable day to day.
**Delivers:** Timeline view, entity navigation, search and filters, relationship view, spoiler-aware scoping, saved project resume flows.
**Addresses:** Timeline browsing, search/navigation, persistent projects, basic spoiler controls.
**Uses:** `Next.js`, `TanStack Query`, `ECharts`, a scoped relationship view before full graph-edit complexity.
**Implements:** Exploration service plus read-optimized projections.
**Avoids:** Hairball graph UX, mixing text order with story chronology, unusable large-story navigation.

### Phase 5: Knowledge-State and Chronology Intelligence
**Rationale:** The differentiator should come after event quality, provenance, and correction are stable; otherwise it will amplify upstream errors.
**Delivers:** Event ordering constraints, uncertainty-aware chronology, character knowledge-state model, POV-aware views, “who knew what when” queries.
**Addresses:** Character knowledge-state tracking and the first real narrative-intelligence experience.
**Uses:** Event-centered schema, materialized narrative views, graph or relational projections as needed.
**Implements:** Timeline builder and knowledge-state store.
**Avoids:** Fake timestamp precision, conflating world facts with beliefs, brittle reveal logic.

### Phase 6: Advanced Read Models and Differentiators
**Rationale:** Only after the MVP loop is trusted should the roadmap add higher-leverage experience layers.
**Delivers:** Full graph traversal/editing in Neo4j, source-grounded Q&A, contradiction/ambiguity flags, multi-view synchronization, optional read-only sharing.
**Addresses:** Source-grounded Q&A, contradiction surfacing, graph expansion, shareability.
**Uses:** `Neo4j`, `pgvector`, richer projection builders, evidence retrieval.
**Implements:** Projection/query layer enhancements.
**Avoids:** Premature graph-first architecture, hallucinated Q&A, overscoped launch.

### Phase Ordering Rationale

- The feature dependency chain starts with ingestion, extraction, evidence, and correction; timeline, knowledge-state, and Q&A all sit on top of that substrate.
- The architecture research recommends canonical model first, then ingestion, then extraction plus review, then timeline/knowledge, then graph/search optimization. The roadmap should mirror that order instead of front-loading shiny interfaces.
- The pitfalls research repeatedly points to trust failures caused by premature precision. This ordering keeps ambiguous reasoning features behind explicit provenance, editability, and version control.
- A scoped relationship view belongs before full graph editing. It satisfies table-stakes exploration without forcing Neo4j-driven UX complexity too early.

### Research Flags

Phases likely needing deeper research during planning:
- **Phase 2:** Ingestion pipeline and extraction orchestration — document parsing quality, OCR behavior, workflow cost, and provider policies need concrete implementation choices.
- **Phase 5:** Knowledge-state and chronology intelligence — temporal reasoning, POV modeling, and uncertainty representation are domain-specific and easy to oversimplify.
- **Phase 6:** Advanced read models and differentiators — grounded Q&A quality, contradiction surfacing, and Neo4j projection boundaries warrant targeted phase research.

Phases with standard patterns (skip research-phase):
- **Phase 1:** Canonical schema and provenance foundation — difficult but conceptually well defined by the existing research.
- **Phase 3:** Entity/event review workflows — standard human-in-the-loop patterns are already clear enough to plan directly.
- **Phase 4:** Exploration MVP — search, entity pages, filters, and basic timelines follow established product patterns once the backend model exists.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Strongly grounded in official docs and current version guidance; the split-stack recommendation is well supported. |
| Features | MEDIUM | Good product pattern coverage from adjacent tools, but some feature priority is inferred from comparable products rather than direct user validation. |
| Architecture | HIGH | The canonical-record-plus-projections approach is coherent, consistent with the stack, and directly aligned with the product’s correction-heavy workflow. |
| Pitfalls | MEDIUM | The risks are credible and well reasoned, with some support from research literature, but they still need validation against this project’s actual extraction behavior. |

**Overall confidence:** HIGH

### Gaps to Address

- **Graph timing:** Research supports Neo4j for editable graph exploration, but the exact phase boundary for introducing it should be validated against the desired v1 relationship UX and engineering bandwidth.
- **Temporal model scope:** The system needs uncertainty-aware chronology, but planning should decide the minimum viable representation instead of overengineering full temporal reasoning immediately.
- **Knowledge-state depth:** Character knowledge is the best differentiator, but the first version should define a narrow, defensible query set before building a broad epistemic model.
- **Provider and policy choices:** LLM extraction and manuscript handling need explicit retention, copyright, and logging decisions before upload is exposed to real users.
- **Evaluation harness:** The research is clear that whole-story regression testing matters; roadmap planning should allocate explicit work for benchmark stories and edit-survival checks rather than treating evaluation as incidental.

## Sources

### Primary (HIGH confidence)
- [.planning/PROJECT.md](/Users/ivanbabicsmereka/workspace/storyTeller/.planning/PROJECT.md) — project scope, audience, and v1 boundaries.
- [STACK.md](/Users/ivanbabicsmereka/workspace/storyTeller/.planning/research/STACK.md) — official stack and version guidance synthesized from framework and database docs.
- [ARCHITECTURE.md](/Users/ivanbabicsmereka/workspace/storyTeller/.planning/research/ARCHITECTURE.md) — canonical data, projection, workflow, and build-order guidance.
- Next.js docs — App Router and installation/system requirements: https://nextjs.org/docs/app
- React versions and release guidance: https://react.dev/versions
- FastAPI release notes: https://fastapi.tiangolo.com/release-notes/
- PostgreSQL documentation and release notes: https://www.postgresql.org/docs/
- Temporal docs: https://docs.temporal.io/
- Docling docs: https://docling-project.github.io/docling/
- Neo4j modeling guidance: https://neo4j.com/docs/getting-started/data-modeling/

### Secondary (MEDIUM confidence)
- [FEATURES.md](/Users/ivanbabicsmereka/workspace/storyTeller/.planning/research/FEATURES.md) — table stakes and differentiation inferred from NotebookLM, Kanka, World Anvil, AutoCrit, and lore/wiki products.
- [PITFALLS.md](/Users/ivanbabicsmereka/workspace/storyTeller/.planning/research/PITFALLS.md) — domain failure modes synthesized from graph-modeling guidance and temporal/event-reasoning literature.
- OpenAI Structured Outputs guide: https://platform.openai.com/docs/guides/structured-outputs
- World Anvil features: https://www.worldanvil.com/ironspire
- Kanka: https://kanka.io/
- NotebookLM feature overview: https://support.google.com/notebooklm/answer/16164461?hl=en

### Tertiary (LOW confidence)
- Event and temporal reasoning papers cited in `PITFALLS.md` — useful for direction and failure modes, but still require product-level validation against story-domain data and UX expectations.

---
*Research completed: 2026-04-09*
*Ready for roadmap: yes*
