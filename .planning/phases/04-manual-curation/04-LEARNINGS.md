---
phase: 4
phase_name: "manual-curation"
project: "storyTeller"
generated: "2026-05-13"
counts:
  decisions: 8
  lessons: 2
  patterns: 3
  surprises: 2
missing_artifacts:
  - "UAT.md"
---

# Phase 4 Learnings: manual-curation

## Decisions

### Curated Records Overlay Extracted Records
Manual corrections live in a separate CuratedRecord table. Extracted NarrativeRecord rows remain immutable so source extraction stays intact and reopenable.

**Rationale:** Preserves the extraction baseline for re-extraction comparison and audit; corrections don't destroy provenance.
**Source:** 04-01-PLAN.md, 04-manual-curation-01-SUMMARY.md

### Evidence-First Detail Payloads
Curation detail payloads include full evidence arrays from the source record so the edit surface can show supporting excerpts alongside editable fields.

**Rationale:** Users need evidence context to make informed corrections; hiding evidence during editing undermines trust in the extraction.
**Source:** 04-01-PLAN.md, 04-manual-curation-01-SUMMARY.md

### Dual ID Resolution for Curation Routes
Routes accept either source-record ID or curated-record ID to keep client flows simple regardless of which identifier the UI holds.

**Rationale:** The UI may navigate from extracted baselines or curated records; forcing a single ID type would require extra lookups.
**Source:** 04-manual-curation-01-SUMMARY.md, 04-manual-curation-02-SUMMARY.md

### Lineage-Preserving Merge
Duplicate merge keeps the losing character row as "merged" with explicit lineage (merged_into_id) instead of deleting it.

**Rationale:** Deletion would lose the extraction history; lineage preservation allows undo and audit trail.
**Source:** 04-manual-curation-03-SUMMARY.md

### Stable Relationship IDs via UUID5
Used deterministic UUID5-derived relationship IDs so relationship entries stay addressable even when sourced from extracted baseline data.

**Rationale:** Array-position-based addressing is fragile; stable IDs allow safe edits and removals across sessions.
**Source:** 04-manual-curation-03-SUMMARY.md

### Autosave for Low-Risk Edits, Confirmation for Destructive Actions
Canonical field edits (name, summary, attributes) autosave immediately. Merges and relationship removals require explicit confirmation UI.

**Rationale:** Low-risk edits benefit from frictionless saving; destructive actions need user intent verification.
**Source:** 04-manual-curation-04-SUMMARY.md

### Curation Inside Project Overview
The curation workspace ships inside the existing project overview instead of a detached admin screen.

**Rationale:** Curation should feel like part of the core product experience, not a separate tool.
**Source:** 04-manual-curation-04-SUMMARY.md

### Server-Authoritative Refresh After Mutations
Canonical state is always refreshed from the backend after mutations instead of relying on optimistic local merges.

**Rationale:** Optimistic UI during destructive edits (merge, relationship removal) risks showing stale state.
**Source:** 04-manual-curation-04-SUMMARY.md

---

## Lessons

### Detail-Refresh Timing Bug
A save label snapped back to "idle" immediately after successful autosave because the canonical refresh overwrote the local saved state. Had to preserve "saved" state across the backend refresh cycle.

**Context:** Discovered during Plan 04 UI implementation when autosave feedback disappeared too quickly.
**Source:** 04-manual-curation-04-SUMMARY.md

### Backend Curation Plans Had Zero Issues
Plans 01, 02, and 03 (backend curation foundation, mutations, merge/relationships) all completed with no issues encountered and no deviations from plan.

**Context:** Strong Phase 3 contracts and tested read paths made the curation layer straightforward to implement on top.
**Source:** 04-manual-curation-01-SUMMARY.md, 04-manual-curation-02-SUMMARY.md, 04-manual-curation-03-SUMMARY.md

---

## Patterns

### Canonical Override Layer
Prefer active curated data when it exists; fall back to extracted active-revision records when no curation has been applied. One query model handles both cases.

**When to use:** Any system where user corrections overlay machine-generated output without destroying the original.
**Source:** 04-manual-curation-01-SUMMARY.md

### Refresh-After-Mutation Canonical Sync
After every backend mutation (save, merge, relationship change), refresh the full detail payload from the server before updating the UI.

**When to use:** Any editing surface where destructive or multi-step mutations could leave optimistic UI in an inconsistent state.
**Source:** 04-manual-curation-04-SUMMARY.md

### PATCH Returns Refreshed Detail
Mutation endpoints return the updated detail payload after save so the UI can sync in one round trip instead of requiring a separate GET.

**When to use:** Any PATCH/PUT API where the client needs the authoritative post-mutation state immediately.
**Source:** 04-manual-curation-02-SUMMARY.md

---

## Surprises

### Phase 4 Backend Completed in 42 Minutes Total
Plans 01-03 (foundation, mutations, merge/relationships) completed in 20 + 10 + 12 minutes respectively, with zero deviations across all three.

**Impact:** Contract-first planning with strong upstream foundations enables remarkably fast backend execution.
**Source:** 04-manual-curation-01-SUMMARY.md, 04-manual-curation-02-SUMMARY.md, 04-manual-curation-03-SUMMARY.md

### Zero Deviations Across All 4 Plans
The entire phase (4 plans, 4 tasks) executed exactly as written with no auto-fixes, bugs, or blocking issues in the backend plans.

**Impact:** Validates that thorough phase research and locked contracts before planning dramatically reduce execution friction.
**Source:** 04-manual-curation-01-SUMMARY.md through 04-manual-curation-04-SUMMARY.md
