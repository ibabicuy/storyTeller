---
phase: 09-story-indexing-with-llamaindex
plan: 01
subsystem: backend-infra
tags: [llamaindex, pgvector, embeddings, alembic, docker, ollama]
dependency_graph:
  requires: []
  provides:
    - llama-index-core package dependency
    - EmbeddingConfig + EmbeddingProvider layer (services/api/app/services/indexing/)
    - Alembic migration 0002_story_indexing (pgvector extension + ProcessingRun constraint + embedding columns)
    - pgvector/pgvector:pg18 postgres image
    - Ollama docker-compose service with model-pull sidecar
  affects:
    - services/api/pyproject.toml
    - services/api/app/services/indexing/
    - services/api/alembic/versions/0002_story_indexing.py
    - services/api/app/db/models.py
    - docker-compose.yml
tech_stack:
  added:
    - llama-index-core>=0.14,<0.15
    - llama-index-embeddings-ollama>=0.9,<1.0
    - llama-index-embeddings-openai>=0.6,<0.7
    - llama-index-vector-stores-postgres>=0.8,<0.9
    - pgvector>=0.4,<0.5
    - pgvector/pgvector:pg18 (postgres image)
    - ollama/ollama:latest (docker service)
  patterns:
    - EmbeddingConfig mirrors ExtractionConfig pydantic pattern with provider safety guard
    - get_embedding_provider() factory mirrors get_extraction_provider()
    - Alembic migration with pgvector CREATE EXTENSION IF NOT EXISTS vector
key_files:
  created:
    - services/api/app/services/indexing/__init__.py
    - services/api/app/services/indexing/config.py
    - services/api/app/services/indexing/base.py
    - services/api/app/services/indexing/ollama_provider.py
    - services/api/app/services/indexing/openai_provider.py
    - services/api/alembic/versions/0002_story_indexing.py
  modified:
    - services/api/pyproject.toml
    - services/api/app/db/models.py
    - docker-compose.yml
decisions:
  - EmbeddingConfig defaults to ollama provider at http://ollama:11434 (docker-compose service name)
  - OpenAI dimensions auto-corrected from 768 to 1536 when provider=openai
  - Migration not applied until Plan 09-04 blocking validation gate
  - ollama-models volume persists models across restarts (T-09-01-03 mitigation)
  - OPENAI_API_KEY not hardcoded in docker-compose.yml (T-09-01-01 compliance)
metrics:
  duration: "~15 minutes"
  completed: "2026-04-20T16:32:35Z"
  tasks_completed: 4
  files_created: 6
  files_modified: 3
---

# Phase 9 Plan 01: LlamaIndex Foundation — Packages, Config, Migration, Docker Summary

**One-liner:** LlamaIndex + pgvector foundation with EmbeddingConfig/Provider layer mirroring ExtractionConfig pattern, Alembic migration for pgvector extension and new schema columns, and docker-compose Ollama service.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Add LlamaIndex + pgvector dependencies | 62fb033 | services/api/pyproject.toml |
| 2 | Create EmbeddingConfig + EmbeddingProvider layer | 56895ae | services/api/app/services/indexing/ (5 files) |
| 3 | Write Alembic migration 0002_story_indexing | 352f55a | alembic/versions/0002_story_indexing.py, app/db/models.py |
| 4 | Update docker-compose.yml | 1680201 | docker-compose.yml |

## What Was Built

### Task 1: pyproject.toml — 5 New Dependencies
Added alphabetically-ordered dependencies for LlamaIndex embedding and vector store packages plus pgvector client:
- `llama-index-core>=0.14,<0.15`
- `llama-index-embeddings-ollama>=0.9,<1.0`
- `llama-index-embeddings-openai>=0.6,<0.7`
- `llama-index-vector-stores-postgres>=0.8,<0.9`
- `pgvector>=0.4,<0.5`

### Task 2: EmbeddingConfig + EmbeddingProvider Layer
Created `services/api/app/services/indexing/` mirroring the extraction service pattern:

- **config.py**: `EmbeddingConfig` (pydantic BaseModel) with defaults provider=ollama, model=nomic-embed-text, base_url=http://ollama:11434, dimensions=768, chunk_size=512, chunk_overlap=64. Provider safety guard raises ValueError for openai without `allow_paid_provider=True`. Auto-corrects dimensions to 1536 for OpenAI. `load_embedding_config()` reads 5 env vars.
- **base.py**: `EmbeddingProvider` Protocol (provider_name property), `EmbeddingError`, `get_embedding_provider()` factory supporting ollama/openai, raises EmbeddingError for unknown providers.
- **ollama_provider.py**: `OllamaEmbeddingProvider` with `get_llama_embed_model()` returning LlamaIndex `OllamaEmbedding`.
- **openai_provider.py**: `OpenAIEmbeddingProvider` requiring `OPENAI_API_KEY` env var, raising `EmbeddingError` if absent.

### Task 3: Alembic Migration 0002_story_indexing
Created `services/api/alembic/versions/0002_story_indexing.py`:
- `CREATE EXTENSION IF NOT EXISTS vector` (enables pgvector)
- DROP + ADD `ck_processing_run_stage` constraint to include `'indexing'` stage
- `ADD COLUMN embedding_provider VARCHAR nullable` on project_revision
- `ADD COLUMN embedding_dimensions INTEGER nullable` on project_revision
- Full downgrade path

Updated `services/api/app/db/models.py`:
- ProcessingRun CHECK constraint now includes `'indexing'` stage
- ProjectRevision ORM model: `embedding_provider: Mapped[str | None]` and `embedding_dimensions: Mapped[int | None]`

### Task 4: docker-compose.yml Updates
- Postgres image swapped: `postgres:18` → `pgvector/pgvector:pg18`
- Added `ollama` service (ollama/ollama:latest, port 11434, healthcheck with curl)
- Added `ollama-pull` sidecar (runs once, depends on ollama healthy, pulls nomic-embed-text and qwen2.5:32b)
- API service: added `STORYTELLER_EXTRACTION_BASE_URL` and `STORYTELLER_EMBEDDING_BASE_URL` env vars; added `ollama: service_healthy` dependency
- Added `ollama-models` named volume for model persistence

## Deviations from Plan

None — plan executed exactly as written.

## Known Stubs

None — no stub values that flow to UI or block plan goals. Migration columns are nullable by design (set after indexing succeeds).

## Threat Flags

None — no new security surface beyond what was planned. T-09-01-01 compliance confirmed: OPENAI_API_KEY is NOT in docker-compose.yml.

## Self-Check: PASSED

Files verified to exist:
- services/api/app/services/indexing/__init__.py — FOUND
- services/api/app/services/indexing/config.py — FOUND
- services/api/app/services/indexing/base.py — FOUND
- services/api/app/services/indexing/ollama_provider.py — FOUND
- services/api/app/services/indexing/openai_provider.py — FOUND
- services/api/alembic/versions/0002_story_indexing.py — FOUND
- services/api/pyproject.toml (modified) — FOUND
- services/api/app/db/models.py (modified) — FOUND
- docker-compose.yml (modified) — FOUND

Commits verified:
- 62fb033 (Task 1: pyproject.toml)
- 56895ae (Task 2: indexing service layer)
- 352f55a (Task 3: migration + ORM)
- 1680201 (Task 4: docker-compose.yml)
