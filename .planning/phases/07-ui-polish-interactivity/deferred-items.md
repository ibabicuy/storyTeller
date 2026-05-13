# Phase 07 — Deferred Items

Out-of-scope items discovered during execution. Tracked but NOT fixed by the discovering plan (per gsd-execute scope boundary).

## Missing `GET /api/projects` list endpoint (blocks resolver fallback)

- **Discovered during:** 07-01 Task 5 (seed-project resolver)
- **File:** `services/api/app/api/projects.py`
- **Issue:** The plan's `resolveSeedProjectId` spec (07-01-PLAN.md Task 5) calls `GET {API_BASE_URL}/projects` to discover the seeded demo project's id, but the backend only exposes `GET /api/projects/{project_id}` (single fetch) and `POST /api/projects` (create). There is no list endpoint, so the fetch fallback path in `tests/phase7/setup.ts:resolveSeedProjectId` will fail with 404/405 when invoked without `SEED_PROJECT_ID` env var.
- **Current workaround (Wave 0):** Wave 0 smoke tests (`tokens.spec.ts`, `reduced-motion.spec.ts`, `cohesion.spec.ts`, `motion.spec.ts`) do not navigate to project pages, so they never invoke the resolver. The resolver is shipped per-contract for Slices 3-6 consumption.
- **Required by:** Slice 3 (Plan 07-03) onward — tests targeting `/projects/${id}/exploration`, `/projects/${id}/curation`, etc. MUST either set `SEED_PROJECT_ID` env var explicitly OR the backend MUST add `@router.get("", response_model=list[ProjectOverviewResponse])` returning all projects as a list.
- **Correction in 07-01 setup.ts:** Changed the fetch URL from `/projects` to `/api/projects` to match the actual router prefix, so once the list endpoint is added the resolver works without further changes.
- **Scope:** Deferred to either Plan 07-03 (first consumer) or a small backend-only follow-up. Out of scope for Plan 07-01 foundations.

## Pre-existing tsc error in tests/project-curation.spec.ts

- **Discovered during:** 07-01 Task 2 (`npx tsc --noEmit`)
- **File:** `apps/web/tests/project-curation.spec.ts:131`
- **Error:** `TS2322: Type 'Record<string, unknown> | { aliases: string[]; relationships: ... }' is not assignable to type '{ aliases: string[]; relationships: ... }'.`
- **Baseline:** Pre-existing as of base commit `1ada738` — introduced in `9df10ab feat(04-04): add curation workspace UI`. Not caused by Phase 7 changes.
- **Scope:** Out of scope for Plan 07-01 (motion/Tailwind/shadcn foundations). Curation tests are owned by Plan 07-05 (curation workspace migration). Either Plan 07-05 or Plan 07-06 (consistency sweep) should narrow the route handler payload type or add a type narrowing branch.
