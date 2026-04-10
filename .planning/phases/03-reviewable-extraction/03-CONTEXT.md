# Phase 3: Reviewable Extraction - Context

**Gathered:** 2026-04-10
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase wires real LLM-backed extraction into the existing ingestion pipeline. When a processing run advances to the `extracting` stage, the system calls a configured LLM to produce structured `NarrativeRecord` rows for characters, events, locations, and organizations — with best-effort `EvidenceLink` citations to `SourceSpan` passages. Three minimal list endpoints expose the extracted records so downstream phases and tests can consume them. The correction workflow, exploration UI, and relationship graph views are separate phases.

</domain>

<decisions>
## Implementation Decisions

### LLM provider architecture
- **D-01:** Local Ollama is the default extraction provider — no API cost incurred unless the user explicitly switches.
- **D-02:** The extraction engine must be provider-swappable: an abstraction layer (adapter/interface) allows swapping to Claude, OpenAI, or any other LLM without touching extraction logic.
- **D-03:** A project-level config file stores the active LLM provider and its settings (model name, base URL, etc.).
- **D-04:** A CLI command lets the user switch providers and model in one step (e.g., `python -m app.cli llm set --provider ollama --model llama3.2` or similar).
- **D-05:** Any API-based provider (Claude, OpenAI) must enforce a cost guardrail: the provider config must require an explicit opt-in flag or confirmation before any paid API call is made. The default state must be safe — Ollama runs without any guardrail prompt.

### Record field depth
- **D-06:** Extraction produces richer fields per record type rather than a minimal stub:
  - **Characters**: `canonical_name`, aliases (list), summary, traits (list), roles (list), relationship stubs (name + relationship type — not full record links yet)
  - **Events**: `canonical_name` (title), summary, participant names (list), location name (string ref), time markers / narrative order indicator
  - **Locations**: `canonical_name`, brief description
  - **Organizations**: `canonical_name`, brief description, member name stubs (list)
- **D-07:** These fields are stored in `attributes_json` on `NarrativeRecord` alongside `record_type` (`character`, `event`, `location`, `organization`) and top-level `canonical_name` + `summary`.
- **D-08:** Extraction quality is best-effort — partial or imperfect field population is acceptable. Phase 4 curation corrects mistakes.

### Evidence linking
- **D-09:** Extraction asks the LLM to cite the source passage(s) that support each extracted record. Results stored as `SourceSpan` + `EvidenceLink` rows.
- **D-10:** Span matching is best-effort: if the LLM returns a quoted excerpt, the system attempts a text search in the normalized story text to find the character offset range. Unmatched citations are stored as `EvidenceLink` with a null span (or skipped) rather than crashing the run.
- **D-11:** Confidence scoring on `EvidenceLink` is optional at this stage — default to null unless the LLM naturally returns a score.

### API surface
- **D-12:** Phase 3 adds three minimal list endpoints:
  - `GET /projects/{id}/characters` — returns character `NarrativeRecord` rows with their `EvidenceLink` count
  - `GET /projects/{id}/events` — returns event records with participants and location ref
  - `GET /projects/{id}/locations` — returns location and organization records combined or separately
- **D-13:** Endpoints return the active revision's records only (consistent with the Phase 2 reprocess-safe model).
- **D-14:** Response shape uses camelCase (established API contract from Phase 2).

### Pipeline integration
- **D-15:** The extraction step fills the existing `extracting` stage gap in `ingestion_pipeline.py` — it runs after normalization succeeds and before `complete_run` is called.
- **D-16:** If extraction fails (LLM unreachable, parse error), the run fails at the `extracting` stage with a clear error summary. The last successful revision is preserved (Phase 2 D-09 behavior unchanged).

### the agent's Discretion
- Exact prompt template structure and chunking strategy for long documents
- Whether extraction runs as one LLM call per record type or one combined call
- Ollama client library choice (e.g., `ollama` Python SDK or direct HTTP)
- Exact CLI command name and flag design
- Span offset search algorithm (exact match, fuzzy, or sentence-boundary alignment)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase definition
- `.planning/ROADMAP.md` — Defines the Phase 3 boundary, goal, and success criteria.

### Project scope
- `.planning/PROJECT.md` — Evidence-first lore explorer direction, v1 audience (fans/lore explorers), and product constraints.
- `.planning/REQUIREMENTS.md` — Phase 3 requirements: `EXTRACT-01`, `EXTRACT-02`, `EXTRACT-03`.

### Upstream implementation context
- `.planning/phases/01-canonical-story-foundation/01-CONTEXT.md` — Evidence model decisions: `NarrativeRecord`, `EvidenceLink`, `SourceSpan` as first-class schema.
- `.planning/phases/02-ingestion-orchestration/02-CONTEXT.md` — Pipeline architecture decisions: async runs, reprocess-safe revision model, stage progression, failure handling.
- `services/api/app/db/models.py` — Live schema: `NarrativeRecord`, `EvidenceLink`, `SourceSpan`, `ProcessingRun`, `ProjectRevision` — agents must read before designing extraction output.
- `services/api/app/services/ingestion_pipeline.py` — The extraction slot to fill: advances to `extracting` then immediately completes. Phase 3 replaces the stub with real extraction.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `NarrativeRecord` model already in DB with `record_type`, `canonical_name`, `summary`, `attributes_json` — no schema migration needed for the core record, only for richer attribute storage within JSON.
- `EvidenceLink` + `SourceSpan` models already in DB with character offset fields (`start_offset`, `end_offset`, `excerpt_text`) — evidence storage is ready to use.
- `ProcessingRun.stage` already has `"extracting"` as a valid stage value — the pipeline transition is already in place.
- `ingestion_pipeline.py → execute_processing_run()` is the integration point: extraction logic drops in between `mark_run_stage(session, run.id, "extracting")` and `complete_run(...)`.
- Normalization adapters write `source_document.story_text` — this is the plain text that extraction operates on.
- `repositories/processing_runs.py` has `complete_run`, `fail_run`, `mark_run_stage` — reuse these for extraction outcome handling.

### Established Patterns
- External API uses camelCase; backend internals use Python snake_case.
- One project = one source document (Phase 1, D-07) — extraction always operates on `run.project.source_documents[0].story_text`.
- `attributes_json` is a JSON column with no enforced schema — field structure is defined by extraction logic.
- Error handling: catch specific exceptions with user-readable `error_summary`, preserve last successful revision on failure.

### Integration Points
- Extraction output writes `NarrativeRecord` rows linked to `project_id` and the new `ProjectRevision` created by `_create_processing_revision()`.
- `EvidenceLink` rows link a `NarrativeRecord.id` to a `SourceSpan.id` — spans are created from extracted passage citations.
- New list endpoints connect to `repositories/` layer, returning records filtered by `project.active_revision_id`.

</code_context>

<specifics>
## Specific Ideas

- The LLM provider should feel like a first-class config concern — not an afterthought. The config file and CLI command are part of Phase 3 deliverables, not polish.
- The cost guardrail on paid providers is a hard requirement: Ollama must be the default, and switching to a paid API must require an explicit confirmation step to prevent accidental charges.
- Extraction quality is best-effort at this stage. The richer fields are targets, not hard requirements — a character with no extracted traits is still a valid record.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---
*Phase: 03-reviewable-extraction*
*Context gathered: 2026-04-10*
