---
phase: 3
phase_name: "reviewable-extraction"
project: "storyTeller"
generated: "2026-05-13"
counts:
  decisions: 5
  lessons: 3
  patterns: 4
  surprises: 2
missing_artifacts:
  - "UAT.md"
---

# Phase 3 Learnings: reviewable-extraction

## Decisions

### Default to Local Ollama with Paid-Provider Guardrails
Extraction defaults to local Ollama and blocks paid providers (OpenAI, Anthropic) unless allowPaidProvider is explicitly set to true in config.

**Rationale:** Prevents accidental cost from model API calls during development; paid providers are opt-in only.
**Source:** 03-01-PLAN.md, 03-reviewable-extraction-01-SUMMARY.md

### Provider-Neutral Extraction Boundary
The ingestion pipeline depends only on an extraction-service interface, not Ollama-specific code. The live provider is injected at runtime.

**Rationale:** Allows swapping providers without touching pipeline orchestration code.
**Source:** 03-02-PLAN.md, 03-reviewable-extraction-02-SUMMARY.md

### Best-Effort Evidence Alignment
Matched citations create SourceSpan and EvidenceLink rows. Unmatched citations are skipped without failing the run.

**Rationale:** LLM-generated evidence excerpts won't always match normalized story text exactly; failing on mismatches would make extraction fragile.
**Source:** 03-02-PLAN.md, 03-reviewable-extraction-02-SUMMARY.md

### Combined Locations and Organizations Endpoint
The /locations endpoint returns both location and organization records in one array, differentiated by recordType.

**Rationale:** Phase context allows a combined endpoint; separate endpoints would add unnecessary API surface.
**Source:** 03-03-PLAN.md, 03-reviewable-extraction-03-SUMMARY.md

### Standard Library HTTP for Ollama Provider
Used Python's standard library HTTP client for the Ollama provider instead of adding a third-party dependency.

**Rationale:** Ollama's API is simple enough that a new dependency (like httpx) would be overhead for minimal benefit.
**Source:** 03-reviewable-extraction-02-SUMMARY.md

---

## Lessons

### Extraction Stub Must Be Updated When Extraction Becomes Required
Pre-Phase-03 worker completion tests broke when extraction became a required pipeline stage. Tests had to stub extraction explicitly.

**Context:** The worker test previously passed because the extracting stage was a no-op placeholder; adding real extraction logic made the stub mandatory.
**Source:** 03-reviewable-extraction-02-SUMMARY.md

### Pytest Collection Conflicts with Duplicate Basenames
Three new test files used the same basename in different directories. Pytest collected them as one flat module namespace, causing conflicts. Fixed by adding __init__.py packages.

**Context:** Surfaced during Plan 01 when repositories, services, and API test directories all had test_project_exploration.py-style names.
**Source:** 03-reviewable-extraction-01-SUMMARY.md (deviation in 05-SUMMARY-01)

### Missing Import Blocks App Load
First implementation pass for the record list endpoints missed the NarrativeRecordListItemResponse import in projects.py, preventing the API app from starting.

**Context:** Discovered immediately during verification; adding the import resolved it.
**Source:** 03-reviewable-extraction-03-SUMMARY.md

---

## Patterns

### Typed Extraction Envelope Validation
Parse all provider output through typed Pydantic models before any database write occurs. Reject unknown record kinds and malformed evidence payloads at the boundary.

**When to use:** Any pipeline that ingests structured output from an LLM or external system before persisting it.
**Source:** 03-02-PLAN.md, 03-reviewable-extraction-02-SUMMARY.md

### Revision-Scoped Record Writes
Narrative records and evidence are written against the new processing revision, then promoted to active only through the complete_run path.

**When to use:** Any system where partial or failed writes must not affect user-visible state.
**Source:** 03-02-PLAN.md, 03-reviewable-extraction-02-SUMMARY.md

### Thin API Handlers Delegating to Services
Endpoint handlers stay thin and delegate record shaping to a shared service (project_records.py). Serialization logic lives in one place.

**When to use:** Any API layer where multiple endpoints need consistent payload formatting.
**Source:** 03-reviewable-extraction-03-SUMMARY.md

### Active-Revision Scoped Reads
All review endpoints scope queries through project.active_revision_id so stale or failed-rerun data is never returned.

**When to use:** Any read path where multiple data versions exist and only the latest successful version should be visible.
**Source:** 03-reviewable-extraction-03-SUMMARY.md

---

## Surprises

### Plans 02 and 03 Executed with Zero Deviations
Both implementation plans executed exactly as written with no auto-fixes, no bugs, and no blocking issues.

**Impact:** Well-researched, contract-first planning with locked interfaces appears to dramatically reduce execution surprises.
**Source:** 03-reviewable-extraction-02-SUMMARY.md, 03-reviewable-extraction-03-SUMMARY.md

### Deterministic Excerpt Matching Was Sufficient
Exact, case-insensitive, and normalized-whitespace matching handled evidence alignment without needing fuzzy search or expensive string similarity algorithms.

**Impact:** Kept the extraction persistence layer simple and fast; fuzzy matching can be deferred until evidence quality data shows it's needed.
**Source:** 03-reviewable-extraction-02-SUMMARY.md
