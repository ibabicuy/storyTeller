# Pitfalls Research

**Domain:** Narrative intelligence platforms for story ingestion, extraction, timeline reasoning, and editable graph exploration
**Researched:** 2026-04-09
**Confidence:** MEDIUM

## Critical Pitfalls

### Pitfall 1: Treating extraction output as canonical truth instead of evidence-backed hypotheses

**What goes wrong:**
The product presents extracted characters, events, relationships, and timeline entries as if they are settled facts. Users then discover obvious misses, merged characters, invented relations, or bad timestamps and stop trusting the system. Once trust breaks, downstream exploration features do not matter.

**Why it happens:**
Teams optimize for a polished demo instead of a reviewable system. LLM extraction looks coherent in samples, so builders skip explicit confidence, source spans, disagreement handling, and correction workflows.

**How to avoid:**
Make every extracted object traceable to source evidence from day one. Store source spans, extraction method, model/version, confidence, and review status on every entity, event, relation, and timeline assertion. In UI, label outputs as suggested structure until reviewed. Design correction as a first-class workflow, not an admin afterthought.

**Warning signs:**
- Users cannot answer “why does the system think this?”
- A wrong extraction requires re-running the whole pipeline instead of editing one assertion
- Demo data looks good, but real stories trigger frequent “that never happened” reactions
- The data model has `character` and `event` tables, but no assertion/evidence/provenance records

**Phase to address:**
Phase: Extraction foundation and provenance model

---

### Pitfall 2: Modeling narrative events as simple binary edges instead of event-centered facts

**What goes wrong:**
Important story facts cannot be represented cleanly. A scene/event usually involves multiple actors, objects, locations, times, causes, consequences, and perspective qualifiers. If the graph is built mostly from binary edges like `CHARACTER_A -> BETRAYS -> CHARACTER_B`, the platform loses context, qualifiers, and editability. Timeline and graph views then disagree because each reconstructs missing context differently.

**Why it happens:**
Binary entity-relationship graphs are fast to prototype and look intuitive in early demos. But narrative data is usually hyper-relational: one event needs more than two connected things plus qualifiers.

**How to avoid:**
Adopt an event-centered schema. Represent events/scenes/interactions as first-class nodes with typed participant roles, temporal qualifiers, source spans, and causal links. Use intermediate nodes or equivalent assertion objects when a relation needs shared context or qualifiers. Keep “display shortcuts” derived from the canonical event model, not the reverse.

**Warning signs:**
- Relationship tables keep accumulating ad hoc columns like `time_text`, `certainty`, `source_sentence`, `role`, `narrator`
- The same story fact must be duplicated across timeline, graph, and character views
- Queries for “who knew X when?” or “who was present during Y?” become brittle and expensive
- Product debates keep recurring around whether a property belongs on an edge, node, or custom JSON blob

**Phase to address:**
Phase: Canonical narrative schema and storage design

---

### Pitfall 3: Oversimplifying time to a single timestamp or total ordering

**What goes wrong:**
The platform produces timelines that look neat but are wrong. Narrative time is often relative, fuzzy, conflicting, nested, or viewpoint-dependent. Flashbacks, parallel threads, inferred durations, and uncertain ordering get flattened into one date or one list. Later reasoning features become impossible to trust.

**Why it happens:**
Traditional product schemas assume one event has one timestamp. Story text rarely works that way. Research on temporal reasoning and timeline extraction consistently shows that ordering is easier than full localization and that implicit events and multi-step reasoning remain hard.

**How to avoid:**
Represent time as typed constraints, not just a single field. Store absolute time when known, relative anchors when inferred, uncertainty bounds, ordering edges (`before`, `after`, `overlaps`), and narrative-vs-story chronology where relevant. Separate “text order”, “story world order”, and “publication/chapter order”. Build the first timeline UI around uncertainty and conflict disclosure, not fake precision.

**Warning signs:**
- Every event has exactly one `datetime` even when the text only says “later” or “years before”
- Flashbacks or simultaneous scenes force manual hacks
- The system can rank events but cannot explain why event A precedes event B
- Users report that broad ordering is right but exact placement is often wrong

**Phase to address:**
Phase: Temporal representation and reasoning layer

---

### Pitfall 4: Ignoring cross-sentence context, coreference, and implicit events during extraction

**What goes wrong:**
Character identity splits, events miss arguments, and relations disappear whenever information is distributed across paragraphs. The product extracts locally plausible fragments but fails at document-level coherence. Users then see duplicate characters, incomplete event cards, and broken causal chains.

**Why it happens:**
Teams chunk text for cost and speed, then run extraction independently per chunk. But narrative facts often require long-distance dependencies, discourse relations, and implicit event inference. Current LLMs and smaller IE systems still struggle with long-distance event relations and transitivity without extra structure or supervision.

**How to avoid:**
Design extraction as a staged document-level pipeline: segmentation, coreference/entity normalization, candidate event extraction, cross-chunk reconciliation, then global consistency checks. Preserve overlap windows and document anchors. Maintain a merge/review queue for entity and event resolution. Benchmark on long scenes and multi-chapter passages, not only isolated excerpts.

**Warning signs:**
- The same character appears under multiple names or aliases after ingestion
- Event arguments are strong within one paragraph and weak across paragraphs
- Temporal/causal links collapse at chapter boundaries
- The system performs well on hand-picked excerpts and badly on whole-book uploads

**Phase to address:**
Phase: Document-level extraction and reconciliation

---

### Pitfall 5: Failing to model character knowledge, perspective, and contradiction separately from world state

**What goes wrong:**
The graph answers “what happened” but cannot answer “who knew what, when, and why they believed it.” Mystery, unreliable narration, deception, and reveals become impossible to represent. The platform then confuses author-ground truth, narrator claims, and character beliefs in a single fact layer.

**Why it happens:**
Builders start with encyclopedia-style knowledge graphs. Stories are different: many important facts are viewpoint-scoped, temporary, false, or only partially observed.

**How to avoid:**
Separate fact assertions into layers: world-state events, character belief/knowledge state, and narration claims. Attach each assertion to an epistemic owner, time scope, and evidence. Support contradiction explicitly rather than forcing one “correct” value too early. Make POV filters part of the exploration UX.

**Warning signs:**
- There is no place in the schema to store false beliefs or disputed interpretations
- “Character knowledge” is derived from event participation alone
- Mystery/reveal stories produce obviously wrong character summaries
- Editors have to overwrite world facts to represent what a character believed at the time

**Phase to address:**
Phase: Knowledge-state model and POV-aware views

---

### Pitfall 6: Shipping an editable UI without provenance, versioning, and reversible corrections

**What goes wrong:**
Manual correction becomes destructive. Users can fix data, but nobody can tell what changed, why, or whether a later re-extraction should preserve or overwrite those edits. Teams then freeze pipeline improvements because they are afraid of destroying user work.

**Why it happens:**
Editing is treated as normal CRUD over “final” objects. That works for generic admin tools, not for AI-extracted narrative structure that will be iterated and reprocessed.

**How to avoid:**
Use versioned assertions and patch-style edits. Distinguish machine suggestions, accepted facts, and user-authored overrides. Store who changed what, when, and against which extraction version. Support diff, undo, selective re-extraction, and merge policies. Build reprocessing around stable IDs plus source/evidence anchors.

**Warning signs:**
- Re-running extraction creates duplicates or silently wipes edits
- There is no diff between original extraction and current project state
- Support requests require database surgery to recover user work
- Product discussions mention “just lock the project after editing” as a workaround

**Phase to address:**
Phase: Editing workflow, versioning, and reprocessing rules

---

### Pitfall 7: Building a graph visualization that turns into a hairball

**What goes wrong:**
The visualization technically works but is unreadable. Users see a dense network blob, cannot answer story questions, and stop using the graph except for screenshots. Performance then degrades at the same moment comprehension does.

**Why it happens:**
Teams equate “graph product” with “show the whole graph.” But large connected graphs are usually visual noise. Story exploration needs task-oriented subgraphs, filters, and transitions between local contexts.

**How to avoid:**
Design exploration around user questions, not raw topology. Default to scoped views: one character, one event neighborhood, one arc, one chapter, one belief state, one causal chain. Add path queries, neighborhood expansion, time slicing, and semantic filters before adding bigger canvases. Keep overview views aggregated and summary-first.

**Warning signs:**
- The default view renders most of the project graph at once
- Users spend time panning and zooming rather than answering concrete questions
- Layout changes alter understanding more than the underlying data
- Performance work focuses on rendering more nodes instead of showing fewer, better nodes

**Phase to address:**
Phase: Exploration UX and graph interaction design

---

### Pitfall 8: Measuring quality with generic NLP metrics instead of story-specific product accuracy

**What goes wrong:**
The team reports decent extraction scores while users still find the product unreliable. Metrics hide the actual failure modes: bad merges, missing provenance, wrong reveal order, broken character knowledge states, and irrecoverable edits.

**Why it happens:**
Precision/recall at component level is easier to compute than end-to-end story usability. Teams inherit IE benchmarks that do not match narrative product requirements.

**How to avoid:**
Define a narrative eval suite early. Include gold stories and rubric-based review for: entity resolution, event completeness, temporal ordering, temporal localization, source attribution, POV accuracy, edit survival after reprocessing, and answerability of real user questions. Track both model metrics and product metrics.

**Warning signs:**
- The team cites NER F1, but cannot show “timeline accuracy after edit” or “duplicate character rate”
- Regression testing ignores chapter-length and whole-story documents
- Evaluation datasets do not include flashbacks, aliases, reveals, or unreliable narrators
- Qualitative user complaints do not map to any automated regression

**Phase to address:**
Phase: Evaluation harness and acceptance criteria

## Technical Debt Patterns

Shortcuts that seem reasonable but create long-term problems.

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| Store extracted narrative objects as opaque JSON blobs | Fast MVP ingestion | Hard to diff, validate, migrate, query, or edit precisely | Only for raw model outputs, never as canonical project state |
| Use one universal `related_to` edge type | Simple initial graph | Ambiguous semantics, weak queries, weak UI filters, painful reasoning | Never for canonical graph |
| Flatten time to one sortable field | Easy timeline rendering | False precision, broken flashbacks, no uncertainty support | Only for temporary display caches derived from richer temporal data |
| Re-run full extraction after every user correction | Simple pipeline orchestration | Destroys trust, duplicates entities, loses edits | Never once users can edit |
| Render full graph by default | Impressive demos | Hairball UX and performance collapse | Only for tiny fixture datasets |
| Evaluate only on short excerpts | Cheap benchmarking | Hides document-level failures | Acceptable during early model debugging, not for release gates |

## Integration Gotchas

Common mistakes when connecting to external services.

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| OCR / document parsing | Treat parser output as clean narrative text | Preserve layout/page anchors, detect OCR confidence, and surface low-confidence sections for review |
| LLM extraction provider | Hard-code prompts and accept provider-specific JSON as canonical schema | Normalize to an internal assertion schema with provider/model version metadata |
| Graph database | Mirror UI concepts directly into graph storage without query-driven modeling | Model for narrative questions first, then derive view models and cached projections |
| Relational store + graph store | Let IDs drift independently across stores | Use stable canonical IDs and explicit sync/version boundaries |
| Embeddings / retrieval | Retrieve semantically similar passages without temporal or POV constraints | Add time-aware and perspective-aware filters before generation or summarization |
| Annotation / review tooling | Keep review comments outside the project data model | Store reviewer decisions, disagreement, and resolution state as first-class records |

## Performance Traps

Patterns that work at small scale but fail as usage grows.

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| Full-project graph layout on every load | Slow initial render, browser jank, unreadable canvas | Precompute summaries and load scoped subgraphs lazily | Usually breaks at medium-size novels or multi-document projects |
| Recomputing entity resolution globally after each edit | Long save times and edit fear | Use incremental reconciliation with targeted invalidation | Breaks once projects have many chapters and aliases |
| Running document-level extraction as a single monolithic prompt | High cost, inconsistent outputs, hard retries | Stage extraction and reconciliation with idempotent checkpoints | Breaks on long stories and under provider rate limits |
| Mixing operational queries with analytical graph traversals | Slow page loads and unpredictable latency | Separate product queries, background jobs, and heavy analytics | Breaks when concurrent users explore dense projects |
| Using only client-side state for edit sessions | Lost work on refresh and difficult collaboration | Persist draft edits and revision state server-side | Breaks as soon as sessions become longer than a few minutes |

## Security Mistakes

Domain-specific security issues beyond general web security.

| Mistake | Risk | Prevention |
|---------|------|------------|
| Sending whole copyrighted manuscripts to third-party models without explicit policy controls | Legal and trust risk | Define provider policy, retention settings, and customer-visible data handling terms before upload is enabled |
| Logging raw story text and prompts indiscriminately | Sensitive or proprietary text leakage | Redact logs, separate telemetry from content, and make retention configurable |
| Weak tenant isolation for project graphs and extracted assets | Cross-project data exposure | Enforce tenant scoping at storage, query, cache, and job layers |
| Allowing arbitrary graph edits without audit trail | Silent data tampering and unrecoverable corruption | Require authenticated edits, revision history, and reversible changes |

## UX Pitfalls

Common user experience mistakes in this domain.

| Pitfall | User Impact | Better Approach |
|---------|-------------|-----------------|
| Pretending uncertain inferences are precise facts | Users stop trusting the platform after first obvious mistake | Expose confidence, uncertainty, and evidence inline |
| Mixing text order and story chronology in one timeline without labels | Users misunderstand flashbacks and reveals | Let users switch between narrative order and world chronology |
| Forcing graph exploration as the primary interface | Many users cannot answer simple lore questions quickly | Combine graph, timeline, entity sheets, and evidence panels |
| Hiding correction tools behind expert-only flows | Users see errors but cannot fix them efficiently | Put lightweight correction actions directly on extracted objects |
| Using generic entity names after extraction merge | Users cannot tell whether two mentions were merged correctly | Show aliases, mentions, and source passages next to canonical names |

## "Looks Done But Isn't" Checklist

- [ ] **Story ingestion:** Often missing parser confidence and source anchors; verify each extracted assertion links back to text spans.
- [ ] **Timeline view:** Often missing uncertainty and narrative-order/story-order distinction; verify flashbacks and simultaneous events render correctly.
- [ ] **Character graph:** Often missing alias resolution and participant-role semantics; verify one character is not split into many nodes.
- [ ] **Manual correction:** Often missing version history and safe re-extraction behavior; verify edits survive pipeline upgrades.
- [ ] **Knowledge view:** Often missing POV scoping; verify the system can represent false beliefs and later reveals.
- [ ] **Quality gate:** Often missing whole-story regression tests; verify chapter-scale and full-project evaluation sets exist.

## Recovery Strategies

When pitfalls occur despite prevention, how to recover.

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| Evidence-less extraction | HIGH | Add assertion/evidence tables, backfill provenance where possible, and mark unsupported legacy facts as low-trust until reviewed |
| Binary graph schema | HIGH | Introduce canonical event nodes and migrate relationship data into event/assertion records with compatibility views |
| Oversimplified time model | HIGH | Add temporal relation layer, uncertainty fields, and recompute timelines from constraints instead of flat timestamps |
| Cross-chunk incoherence | MEDIUM | Build reconciliation jobs for aliases/coreference, regenerate canonical IDs, and add document-level regression tests |
| No edit versioning | HIGH | Freeze destructive reprocessing, add revision history, migrate current state to versioned assertions, then resume extraction updates |
| Hairball visualization | MEDIUM | Replace default whole-graph view with scoped subgraph entry points and cached summaries |
| Weak eval harness | MEDIUM | Create a gold-story benchmark pack, encode user-facing acceptance tests, and require regression pass before shipping |

## Pitfall-to-Phase Mapping

How roadmap phases should address these pitfalls.

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| Extraction treated as truth | Extraction foundation and provenance model | Every entity/event/relation shows source evidence, confidence, and review state |
| Binary schema for narrative facts | Canonical narrative schema and storage design | One complex scene can be represented without custom JSON hacks or duplicated facts |
| Oversimplified time | Temporal representation and reasoning layer | The same project supports narrative order, world chronology, uncertainty, and relative constraints |
| Chunk-local extraction | Document-level extraction and reconciliation | Whole-story ingestion keeps aliases, cross-paragraph arguments, and chapter-spanning relations coherent |
| No POV / knowledge-state model | Knowledge-state model and POV-aware views | Users can ask who knew a fact at a given point and get defensible results |
| No edit versioning | Editing workflow, versioning, and reprocessing rules | Re-extraction preserves accepted edits and exposes a diff |
| Hairball graph UX | Exploration UX and graph interaction design | Users answer concrete story questions faster in scoped views than in full-graph views |
| Weak evaluation | Evaluation harness and acceptance criteria | Release gates include whole-story, timeline, POV, and edit-survival regressions |

## Sources

- Neo4j, “What is graph data modeling?” https://neo4j.com/docs/getting-started/data-modeling/  [HIGH]
- Neo4j, “Graph modeling tips” https://neo4j.com/docs/getting-started/data-modeling/modeling-tips/  [HIGH]
- Neo4j, “Modeling designs” https://neo4j.com/docs/getting-started/data-modeling/modeling-designs/  [HIGH]
- Neo4j GraphAcademy, “Common Graph Structures” https://neo4j.com/graphacademy/training-gdm-40/04-common-graph-structures/  [HIGH]
- Cytoscape.js blog, “Using layouts” https://blog.js.cytoscape.org/2020/05/11/layouts/  [MEDIUM]
- spaCy API, “Scorer” https://spacy.io/api/scorer  [HIGH]
- spaCy API, “EntityRuler” https://spacy.io/api/entityruler/  [HIGH]
- Prodigy docs, “Review” https://prodi.gy/docs/review/  [HIGH]
- Wang and Weiss, “A Large-Language Model Framework for Relative Timeline Extraction from PubMed Case Reports” https://pmc.ncbi.nlm.nih.gov/articles/PMC12306810/  [MEDIUM]
- Zhou et al., “Temporal Reasoning on Implicit Events from Distant Supervision” https://aclanthology.org/2021.naacl-main.107/  [HIGH]
- Zhang et al., “Narrative-of-Thought: Improving Temporal Reasoning of Large Language Models via Recounted Narratives” https://aclanthology.org/2024.findings-emnlp.963/  [HIGH]
- Wei et al., “Are LLMs Good Annotators for Discourse-level Event Relation Extraction?” https://aclanthology.org/2024.findings-emnlp.1/  [HIGH]
- Wang et al., “MAVEN-ERE: A Unified Large-scale Dataset for Event Coreference, Temporal, Causal, and Subevent Relation Extraction” https://aclanthology.org/2022.emnlp-main.60/  [HIGH]
- Ding et al., “Temporal Fact Reasoning over Hyper-Relational Knowledge Graphs” https://aclanthology.org/2024.findings-emnlp.20/  [HIGH]
- Jiang et al., “Towards Explainable Temporal Reasoning in Large Language Models: A Structure-Aware Generative Framework” https://aclanthology.org/2025.findings-acl.378/  [HIGH]

---
*Pitfalls research for: narrative intelligence platforms*
*Researched: 2026-04-09*
