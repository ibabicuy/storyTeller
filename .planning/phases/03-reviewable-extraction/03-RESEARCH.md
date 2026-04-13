# Phase 03: reviewable-extraction - Research

**Researched:** 2026-04-11
**Domain:** LLM-backed narrative extraction on top of the existing ingestion pipeline and evidence-first schema
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

### LLM provider architecture
- **D-01:** Local Ollama is the default extraction provider.
- **D-02:** The extraction engine must be provider-swappable so later Claude/OpenAI support does not require rewriting pipeline logic.
- **D-03:** A project-level config file stores the active provider and model settings.
- **D-04:** A CLI command switches provider and model in one step.
- **D-05:** Paid providers require an explicit opt-in guard before any remote API call is allowed.

### Record field depth
- **D-06:** Characters need `canonical_name`, aliases, summary, traits, roles, and relationship stubs.
- **D-06:** Events need `canonical_name`, summary, participant names, location name, and time markers.
- **D-06:** Locations and organizations need `canonical_name`, summary/description, with organizations also carrying member-name stubs.
- **D-07:** Rich record details live in `NarrativeRecord.attributes_json` alongside top-level `record_type`, `canonical_name`, and `summary`.
- **D-08:** Extraction quality is best-effort; sparse fields are acceptable in Phase 3.

### Evidence linking
- **D-09:** Extraction should request source citations and persist them as `SourceSpan` plus `EvidenceLink`.
- **D-10:** Span matching is best-effort and must not fail the run solely because exact offsets were not found.
- **D-11:** Evidence confidence is optional in this phase.

### API surface
- **D-12:** Add minimal list endpoints for characters, events, and locations/organizations.
- **D-13:** Endpoints return records from the active revision only.
- **D-14:** Response payloads stay camelCase.

### Pipeline integration
- **D-15:** The real extraction step replaces the current `extracting` stub in `ingestion_pipeline.py`.
- **D-16:** Extraction failure marks the run failed at `extracting` and preserves the last successful revision.

### the agent's Discretion
- Exact extraction prompt structure and chunking strategy
- Exact config file location and CLI module layout
- Span-alignment algorithm details
- Whether one provider implementation ships now or multiple implementations ship behind the same interface

### Deferred Ideas (OUT OF SCOPE)
- Manual correction forms and merge UX
- Relationship graph traversal and editing
- Deep knowledge-state modeling beyond simple record attributes
- Real-time collaborative review flows
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| EXTRACT-01 | System extracts characters from the uploaded story into structured records. | Use a typed extraction result model that maps character payloads into `NarrativeRecord(record_type='character')` plus optional evidence links. |
| EXTRACT-02 | System extracts events from the uploaded story into structured records. | Reuse the same extraction envelope for event payloads with participant/location/time-marker attributes stored in `attributes_json`. |
| EXTRACT-03 | System extracts locations and organizations from the uploaded story into structured records. | Persist both record types through one repository path and expose them through a reviewable list contract filtered by active revision. |
</phase_requirements>

## Summary

Phase 3 should keep the existing ingestion shape intact and fill the missing `extracting` stage with a typed extraction service, not a second orchestration system. [VERIFIED: codebase] Phase 2 already gives this project queue-backed runs, active-revision promotion, and a worker loop. The Phase 3 plan should therefore add a provider-abstracted extraction layer, narrative-record persistence helpers, best-effort evidence alignment, and minimal read APIs over the active revision.

The schema foundation is already strong enough to avoid a large migration. [VERIFIED: codebase] `NarrativeRecord`, `SourceSpan`, and `EvidenceLink` already exist; the missing work is shaping extraction payloads, linking them to the newly created processing revision, and exposing reviewable read contracts. The main design choice is to keep rich type-specific details in `attributes_json` for now rather than exploding into per-record tables before curation and exploration requirements are proven.

The safest provider strategy for this phase is one real provider implementation behind a stable interface. [VERIFIED: phase context] Ship `OllamaExtractionProvider` as the only live backend in Phase 3, but define configuration, registry, and CLI primitives so paid providers can be added later without touching pipeline logic. This satisfies the user’s pluggability requirement without introducing unsupported SDKs or accidental paid calls during the first extraction phase.

**Primary recommendation:** implement `app/services/extraction/` as a provider-neutral package with typed result parsing, a repo-root or service-root JSON config file defaulting to local Ollama, best-effort excerpt-to-offset alignment, and active-revision-scoped list endpoints for downstream review surfaces. [VERIFIED: codebase] [VERIFIED: phase context]

## Project Constraints

- The MVP remains exploration-first for fans and lore explorers; Phase 3 is about trustworthy structured output, not high-polish review UI. [VERIFIED: AGENTS.md]
- Existing API contracts are camelCase externally and snake_case internally. [VERIFIED: codebase]
- Phase 2’s rerun safety must remain intact: failed or in-flight runs must not replace the last successful revision. [VERIFIED: codebase] [VERIFIED: phase context]

## Standard Stack

### Core

| Library | Purpose | Why Standard |
|---------|---------|--------------|
| Existing FastAPI + SQLAlchemy service | Extraction pipeline wiring, config CLI entrypoint, and reviewable record endpoints | The repo already runs ingestion through this stack, and Phase 3 should extend that path instead of introducing a new runtime. [VERIFIED: codebase] |
| Pydantic result models | Typed extraction envelopes for characters, events, locations, organizations, and evidence snippets | The extraction boundary needs schema discipline before persistence touches shared tables. [VERIFIED: project stack] |
| JSON config file | Provider selection, model name, base URL, and paid-provider opt-in | Meets `D-03` and keeps local development explicit and inspectable. [VERIFIED: phase context] |
| Ollama HTTP API | Local no-cost default extraction provider | Satisfies `D-01` without adding paid API keys or external retention concerns in the default path. [VERIFIED: phase context] |

### Supporting

| Tool/Pattern | Purpose | When to Use |
|--------------|---------|-------------|
| `httpx` | Async/sync HTTP client for Ollama requests | Use if Phase 3 implements the provider over HTTP instead of shelling out. |
| `argparse`-based CLI module | `llm set` style config editing | Use to satisfy `D-04` without adding an extra CLI framework dependency. |
| Repository-level record serializer | Shared character/event/location response shaping | Use so API handlers stay thin and later curation/UI work can reuse one authoritative record mapper. |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| One live Ollama provider behind an interface | Full Ollama + OpenAI + Claude implementations now | Too much provider surface for the first extraction slice, and it increases test/setup burden before the review workflow exists. |
| `attributes_json` for type-specific details | Dedicated character/event/location tables | Better long-term normalization, but it overcommits schema before Phase 4 correction and Phase 5 exploration prove which fields need relational promotion. |
| Best-effort excerpt alignment | Hard failure when evidence offsets are not found | Violates `D-10` and would make extraction brittle on real model output. |

## Architecture Patterns

### Pattern 1: Provider-Neutral Extraction Boundary
**What:** Create a small extraction interface like `ExtractionProvider.extract(document_text, config) -> ExtractionEnvelope`.

**When to use:** Always at the LLM boundary so provider switching changes config and provider registration, not pipeline control flow.

**Why:** The current code has no extraction service yet, so this is the right place to lock the seam before implementation spreads across the pipeline.

### Pattern 2: Persist Against the Newly Created Revision, Then Promote on Success
**What:** Keep the current Phase 2 order where a processing revision is created during the run and only becomes active when the run completes.

**When to use:** Every extraction run, especially reruns.

**Why:** This preserves the last successful visible data while a new extraction is running or if it fails.

### Pattern 3: Best-Effort Evidence Alignment
**What:** Ask the model for short supporting excerpts, search the normalized story text for them, and create `SourceSpan` only when offsets can be found reliably.

**When to use:** For every extracted record that includes evidence.

**Why:** This satisfies the evidence-first product direction without letting imperfect citation matching kill otherwise-valuable extraction output.

### Pattern 4: Active-Revision Record Reads
**What:** Read reviewable records through `project.active_revision_id`, not by “latest revision number” or unscoped project-wide records.

**When to use:** Every new list endpoint in this phase.

**Why:** Phase 2 already made active revision the visibility contract for reruns, and Phase 3 read APIs should preserve that rule.

### Anti-Patterns to Avoid

- Running extraction inline in the project-create request path instead of the worker-backed pipeline.
- Making provider choice a code edit instead of a config change.
- Requiring exact evidence offsets for every record before persistence succeeds.
- Returning all historical narrative records instead of only the active revision’s reviewable slice.
- Shipping record endpoints that leak backend snake_case or raw SQLAlchemy rows directly.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Provider switching | `if/elif` logic scattered through `ingestion_pipeline.py` | One provider registry plus config loader | Keeps Phase 3 swappable instead of coupling the pipeline to Ollama details. |
| Type-specific storage explosion | Four new relational models immediately | `NarrativeRecord` + `attributes_json` | Existing schema already supports the first reviewable slice with less migration overhead. |
| Endpoint serialization | Per-route ad hoc dict assembly | Shared response schemas/serializers | Keeps active-revision filtering and evidence counts consistent across routes. |
| Evidence matching perfection | Complex fuzzy-search subsystem up front | Deterministic exact/normalized excerpt search first | Best-effort evidence is enough for this phase and easier to test. |

## Common Pitfalls

### Pitfall 1: Letting provider config live only in environment variables
**What goes wrong:** switching providers or models becomes opaque, hard to inspect, and difficult to guard for paid APIs.

**How to avoid:** store one checked-in shape for config discovery and one local JSON file for mutable values; make the CLI the normal write path.

### Pitfall 2: Mixing extraction parsing with persistence side effects
**What goes wrong:** malformed provider output becomes harder to test and rerun because parsing, validation, and DB writes all fail together.

**How to avoid:** parse provider output into typed models first, then persist through one repository transaction.

### Pitfall 3: Treating unmatched evidence as a fatal error
**What goes wrong:** otherwise-correct character or event extraction fails because one excerpt did not align exactly to the normalized text.

**How to avoid:** persist the record, create spans only for matched excerpts, and surface unmatched-evidence metrics in logs or summaries instead of user-facing failure.

### Pitfall 4: Returning location and organization payloads through separate inconsistent shapes
**What goes wrong:** downstream review and exploration work has to normalize two nearly identical payloads later.

**How to avoid:** use one common narrative-record list item shape with `recordType` differentiation and type-specific `attributes`.

## Validation Architecture

- Wave 0 should add backend contract tests for provider config, extraction result parsing, active-revision record listing, and extraction-stage failure handling before implementation fills those paths.
- Every plan should retain a focused pytest command so Phase 3 work stays fast to validate inside the existing API service.
- One manual verification remains necessary: run against a real local Ollama model and inspect whether extracted records and evidence are plausibly grounded for a representative story sample.

## Key Insight

Phase 3 is not “add AI” in the abstract. It is “turn the existing durable ingestion pipeline into a trustworthy record-producing system without weakening Phase 2’s revision and rerun guarantees.” The plan should therefore center on seams, contracts, and persistence rules first, and treat the model call itself as just one replaceable component inside that boundary.
