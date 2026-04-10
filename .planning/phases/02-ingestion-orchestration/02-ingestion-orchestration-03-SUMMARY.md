---
phase: 02-ingestion-orchestration
plan: 03
subsystem: api-web
tags: [nextjs, fastapi, polling, rerun, playwright]
requires:
  - phase: 02-ingestion-orchestration
    provides: normalization pipeline and lifecycle worker
provides:
  - project creation responses that include overview plus processing status
  - polling-based processing UI on the existing overview route
  - rerun controls that reuse the same project identity
affects: [phase-03-reviewable-extraction, overview-contracts, local-dev]
tech-stack:
  added: []
  patterns: [project-centered status API, polling UI, same-route rerun]
key-files:
  created:
    - apps/web/tests/e2e/project-processing-status.spec.ts
    - apps/web/tests/e2e/project-rerun.spec.ts
  modified:
    - services/api/app/api/projects.py
    - services/api/app/schemas/projects.py
    - services/api/app/services/ingestion_status.py
    - services/api/app/services/project_overview.py
    - apps/web/src/lib/api/contracts.ts
    - apps/web/src/lib/api/projects.ts
    - apps/web/src/components/project/project-overview.tsx
    - apps/web/tests/e2e/project-create.spec.ts
    - apps/web/tests/e2e/project-reopen.spec.ts
    - apps/web/playwright.config.ts
    - services/api/alembic.ini
key-decisions:
  - "Project creation stays on the canonical project API and now returns overview data with embedded processing status instead of redirecting through a second ingestion surface."
  - "The overview page polls until terminal run stages and keeps reruns on the existing project route."
  - "Compose-aligned local defaults now point web, Playwright, and Alembic at the active `3001/8001/5433` dev ports."
requirements-completed: [INGEST-02, INGEST-03, INGEST-04]
completed: 2026-04-10
---

# Phase 02 Plan 03 Summary

Finished the user-visible Phase 2 flow. Creating a project now lands on the normal overview route with current processing status attached, the overview polls for stage changes, and reruns enqueue against the same project without creating duplicates.

Verification:
- `pnpm --filter @storyteller/web exec tsc --noEmit`
- `pnpm --filter @storyteller/web exec playwright test tests/e2e/project-processing-status.spec.ts tests/e2e/project-rerun.spec.ts tests/e2e/project-create.spec.ts tests/e2e/project-reopen.spec.ts`

Notes:
- Existing create/reopen Playwright specs were updated to assert stable Phase 2 behavior instead of timing-sensitive revision numbers.
- Local dev defaults are now aligned to the compose stack only.
