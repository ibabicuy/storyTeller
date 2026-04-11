# Phase 4: Manual Curation - Research

**Researched:** 2026-04-11
**Domain:** Evidence-backed curation workflows across FastAPI persistence and Next.js project surfaces
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Manual curation lives inside the existing project experience rather than as a separate admin tool or modal-only flow.
- The first curation surface is an overview-adjacent review workspace with clear record-type sections, starting with characters and events.
- Each editable record opens into a form-plus-evidence view so the user can inspect extracted fields and supporting passages while making corrections.
- Character and event corrections save as canonical project state, not temporary client-side overrides.
- Low-risk field edits can autosave, while destructive actions such as merge and relationship removal require explicit confirmation.
- Reopening the project must show corrected canonical values by default.
- Phase 4 must preserve a distinction between raw extraction output and user-approved canonical data.
- Manual corrections must become the trusted read path for downstream UI and API consumers.
- Rerunning extraction must not silently overwrite human edits.
- Duplicate character handling uses an explicit merge action where the user chooses the surviving canonical character record.
- Merge behavior should preserve usable aliases, summaries, and related evidence or relationship references where feasible.
- Merged-away duplicates must remain explainable through lineage/history rather than simply disappearing.
- Relationship correction stays lightweight and evidence-backed: edit or remove extracted relationship claims that already exist in extracted/canonical data.
- Phase 4 does not become a freeform graph editor.

### the agent's Discretion
- Exact visual layout of the curation workspace
- Exact debouncing and optimistic-update strategy for non-destructive edits
- Exact persistence schema for canonical-vs-extracted state
- Exact merge conflict rules for combining summaries, roles, and aliases

### Deferred Ideas (OUT OF SCOPE)
- Freeform graph editing and relationship navigation across the story graph
- Search, filter, spoiler-boundary controls, and polished explorer surfaces
- Multi-user review workflows, moderation, or collaborative correction sessions

</user_constraints>

<research_summary>
## Summary

Phase 4 sits directly on top of the current Phase 3 review APIs and the Phase 2 active-revision model. The repo already has a clean separation between extracted `NarrativeRecord` rows, `EvidenceLink`/`SourceSpan` provenance, and a simple project overview shell in Next.js. The missing piece is not a brand-new subsystem; it is a canonical override layer plus mutation APIs that let the UI present corrected values without destroying extracted source-of-truth history.

The strongest fit for this codebase is a dedicated curation persistence layer instead of mutating extracted records in place. In-place mutation would erase provenance, make rerun behavior ambiguous, and fight the repo’s existing “active revision stays trustworthy” rule. A curation layer can preserve extracted records, store user-approved canonical values, track merges and relationship overrides, and let read APIs prefer curated data when present.

The recommended execution shape is: first lock the curation data contract and read path, then implement character/event edit mutations, then add merge plus relationship correction semantics, and finally build the overview-adjacent curation workspace in the web app. This keeps API and persistence risks ahead of UI polish and matches the existing evidence-first sequencing in the roadmap.

**Primary recommendation:** Add a canonical curation layer that overlays Phase 3 extracted records, then build Phase 4 around curation-specific API endpoints and an evidence-first workspace inside the existing project overview.
</research_summary>

<standard_stack>
## Standard Stack

The established tools for this phase are the ones already present in the repo.

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| FastAPI | existing repo baseline | Curation mutation and read endpoints | Already owns the project API surface and request validation patterns |
| SQLAlchemy + Alembic | existing repo baseline | Persistent canonical curation layer and migration path | Already defines all canonical project persistence and revision-aware models |
| Next.js App Router + React 19 | existing repo baseline | Overview-adjacent curation workspace | Already powers the project shell and client-side editing flows |
| Playwright | existing repo baseline | End-to-end verification of curation flows | Already configured as the web test runner for browser workflows |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Pydantic schemas in `services/api/app/schemas/projects.py` | existing repo baseline | CamelCase curation contracts | Use for all new request/response payloads |
| Existing autosave hook in `apps/web/src/lib/autosave/use-project-autosave.ts` | existing repo baseline | Debounced field-save behavior | Reuse for low-risk character/event form editing |
| Existing project record serialization helpers | existing repo baseline | Canonical/extracted list shaping | Extend instead of creating parallel serializer logic |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Dedicated curation layer | Mutate extracted `NarrativeRecord` rows in place | Simpler short-term, but destroys provenance and makes reruns/manual edits fragile |
| Relationship correction in scoped record attributes | Introduce full graph/edge editor now | More flexible, but violates Phase 4 scope and pulls Phase 6 complexity forward |
| Overview-adjacent workspace | Separate curation app/page tree | Cleaner visual separation, but breaks the existing reopen-to-overview behavior and adds avoidable navigation overhead |

**Installation:**
```bash
# No new stack is required for planning.
# Execution will likely continue using:
# - services/api/.venv/bin/python -m pytest ...
# - pnpm --filter @storyteller/web test
```
</standard_stack>

<architecture_patterns>
## Architecture Patterns

### Recommended Project Structure
```
services/api/app/
├── api/projects.py                 # curation read/write routes
├── db/models.py                    # curated record + lineage tables
├── repositories/project_curation.py# canonical override and merge helpers
├── services/project_curation.py    # request orchestration + serializer shaping
└── schemas/projects.py             # curation request/response models

apps/web/src/
├── components/project/             # curation panels, editors, dialogs
├── lib/api/contracts.ts            # curation payload types
├── lib/api/projects.ts             # curation fetch/mutation helpers
└── lib/autosave/                   # reused debounced-save pattern
```

### Pattern 1: Canonical Override Layer
**What:** Preserve extracted records as immutable evidence-bearing artifacts while storing user-approved canonical data in a separate persistent layer.
**When to use:** Whenever humans are correcting model output and later reruns or audits still need to reference the original extraction.
**Why it fits here:** Phase 3 already established extracted records as reviewable artifacts. Phase 4 needs trusted user corrections without losing the extraction baseline.

### Pattern 2: Thin API routes, richer service/repository helpers
**What:** Keep FastAPI handlers narrow and push mutation logic into service/repository helpers.
**When to use:** Multi-step curation writes such as upsert-canonical, merge lineage, and relationship edits/removals.
**Why it fits here:** `projects.py` already serves as a thin API boundary and the repo already uses service/repository separation.

### Pattern 3: List surface + detail editor
**What:** Show a curated record list for fast scanning and selection, with a detail pane or detail section for form editing plus evidence.
**When to use:** Users need to triage many extracted items but edit one at a time with source visibility.
**Why it fits here:** It preserves the current overview shell, supports both characters and events, and keeps evidence near the edit context.

### Anti-Patterns to Avoid
- **Destructive overwrite of extracted records:** This erases provenance and makes debugging extraction quality impossible.
- **Relationship editor as graph-builder:** Phase 4 should only correct extracted relationship claims already attached to records.
- **UI-first planning without backend contract lock:** The web app will churn if list/detail payloads, canonical precedence, and merge lineage are not settled first.
</architecture_patterns>

<dont_hand_roll>
## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Debounced field persistence | A second custom autosave framework | Reuse `useProjectAutosave` patterns | The repo already solved the dirty/saving/saved lifecycle for project edits |
| Canonical record shaping in multiple places | Separate ad hoc serializers per endpoint | Shared curation serializer helpers in API services | Consistent camelCase payloads and canonical precedence matter |
| Merge audit/history | Implicit “delete loser and hope for the best” logic | Explicit lineage/status fields or merge metadata | Merge actions are destructive and must remain explainable |
| Relationship edit identity | Array-index-only updates with no stable relationship identity | Normalize relationship entries with explicit IDs in the curation payload | Index-only semantics become brittle after edits or merges |

**Key insight:** Phase 4 should reuse existing app shell and backend layering, but it should not fake canonical behavior by stuffing everything into brittle client-state-only transformations.
</dont_hand_roll>

<common_pitfalls>
## Common Pitfalls

### Pitfall 1: Manual edits get overwritten by later extraction
**What goes wrong:** A rerun produces new extracted records and the read path silently promotes them above human corrections.
**Why it happens:** The system has only one “current” record concept and no canonical override layer.
**How to avoid:** Make canonical curated data its own trusted read path with explicit precedence over raw extracted output.
**Warning signs:** Planning language says “update the active revision record directly” without describing canonical/extracted separation.

### Pitfall 2: Merge semantics lose auditability
**What goes wrong:** Duplicate character merges remove the loser record with no lineage, making later review impossible.
**Why it happens:** Merge is modeled as a delete instead of a lineage-preserving state transition.
**How to avoid:** Preserve `merged_into` or equivalent lineage metadata and keep source references explainable.
**Warning signs:** API contract describes merge as “delete duplicate” with no record of the original source IDs.

### Pitfall 3: Relationship correction scope expands into Phase 6
**What goes wrong:** The plan balloons into full relationship management, graph navigation, or arbitrary edge creation.
**Why it happens:** Relationship editing sounds simple until the implementation starts designing a graph editor.
**How to avoid:** Limit Phase 4 relationship correction to editing/removing extracted relationship entries already attached to curation records.
**Warning signs:** Proposed UI includes freeform link creation, node canvas work, or broad traversal flows.

### Pitfall 4: Evidence becomes detached from edits
**What goes wrong:** Users edit records from a form that no longer shows the passage that motivated the extracted claim.
**Why it happens:** The payload contract optimizes for CRUD fields and drops supporting evidence from the detail view.
**How to avoid:** Make evidence part of the detail payload from the start and keep it adjacent to the edit form in the UI.
**Warning signs:** The API contracts only expose `evidenceCount` for detail views and not the actual spans.
</common_pitfalls>

<code_examples>
## Code Examples

### Existing low-risk autosave pattern
```typescript
// Source: apps/web/src/lib/autosave/use-project-autosave.ts
const [status, setStatus] = useState<AutosaveStatus>("idle");

const timeoutId = window.setTimeout(() => {
  void persistChanges(description, storyText);
}, 700);
```

### Existing active-revision record shaping pattern
```python
# Source: services/api/app/services/project_records.py
return NarrativeRecordListItemResponse(
    recordType=record_type,
    canonicalName=canonical_name,
    summary=summary,
    attributes=attributes,
    evidenceCount=evidence_count,
)
```

### Existing project-shell integration point
```tsx
// Source: apps/web/src/components/project/project-overview.tsx
return (
  <div className="page">
    <section className="panel stack">
      <span className="pill">Default overview</span>
```
</code_examples>

<sota_updates>
## State of the Art (Repo-Current)

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Project creation returned a simple create response | Project creation now returns project overview plus processing status | Phase 2 | Phase 4 can extend the overview workspace rather than inventing a separate ingest/review surface |
| Extraction was a stub | Provider-backed extraction now persists reviewable records with evidence counts | Phase 3 | Manual curation can build on live narrative data instead of placeholders |
| Read APIs returned only project metadata | Projects now expose active-revision characters, events, and locations/organizations | Phase 3 | Phase 4 can add curation routes incrementally instead of replacing the whole API |

**New patterns to consider:**
- Canonical override serializers that fall back to extracted records when no curated version exists
- Stable relationship entry IDs inside record attributes to support safe edit/remove semantics
- Playwright-driven curation happy-path tests once backend mutation APIs are stable

**Deprecated/outdated for this phase:**
- Treating `project-overview.tsx` as “ingestion only” — it is now the natural host surface for curation
- Assuming extracted `NarrativeRecord` rows are the final trusted shape — Phase 4 explicitly changes that
</sota_updates>

<open_questions>
## Open Questions

1. **Should canonical curation live in new tables or as extended `NarrativeRecord` states?**
   - What we know: raw extraction must remain inspectable and corrected data must become authoritative.
   - What's unclear: which schema yields the best long-term fit with minimal migration pain.
   - Recommendation: planner should choose one explicit model and keep the read path single-sourced through shared serializers.

2. **How much relationship normalization is needed for Phase 4?**
   - What we know: Phase 4 only needs edit/remove on extracted relationship claims, not full graph editing.
   - What's unclear: whether extracted relationship stubs need explicit IDs on disk or only in API payload normalization.
   - Recommendation: pick the simplest stable-ID approach that supports safe edits and merges without introducing a standalone relationship graph model.

3. **When should Playwright coverage land relative to backend APIs?**
   - What we know: Playwright is available, but no current curation flows exist.
   - What's unclear: whether to introduce browser tests in the same plan as the workspace or in a final execution wave.
   - Recommendation: include at least one browser happy-path in the UI plan if fixtures remain manageable; otherwise keep backend contract tests authoritative and add manual verification steps.
</open_questions>

<sources>
## Sources

### Primary (HIGH confidence)
- `.planning/phases/04-manual-curation/04-CONTEXT.md` — locked user/product decisions for Phase 4
- `.planning/ROADMAP.md` — phase goal, requirements, and success criteria
- `services/api/app/db/models.py` — current persistence model and provenance structures
- `services/api/app/api/projects.py` — existing project route patterns and read endpoints
- `services/api/app/services/project_records.py` — current active-revision serializer pattern
- `apps/web/src/components/project/project-overview.tsx` — current overview shell for curation integration
- `apps/web/src/lib/autosave/use-project-autosave.ts` — existing autosave pattern to preserve

### Secondary (MEDIUM confidence)
- `services/api/tests/api/test_project_record_lists.py` — current expectations for record list payloads
- `services/api/tests/api/test_processing_reruns.py` — existing rerun-safety invariants Phase 4 must preserve
- `apps/web/src/components/project/project-create-form.tsx` — current web interaction style and form patterns

### Tertiary (LOW confidence - needs validation)
- No external web research was used in this run; remaining uncertainty is about the best local schema shape for canonical curation.
</sources>

<metadata>
## Metadata

**Research scope:**
- Core technology: FastAPI + SQLAlchemy curation persistence, Next.js overview workspace
- Ecosystem: existing repo stack only
- Patterns: canonical override layer, thin-route service orchestration, list/detail editing
- Pitfalls: rerun overwrite risk, merge lineage loss, scope creep into graph editing

**Confidence breakdown:**
- Standard stack: HIGH - all recommendations stay inside existing repo choices
- Architecture: MEDIUM - the exact curation schema still needs one explicit planning decision
- Pitfalls: HIGH - they follow directly from current extraction/revision constraints
- Code examples: HIGH - all examples are from the live repo

**Research date:** 2026-04-11
**Valid until:** 2026-05-11
</metadata>

---
