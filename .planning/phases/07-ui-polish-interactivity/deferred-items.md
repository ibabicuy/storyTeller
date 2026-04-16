# Phase 07 — Deferred Items

Out-of-scope items discovered during execution. Tracked but NOT fixed by the discovering plan (per gsd-execute scope boundary).

## Pre-existing tsc error in tests/project-curation.spec.ts

- **Discovered during:** 07-01 Task 2 (`npx tsc --noEmit`)
- **File:** `apps/web/tests/project-curation.spec.ts:131`
- **Error:** `TS2322: Type 'Record<string, unknown> | { aliases: string[]; relationships: ... }' is not assignable to type '{ aliases: string[]; relationships: ... }'.`
- **Baseline:** Pre-existing as of base commit `1ada738` — introduced in `9df10ab feat(04-04): add curation workspace UI`. Not caused by Phase 7 changes.
- **Scope:** Out of scope for Plan 07-01 (motion/Tailwind/shadcn foundations). Curation tests are owned by Plan 07-05 (curation workspace migration). Either Plan 07-05 or Plan 07-06 (consistency sweep) should narrow the route handler payload type or add a type narrowing branch.
