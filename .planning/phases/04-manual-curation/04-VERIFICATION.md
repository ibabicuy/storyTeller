---
phase: "04"
name: "manual-curation"
created: 2026-04-11
status: passed
---

# Phase 4: manual-curation — Verification

## Goal-Backward Verification

**Phase Goal:** Let users correct extracted records inside the project experience, preserve those corrections as canonical state, and perform destructive cleanup actions safely.

## Checks

| # | Requirement | Status | Evidence |
|---|------------|--------|----------|
| 1 | CURATE-01: User can edit an extracted character record to correct mistakes. | Passed | `04-manual-curation-02-SUMMARY.md` added character update mutations and `04-manual-curation-04-SUMMARY.md` shipped the browser editor with autosave-backed character detail editing. |
| 2 | CURATE-02: User can edit an extracted event record to correct mistakes. | Passed | `04-manual-curation-02-SUMMARY.md` added event update mutations and `apps/web/src/components/project/project-curation-detail.tsx` uses the same canonical editor path for event records. |
| 3 | CURATE-03: User can merge duplicate extracted characters into one canonical character record. | Passed | `04-manual-curation-03-SUMMARY.md` added merge lineage behavior, and `apps/web/src/components/project/project-merge-dialog.tsx` plus `apps/web/tests/project-curation.spec.ts` verify explicit merge confirmation from the UI. |
| 4 | CURATE-04: User can edit or remove an incorrect extracted relationship. | Passed | `04-manual-curation-03-SUMMARY.md` added stable-ID relationship mutation routes, and `apps/web/src/components/project/project-curation-detail.tsx` exposes relationship edits with explicit removal confirmation. |
| 5 | CURATE-05: Manual corrections remain available when the project is reopened. | Passed | `04-manual-curation-01-SUMMARY.md` established curated-record persistence separate from extraction baselines, and the curation list/detail reads always prefer canonical overlays when reopening project overview state. |
| 6 | Phase integration remains green across backend and browser curation flows. | Passed | `cd services/api && .venv/bin/python -m pytest tests/api/test_project_curation_lists.py tests/repositories/test_project_curation.py tests/api/test_project_curation_mutations.py tests/services/test_project_curation.py tests/api/test_project_curation_merge.py tests/api/test_project_curation_relationships.py -q` → `13 passed`; `PATH=/opt/homebrew/bin:$PATH /opt/homebrew/bin/pnpm --filter @storyteller/web build` passed; `PATH=/opt/homebrew/bin:$PATH /opt/homebrew/bin/pnpm --filter @storyteller/web exec playwright test tests/project-curation.spec.ts` → `1 passed`. |

## Result

Phase 04 passed verification. The product now supports evidence-first manual correction of characters and events, safe duplicate merge and relationship cleanup flows, and persistent canonical curation state inside the existing project overview.
