---
phase: 02-ingestion-orchestration
plan: 02
subsystem: api
tags: [fastapi, normalization, worker, postgres, lifecycle]
requires:
  - phase: 02-ingestion-orchestration
    provides: durable processing_run persistence, status contracts, and rerun-safe activation
provides:
  - one normalization pipeline for pasted text, TXT, PDF, DOCX, and EPUB inputs
  - in-process worker loop tied to FastAPI lifespan
  - dev compose schema auto-recovery for incompatible local Postgres volumes
affects: [phase-02-plan-03, project-overview-polling, rerun-flow]
tech-stack:
  added: []
  patterns: [adapter-based normalization, lifespan worker, safe failure summaries]
key-files:
  created:
    - services/api/app/services/normalization/base.py
    - services/api/app/services/normalization/text_adapter.py
    - services/api/app/services/normalization/docling_adapter.py
    - services/api/app/services/normalization/epub_adapter.py
    - services/api/app/services/ingestion_pipeline.py
    - services/api/app/workers/ingestion_loop.py
    - services/api/tests/services/test_ingestion_pipeline.py
  modified:
    - services/api/app/db/session.py
    - services/api/app/main.py
    - docker-compose.yml
key-decisions:
  - "Phase 2 keeps one backend normalization entrypoint, with explicit adapters behind it for text, DOCX/PDF, and EPUB."
  - "The in-process worker is lifecycle-managed and disabled under pytest so queue behavior stays deterministic in API tests."
  - "The compose API service now auto-resets an incompatible dev schema instead of crashing on stale local Postgres volumes."
requirements-completed: [INGEST-02, INGEST-03, INGEST-04]
completed: 2026-04-10
---

# Phase 02 Plan 02 Summary

Implemented the actual execution path behind queued ingestion. Supported source formats now route through one normalization pipeline, queued runs can be claimed and executed by a FastAPI lifespan worker, and malformed inputs fail with short safe summaries.

Verification:
- `services/api/.venv/bin/python -m pytest services/api/tests/services/test_ingestion_pipeline.py services/api/tests/api/test_ingestion_submission.py services/api/tests/api/test_processing_status.py services/api/tests/api/test_processing_reruns.py services/api/tests/api/test_projects.py services/api/tests/api/test_project_reopen.py -q`

Notes:
- The compose stack uses `STORYTELLER_DEV_AUTO_RESET_SCHEMA=1` to recover from incompatible local Postgres schema leftovers during active development.
- The worker only auto-starts outside pytest so backend tests keep stable queued-state assertions.
