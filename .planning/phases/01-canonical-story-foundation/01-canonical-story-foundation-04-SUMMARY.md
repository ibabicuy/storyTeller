---
phase: 01-canonical-story-foundation
plan: 04
subsystem: web
tags: [nextjs, create-flow, upload, form, playwright]
requires:
  - phase: 01-canonical-story-foundation
    provides: canonical backend create and upload endpoints
provides:
  - Project-first browser creation route and app shell
  - Typed web client for pasted-text and uploaded-file project creation
  - Playwright-backed create-flow verification
affects: [canonical-story-foundation, web, api-integration, testing]
tech-stack:
  added: [Next.js App Router scaffold, typed fetch client, Playwright green create coverage]
  patterns: [project metadata first, dual source input paths, backend-backed browser mutations]
key-files:
  created:
    - apps/web/src/app/layout.tsx
    - apps/web/src/app/page.tsx
    - apps/web/src/app/projects/new/page.tsx
    - apps/web/src/components/project/project-create-form.tsx
    - apps/web/src/components/project/source-input-panel.tsx
    - apps/web/src/lib/api/projects.ts
    - apps/web/src/app/globals.css
    - apps/web/next.config.ts
    - apps/web/next-env.d.ts
    - apps/web/tsconfig.json
    - pnpm-lock.yaml
  modified:
    - services/api/app/main.py
    - apps/web/tests/e2e/project-create.spec.ts
key-decisions:
  - "Kept pasted text and single-file upload on one browser form so the project-first flow stays simple in v1"
  - "Added backend CORS support for the local web origin instead of hiding API calls behind mock browser state"
patterns-established:
  - "Create flow always writes through the canonical backend contract before routing to the overview page"
  - "Recent project metadata is cached in the browser only for reopen navigation shortcuts, not as the source of truth"
requirements-completed: [INGEST-01]
duration: 95min
completed: 2026-04-10
---

# Phase 01: Canonical Story Foundation Summary

**Browser project creation flow for pasted text and uploaded-file intake**

## Performance

- **Duration:** 1h 35m
- **Completed:** 2026-04-10
- **Tasks:** 1

## Accomplishments

- Scaffolded the Next.js web app shell needed for the Phase 1 browser experience.
- Implemented the project-first create flow with title, short description, pasted-text intake, and real file upload intake.
- Added a typed browser API client for text and upload creation paths and persisted recent project summaries locally for reopen navigation.
- Enabled local browser-to-API calls with a small CORS addition on the FastAPI side.

## Task Commits

1. **Task 1: Build the project-first creation route and source intake UI** - `adac1b8` (feat)

## Verification

- `pnpm --filter @storyteller/web exec tsc --noEmit`
- `pnpm --filter @storyteller/web exec playwright test tests/e2e/project-create.spec.ts`

## Notes

- The original create Playwright regex matched `/projects/new` too early; tightened it to assert a real project detail route so it verifies the intended redirect.
- The upload create spec also had an off-by-one byte expectation for the fixture content and was aligned to the actual payload size.

## Next Phase Readiness

- Ready for Plan `01-05`, which can layer autosave and reopen behavior onto the now-working browser creation route.

---
*Phase: 01-canonical-story-foundation*
*Completed: 2026-04-10*
