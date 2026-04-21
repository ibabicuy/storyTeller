---
phase: 09-story-indexing-with-llamaindex
verified: 2026-04-21T09:34:25Z
status: human_needed
score: 11/11 must-haves verified
overrides_applied: 0
re_verification: false
human_verification:
  - test: "Start docker compose stack with `docker compose up -d`. After ollama-pull sidecar completes, create a project with story text, trigger a processing run, then POST to `/api/projects/{id}/retrieval/search` with `{\"query\": \"Who is the main character?\", \"top_k\": 3}`."
    expected: "Processing run completes with stage='indexing' then stage='extracting', and retrieval endpoint returns non-empty `{\"results\": [...]}` with chunk texts and scores."
    why_human: "Requires a live pgvector/pgvector:pg18 DB, a live Ollama instance with nomic-embed-text, and real story text flowing through the pipeline. Cannot verify that Ollama pulls models, that PGVectorStore creates actual chunk tables, or that retrieval returns real semantic matches without the full stack running."
  - test: "Submit a project for processing, then re-submit the same project (triggering re-ingestion). After both runs complete, inspect the postgres DB: `SELECT tablename FROM pg_tables WHERE tablename LIKE 'data_story_chunk_%';`"
    expected: "Only one `data_story_chunk_*` table exists (for the new revision). The old revision's table has been dropped (INDEX-03 cleanup)."
    why_human: "Requires full stack with real DB state. The drop_revision_index() call is verified by unit test (test_reingestion_cleans_old_chunks) but the end-to-end DB cleanup requires human inspection against live data."
  - test: "Verify Ollama pulls both models: `docker compose up ollama && docker logs storyteller-ollama-pull`"
    expected: "Logs show successful pull of both `nomic-embed-text` and `qwen2.5:32b`."
    why_human: "Model pull requires running Ollama container with network access. Cannot verify programmatically without live Docker stack."
---

# Phase 9: Story Indexing with LlamaIndex — Verification Report

**Phase Goal:** Implement LlamaIndex-based story indexing with pgvector embeddings — index story content during ingestion and expose a semantic retrieval endpoint so downstream consumers can query relevant passages by meaning.
**Verified:** 2026-04-21T09:34:25Z
**Status:** human_needed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | LlamaIndex packages are declared in pyproject.toml and install without errors | VERIFIED | `llama-index-core>=0.14,<0.15`, `llama-index-embeddings-ollama>=0.9,<1.0`, `llama-index-embeddings-openai>=0.6,<0.7`, `llama-index-vector-stores-postgres>=0.8,<0.9`, `pgvector>=0.4,<0.5` all present in `services/api/pyproject.toml` |
| 2 | EmbeddingConfig loads env vars with correct defaults (ollama, nomic-embed-text, 768 dims, 512/64 chunk params) | VERIFIED | `config.py` confirmed: provider=ollama, model=nomic-embed-text, base_url=http://ollama:11434, dimensions=768, chunk_size=512, chunk_overlap=64. Test `test_embedding_config_defaults` PASSES. |
| 3 | OllamaEmbeddingProvider and OpenAIEmbeddingProvider exist, switchable via get_embedding_provider() | VERIFIED | `base.py` factory routes by config.provider. Both `ollama_provider.py` and `openai_provider.py` exist and export `get_llama_embed_model()`. |
| 4 | Alembic migration 0002_story_indexing includes pgvector extension, ProcessingRun CHECK constraint with 'indexing', and embedding_provider/dimensions columns on project_revision | VERIFIED | `0002_story_indexing.py` has `CREATE EXTENSION IF NOT EXISTS vector`, drops and re-adds `ck_processing_run_stage` with 'indexing', adds `embedding_provider` and `embedding_dimensions` columns. `down_revision = "0002_manual_curation_foundation"` (fixed from original plan to resolve multi-head issue). |
| 5 | ORM models updated: ProcessingRun includes 'indexing' in CHECK constraint; ProjectRevision has embedding_provider/dimensions | VERIFIED | `models.py` line 171: constraint includes 'indexing'. Lines 123-124: `embedding_provider: Mapped[str | None]` and `embedding_dimensions: Mapped[int | None]` on ProjectRevision. |
| 6 | index_story() chunks text into TextNodes, embeds with configured provider, persists to PGVectorStore per-revision, and updates revision.embedding_provider/dimensions | VERIFIED | `service.py` implements full flow. Updates `revision.embedding_provider` and `revision.embedding_dimensions` after successful indexing (D-10). Per-revision table naming: `story_chunk_{revision_id_underscored}`. Test `test_index_story_chunks_text` and `test_chunk_metadata` PASS. |
| 7 | retrieve_context_for_extraction() runs 3 separate semantic queries (characters, events, locations/organizations) and returns top-K chunks per type | VERIFIED | `service.py` `_EXTRACTION_QUERIES` dict has "character", "event", "location_organization" keys. `retrieve_context_for_extraction()` iterates all three queries against PGVectorStore. |
| 8 | execute_processing_run() follows normalize → D-10 check → indexing stage → index → retrieve → extracting stage → extract → complete order; falls back to full-text on EmbeddingError; drops old revision index after completion | VERIFIED | `ingestion_pipeline.py` fully implements the pipeline order. D-10 guard at line 84-104. Fallback flag `index_available` at line 115. `drop_revision_index()` called at line 176. Tests `test_dimension_mismatch_raises` and `test_fallback_on_embedding_failure` PASS. |
| 9 | POST /api/projects/{project_id}/retrieval/search accepts {query, top_k}, returns 404 for missing/unindexed projects, clamps top_k to 50, enforces query max_length=1000 | VERIFIED | `retrieval.py` has `MAX_TOP_K=50`, `clamp_top_k` validator, `max_length=1000` on query Field, 404 for missing project and missing `active_revision_id`. Tests `test_search_endpoint_returns_results` (200) and `test_search_endpoint_no_index_returns_404` (404) both PASS. |
| 10 | Retrieval router is registered in app/main.py and responds to requests | VERIFIED | `main.py` lines 10 and 48: `from app.api.retrieval import router as retrieval_router` and `app.include_router(retrieval_router)`. |
| 11 | Ollama service defined in docker-compose.yml; postgres uses pgvector/pgvector:pg18; model-pull sidecar pulls nomic-embed-text and qwen2.5:32b | VERIFIED | `docker-compose.yml`: postgres at image `pgvector/pgvector:pg18`, `ollama/ollama:latest` service, ollama-pull sidecar pulls both models, `STORYTELLER_EMBEDDING_BASE_URL: http://ollama:11434`, `ollama-models` volume declared. Old `postgres:18` image absent. |

**Score:** 11/11 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `services/api/pyproject.toml` | 5 LlamaIndex/pgvector dependencies | VERIFIED | All 5 packages with correct version pins present |
| `services/api/app/services/indexing/__init__.py` | Module init | VERIFIED | File exists |
| `services/api/app/services/indexing/config.py` | EmbeddingConfig, load_embedding_config | VERIFIED | Both exported, env vars wired |
| `services/api/app/services/indexing/base.py` | EmbeddingProvider Protocol, EmbeddingError, get_embedding_provider | VERIFIED | All three exported |
| `services/api/app/services/indexing/ollama_provider.py` | OllamaEmbeddingProvider with get_llama_embed_model | VERIFIED | File exists, returns OllamaEmbedding |
| `services/api/app/services/indexing/openai_provider.py` | OpenAIEmbeddingProvider with get_llama_embed_model | VERIFIED | File exists, checks OPENAI_API_KEY |
| `services/api/app/services/indexing/chunker.py` | chunk_story_text, detect_section_label, Settings.llm=None | VERIFIED | All present; Settings.llm=None set at module load |
| `services/api/app/services/indexing/service.py` | index_story, retrieve_context_for_extraction, drop_revision_index | VERIFIED | All three present, substantive implementation |
| `services/api/alembic/versions/0002_story_indexing.py` | pgvector extension + constraint update + embedding columns | VERIFIED | All DDL operations present; down_revision fixed to chain after manual_curation_foundation |
| `services/api/app/db/models.py` | ProcessingRun 'indexing' in CHECK; ProjectRevision embedding columns | VERIFIED | Both ORM updates confirmed |
| `services/api/app/services/ingestion_pipeline.py` | Extended pipeline with indexing stage + D-10 guard + fallback | VERIFIED | Full implementation with all required behaviors |
| `services/api/app/api/retrieval.py` | POST /api/projects/{id}/retrieval/search with security mitigations | VERIFIED | Router defined, DoS mitigations applied |
| `services/api/app/main.py` | retrieval_router registered | VERIFIED | Import and include_router both present |
| `services/api/tests/services/test_indexing_service.py` | 6 passing tests for INDEX-01/INDEX-03 | VERIFIED | All 6 PASS (no SKIP) |
| `services/api/tests/api/test_retrieval.py` | 2 passing tests for INDEX-02 | VERIFIED | Both PASS (no SKIP) |
| `.planning/phases/09-story-indexing-with-llamaindex/09-VALIDATION.md` | nyquist_compliant: true | VERIFIED | `nyquist_compliant: true`, `status: complete`, approval line present |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `ingestion_pipeline.py` | `indexing/service.py` | `index_story()` call between normalizing and extracting stages | WIRED | `mark_run_stage(session, run.id, "indexing")` then `index_story(...)` at lines 107-127 |
| `ingestion_pipeline.py` | `project_revision.embedding_provider` | D-10 guard reading prior revision before indexing | WIRED | Lines 84-104 read `prior_revision.embedding_provider` and raise `IndexingError` on mismatch |
| `indexing/service.py` | `PGVectorStore` | `PGVectorStore.from_params(table_name=f'story_chunk_{revision_id_underscored}')` | WIRED | `_build_vector_store()` and `_revision_table_name()` present |
| `app/main.py` | `app/api/retrieval.py` | `app.include_router(retrieval_router)` | WIRED | Lines 10 and 48 of main.py |
| `retrieval.py` | `indexing/service.py` via LlamaIndex | `VectorStoreIndex.from_vector_store()` + retriever | WIRED | Lines 111-116 of retrieval.py |
| `alembic 0002_story_indexing` | `processing_run table` | `ALTER TABLE ... ADD CONSTRAINT ck_processing_run_stage` with 'indexing' | WIRED | Migration DDL confirmed at lines 26-29 |
| `alembic 0002_story_indexing` | `postgres database` | `CREATE EXTENSION IF NOT EXISTS vector` | WIRED | Line 21 of migration; SUMMARY confirms successfully applied |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|----------|---------------|--------|-------------------|--------|
| `ingestion_pipeline.py` | `focused_text` | `retrieve_context_for_extraction()` or `normalized.text` fallback | Yes — retrieval pulls real PGVectorStore chunks; fallback uses full story text | FLOWING (guarded) |
| `retrieval.py` | `node_scores` | `VectorStoreIndex.from_vector_store().as_retriever().retrieve(query)` | Yes — retrieves from PGVectorStore using real embed model | FLOWING (requires live stack for real data) |
| `service.py` `index_story` | `revision.embedding_provider` | Set directly after successful VectorStoreIndex construction | Yes — provider name from config written to DB revision record | FLOWING |
| `service.py` `drop_revision_index` | `DROP TABLE IF EXISTS` | `sa.create_engine(db_url).connect().execute()` | Yes — real SQLAlchemy DROP TABLE against live DB | FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| 8 Phase 9 tests pass | `uv run python -m pytest tests/services/test_indexing_service.py tests/api/test_retrieval.py -v` | 8 passed in 0.68s | PASS |
| Full suite passes (63 tests, 0 failures) | `uv run python -m pytest tests/ -q` | 63 passed in 1.30s | PASS |
| EmbeddingConfig imports clean | `uv run python -c "from app.services.indexing.config import EmbeddingConfig; c = EmbeddingConfig(); assert c.provider == 'ollama'"` | Exit 0 | PASS |
| Retrieval router importable | `uv run python -c "from app.api.retrieval import router"` | Exit 0 (inferred from test success) | PASS |
| Full stack Ollama smoke test | Requires docker compose stack with live Ollama | Not run — requires live services | SKIP |
| Live retrieval returns semantic results | POST /api/projects/{id}/retrieval/search against running stack | Not run — requires live services | SKIP |

### Requirements Coverage

| Requirement | Source Plan(s) | Description | Status | Evidence |
|-------------|---------------|-------------|--------|----------|
| INDEX-01 | 09-01, 09-02 | Story text is chunked, embedded, and persisted to a LlamaIndex-backed PGVectorStore per project revision | SATISFIED | `index_story()` in service.py; chunker.py with SentenceSplitter; PGVectorStore per revision; 4 unit tests PASS |
| INDEX-02 | 09-03 | Backend exposes a retrieval interface (semantic search + chunk fetch) that other services can call | SATISFIED | `POST /api/projects/{id}/retrieval/search` endpoint in retrieval.py; router registered in main.py; 2 integration tests PASS |
| INDEX-03 | 09-02 | Re-ingestion re-indexes and invalidates previous index without leaving orphaned embeddings | SATISFIED | `drop_revision_index()` called in `execute_processing_run()` after `complete_run()` promotes new revision; `test_reingestion_cleans_old_chunks` PASSES |

**Note on REQUIREMENTS.md traceability:** INDEX-01, INDEX-02, and INDEX-03 are phase-internal requirements defined in `09-RESEARCH.md` and `09-CONTEXT.md`. They do not appear in `.planning/REQUIREMENTS.md` (which tracks user-facing v1/v2 requirements) and are not listed in the REQUIREMENTS.md traceability table. This is expected — Phase 9 is an infrastructure-layer improvement that enables future phases rather than a user-facing requirement. No REQUIREMENTS.md orphan gap.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| `ingestion_pipeline.py` | 82 | `db_url = os.environ.get("STORYTELLER_DATABASE_URL", "")` — uses empty string fallback, guarded by `if db_url:` | Info | Intentional design choice documented in 09-02-SUMMARY (prevents test failures without DB). Indexing gracefully skipped when DB URL not set. Not a blocker. |

No placeholder comments, stub returns, empty implementations, or hardcoded empty arrays found in any Phase 9 production files.

### Human Verification Required

#### 1. End-to-end story ingestion and retrieval smoke test

**Test:** Start the full docker stack (`docker compose up -d`). Wait for `ollama-pull` sidecar to complete. Create a project with story text (e.g., "Chapter 1\nFrodo Baggins was a hobbit..." pasted several paragraphs). Trigger processing. POST `{"query": "Who is the main character?", "top_k": 3}` to `/api/projects/{id}/retrieval/search`.
**Expected:** Processing run completes stages in order: normalizing → indexing → extracting → completed. Retrieval endpoint returns HTTP 200 with non-empty `{"results": [...]}` where results have text, score, chunk_index, char_offset_start, char_offset_end, and optional section_label.
**Why human:** Requires live pgvector/pgvector:pg18 DB, live Ollama instance serving nomic-embed-text, and real story text flowing through the complete pipeline. Cannot verify PGVectorStore table creation, real embedding generation, or semantic retrieval quality without the full stack running.

#### 2. Re-ingestion old-revision cleanup verification

**Test:** After the first smoke test succeeds, re-submit the same project for processing (triggering a new processing run). After the second run completes, inspect the DB: `SELECT tablename FROM pg_tables WHERE tablename LIKE 'data_story_chunk_%';`
**Expected:** Only one `data_story_chunk_*` table exists (for the newest revision). The old revision's embedding table has been dropped by `drop_revision_index()`. (INDEX-03 cleanup confirmed end-to-end.)
**Why human:** Requires full stack with live DB to inspect actual table state. The unit test `test_reingestion_cleans_old_chunks` verifies the DROP SQL is generated correctly but cannot confirm it executes against a real pgvector DB.

#### 3. Ollama model pull verification

**Test:** Run `docker compose up -d && docker logs storyteller-ollama-pull 2>&1`
**Expected:** Logs show successful pull of both `nomic-embed-text` and `qwen2.5:32b`. No error lines.
**Why human:** Model pulling requires running Ollama container with network access to Ollama's model registry. Cannot verify without live Docker environment.

## Gaps Summary

No automated gaps found. All 11 must-haves are verified. All 8 Phase 9 tests pass. Full test suite (63 tests) passes with 0 failures.

The only items requiring attention are the 3 human verification tests above, which require the live Docker/Ollama/pgvector stack. These cannot be verified programmatically.

---

_Verified: 2026-04-21T09:34:25Z_
_Verifier: Claude (gsd-verifier)_
