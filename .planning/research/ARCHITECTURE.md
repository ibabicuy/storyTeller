# Architecture Research

**Domain:** Narrative intelligence platform for story ingestion, extraction, exploration, and correction
**Researched:** 2026-04-09
**Confidence:** HIGH

## Standard Architecture

### System Overview

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│                              Experience Layer                               │
├──────────────────────────────────────────────────────────────────────────────┤
│  Upload UI   Character/Event Views   Timeline UI   Knowledge View   Review  │
│       │              │                   │              │              │      │
├───────┴──────────────┴───────────────────┴──────────────┴──────────────┴──────┤
│                              Application Layer                              │
├──────────────────────────────────────────────────────────────────────────────┤
│  API/BFF   Auth   Project Service   Exploration Service   Review Service    │
│                                      │                     │                 │
├──────────────────────────────────────────────────────────────────────────────┤
│                         Ingestion + Extraction Layer                        │
├──────────────────────────────────────────────────────────────────────────────┤
│  Ingest Orchestrator -> Document Parser -> Segmenter -> Extractors          │
│                                                │           │                │
│                                                └-> Resolver/Normalizer      │
│                                                             │               │
│                                                  Provenance + Confidence    │
├──────────────────────────────────────────────────────────────────────────────┤
│                           Canonical Narrative Layer                         │
├──────────────────────────────────────────────────────────────────────────────┤
│  Character Store   Event Store   Timeline Builder   Knowledge-State Store   │
│  Relationship Store   Alias/Entity Resolution   Versioning/Audit            │
├──────────────────────────────────────────────────────────────────────────────┤
│                            Projection / Query Layer                         │
├──────────────────────────────────────────────────────────────────────────────┤
│  Graph Projection   Search Index   Embeddings/Similarity   Materialized     │
│                                                         Narrative Views     │
├──────────────────────────────────────────────────────────────────────────────┤
│                               Storage Layer                                 │
├──────────────────────────────────────────────────────────────────────────────┤
│  Object Storage   Postgres/System of Record   Graph DB or Graph Projection  │
│  Job Queue/Workflow State   Observability/Evals                             │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| Upload + Project UI | Accept story files, show processing status, launch review/exploration | React/Next.js web app |
| API/BFF | Stable contract for frontend, auth, project scoping, query composition | FastAPI or similar backend monolith |
| Ingest orchestrator | Runs parse/extract/resolve pipeline reliably, retries long-running jobs, tracks run states | Temporal or queue-backed workflow engine |
| Document parser + segmenter | Converts files into pages, chapters, scenes, paragraphs, dialogue spans, and chunks with offsets | Unstructured/PDF parser plus custom story-aware segmentation |
| Extractors | Produce candidate entities, events, relations, time markers, speaker/dialogue, and knowledge transfers | LLM + rules + classical NLP ensemble |
| Resolver/normalizer | Merges aliases, deduplicates entities, normalizes time/event references, links evidence | Deterministic post-processing service with model assists |
| Canonical narrative store | Holds editable ground truth for characters, events, relationships, timeline items, and knowledge states | Postgres with explicit schema and audit tables |
| Projection layer | Builds graph, search, and similarity views from canonical records without becoming the source of truth | Neo4j and/or Postgres graph projection + search index |
| Review service | Supports manual correction, approval, diffing, provenance inspection, and re-run targeting | Task/review module backed by versioned edits |
| Exploration service | Serves character pages, timelines, filters, graph traversals, and “what did X know when” queries | Read-optimized queries over materialized projections |
| Observability + evals | Tracks extraction quality, latency, failures, prompt changes, and regression datasets | Langfuse/OpenTelemetry style tracing and eval datasets |

## Recommended Project Structure

```text
src/
├── app/                      # Web routes and UI shells
│   ├── projects/             # Upload, project home, processing state
│   ├── characters/           # Character exploration pages
│   ├── timeline/             # Timeline and event navigation
│   └── review/               # Manual correction workspace
├── backend/
│   ├── api/                  # HTTP handlers and schemas
│   ├── services/             # Project, exploration, review services
│   ├── workflows/            # Ingestion/extraction workflow definitions
│   ├── extraction/           # Parsers, segmenters, extractors, resolvers
│   ├── domain/               # Canonical narrative models and business rules
│   ├── projections/          # Graph/search/materialized view builders
│   └── infra/                # DB, queue, object storage, telemetry adapters
├── jobs/                     # Batch backfills and reprocessing entrypoints
├── prompts/                  # Versioned extraction prompts and policies
├── evals/                    # Golden datasets and scoring harnesses
└── migrations/               # Relational and graph schema changes
```

### Structure Rationale

- **`backend/domain/`:** narrative concepts need a clean canonical model independent of extraction providers.
- **`backend/extraction/`:** probabilistic logic changes often and should be isolated from user-facing APIs.
- **`backend/projections/`:** graph/search views should be rebuildable from canonical records.
- **`app/review/`:** correction is a core workflow, not an admin panel.
- **`evals/`:** extraction quality will drift unless prompts and models are checked against known stories.

## Architectural Patterns

### Pattern 1: Canonical Record + Rebuildable Projections

**What:** Store editable narrative truth in a relational core, then derive graph/search/timeline projections from it.
**When to use:** Always for v1. This prevents the graph database or vector index from becoming the only copy of user-corrected data.
**Trade-offs:** Slightly more write complexity, much safer evolution and easier debugging.

**Example:**
```typescript
type CharacterRecord = {
  id: string;
  projectId: string;
  displayName: string;
  aliases: string[];
  description: string | null;
  sourceStatus: "extracted" | "reviewed" | "user_edited";
  version: number;
};

type CharacterProjectionJob = {
  characterId: string;
  rebuildGraph: true;
  rebuildSearch: true;
};
```

### Pattern 2: Candidate Extraction Followed by Resolution

**What:** Never write raw model output directly into the canonical narrative model. First create candidates with evidence and confidence, then resolve them into canonical objects.
**When to use:** Entity extraction, event extraction, timeline inference, speaker attribution, and knowledge transfer detection.
**Trade-offs:** More moving parts, but it sharply reduces corruption from duplicate entities and contradictory events.

**Example:**
```typescript
type EventCandidate = {
  id: string;
  textSpanId: string;
  label: "MEETING" | "BATTLE" | "DISCOVERY";
  participants: string[];
  timeHint: string | null;
  confidence: number;
};

type ResolvedEvent = {
  id: string;
  canonicalLabel: string;
  evidenceCandidateIds: string[];
  occursAfterEventId: string | null;
};
```

### Pattern 3: Human-in-the-Loop Review with Provenance

**What:** Every character, event, relation, and timeline placement should keep links back to source spans, extraction runs, and user edits.
**When to use:** Always. Manual correction is a product requirement, and provenance is what makes review efficient instead of guesswork.
**Trade-offs:** More schema fields and audit data, but essential for trust and for targeted reprocessing.

**Example:**
```typescript
type ProvenanceLink = {
  objectType: "character" | "event" | "relationship" | "knowledge_state";
  objectId: string;
  sourceDocumentId: string;
  sourceSpanStart: number;
  sourceSpanEnd: number;
  extractionRunId: string;
  editedByUserId: string | null;
};
```

### Pattern 4: Story-Aware Segmentation Before LLM Extraction

**What:** Split documents into chapters/scenes/dialogue blocks before extraction instead of feeding arbitrary token windows.
**When to use:** Long fiction, scripts, and story bibles where chronology, speaker turns, and scene boundaries matter.
**Trade-offs:** Requires custom heuristics, but improves extraction coherence and makes timeline/event review understandable.

## Data Flow

### Request Flow

```text
[User uploads story]
    ↓
[API/BFF]
    ↓
[Object storage + project record]
    ↓
[Ingest orchestrator]
    ↓
[Parser -> segmenter -> candidate extractors]
    ↓
[Resolver/normalizer]
    ↓
[Canonical narrative store]
    ↓
[Projection builders]
    ↓
[Character / event / timeline / knowledge queries]
    ↓
[Exploration UI + review workspace]
```

### Correction Flow

```text
[User edits character/event/timeline item]
    ↓
[Review service validates change]
    ↓
[Canonical record version bumped + audit row written]
    ↓
[Affected projections invalidated]
    ↓
[Graph/search/materialized views rebuilt]
    ↓
[Updated exploration views rendered]
```

### Key Data Flows

1. **Document ingestion:** raw file -> parsed structural elements -> story-aware chunks with offsets and metadata.
2. **Narrative extraction:** chunks -> candidate entities/events/relations/knowledge transfers -> resolved canonical objects.
3. **Exploration queries:** canonical objects -> read models tuned for character pages, timeline filters, and knowledge views.
4. **Manual correction:** user edits canonical objects directly -> projections regenerate downstream.
5. **Targeted reprocessing:** model or prompt change -> rerun extraction only for affected objects/spans while preserving manual overrides.

## Suggested Build Order

1. **Canonical data model + provenance first**
   - Define projects, documents, source spans, characters, events, relationships, timeline placements, knowledge states, edit history.
   - Reason: if this layer is wrong, every later view and correction workflow becomes unstable.

2. **Ingestion pipeline second**
   - Implement upload, parsing, segmentation, workflow state, and extraction-run tracking before sophisticated extraction.
   - Reason: reliable ingestion is the backbone; you need repeatable runs and stored evidence before tuning model quality.

3. **Character/event extraction plus review third**
   - Start with candidate extraction, resolution, and a manual correction UI for the highest-value objects.
   - Reason: reviewable mediocre extraction is better than opaque “smart” extraction.

4. **Timeline and knowledge-state projections fourth**
   - Build ordering, event linking, “who knew what when”, and narrative views only after canonical events are editable.
   - Reason: these views compound upstream errors and should sit on corrected data.

5. **Graph/search optimization fifth**
   - Add graph database, embeddings, and richer exploration queries once the canonical model is stable.
   - Reason: premature graph-first design usually hardens bad extraction decisions.

## Scaling Considerations

| Scale | Architecture Adjustments |
|-------|--------------------------|
| 0-1k users | Single backend service, Postgres as source of truth, object storage, async worker queue; graph can be deferred or built as Postgres projection |
| 1k-100k users | Separate workflow workers from API, add read models/materialized views, move heavy extraction to dedicated worker pools, add graph/search stores |
| 100k+ users | Partition by project/tenant, isolate extraction compute, introduce event-driven rebuilds, shard search/graph workloads, stronger observability/eval automation |

### Scaling Priorities

1. **First bottleneck:** extraction latency/cost. Fix with queue-based orchestration, batching, caching, and targeted reruns.
2. **Second bottleneck:** exploration query complexity. Fix with read-optimized projections instead of live joins across every canonical table.

## Anti-Patterns

### Anti-Pattern 1: Graph-First Source of Truth

**What people do:** Write extracted entities and events directly into Neo4j and edit them there.
**Why it's wrong:** hard to version, hard to diff user edits, hard to rebuild cleanly after extraction changes.
**Do this instead:** keep Postgres canonical records plus audit history, then project into graph/search stores.

### Anti-Pattern 2: Raw LLM Output Becomes Product Data

**What people do:** Trust JSON output from one extraction pass as final truth.
**Why it's wrong:** duplicates, inconsistent aliases, unstable schemas, and impossible review reasoning.
**Do this instead:** candidate -> resolution -> canonical record -> projection.

### Anti-Pattern 3: Manual Correction as a Separate Admin Tool

**What people do:** Build exploration first and postpone correction to an ops-only screen.
**Why it's wrong:** users cannot trust or improve the system; roadmap stalls when extraction errors surface.
**Do this instead:** embed edit, approve, reject, merge, and evidence inspection directly in normal exploration flows.

## Integration Points

### External Services

| Service | Integration Pattern | Notes |
|---------|---------------------|-------|
| File parsing / document partitioning | Async ingestion adapter | Favor tools that preserve page/span metadata and chunk provenance |
| LLM extraction provider | Worker-side provider abstraction | Keep prompts versioned and output normalized before persistence |
| Graph database | Downstream projection sink | Optional for v1 if Postgres can serve early graph-like views |
| Search / embeddings | Downstream projection sink | Useful for semantic lookup, not a replacement for canonical narrative data |
| Observability / evals | Trace and dataset instrumentation around extraction runs | Needed to compare prompt/model revisions and catch regressions |

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| API/BFF ↔ domain services | Direct service calls | Keep frontend contract stable while internals evolve |
| Domain services ↔ workflows | Commands + persisted run state | Workflow layer handles retries and long-running steps |
| Extraction ↔ canonical domain | Candidate DTOs only | Prevent extraction code from mutating canonical tables directly |
| Canonical domain ↔ projections | Events/jobs | Rebuildable, idempotent projections are mandatory |
| Review service ↔ exploration service | Shared read models over canonical data | Same objects, different UX modes |

## Sources

- Project context: [.planning/PROJECT.md](/Users/ivanbabicsmereka/workspace/storyTeller/.planning/PROJECT.md)
- Neo4j data modeling guidance: https://neo4j.com/docs/getting-started/data-modeling/
- Neo4j modeling designs and intermediate node patterns: https://neo4j.com/docs/getting-started/data-modeling/modeling-designs/
- Temporal durable workflow overview: https://docs.temporal.io/
- Unstructured ingestion overview and document partitioning pipeline: https://docs.unstructured.io/open-source/ingest/overview
- spaCy pipeline architecture: https://spacy.io/api/
- spaCy rule-based extraction components (`EntityRuler`, `SpanRuler`): https://spacy.io/api/entityruler/ and https://spacy.io/api/spanruler
- spaCy knowledge base / entity linking concepts: https://spacy.io/api/kb/
- Label Studio open-source labeling/review platform: https://labelstud.io/
- Langfuse evaluation overview: https://langfuse.com/docs/evaluation/overview
- Event-centric narrative graph paper (supports timeline/event-graph layer): https://pubmed.ncbi.nlm.nih.gov/37128597/

---
*Architecture research for: narrative intelligence platform*
*Researched: 2026-04-09*
