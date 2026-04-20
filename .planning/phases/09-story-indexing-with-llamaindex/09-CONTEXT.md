# Phase 9: Story Indexing with LlamaIndex — Context

**Gathered:** 2026-04-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Index canonical story text with LlamaIndex per project revision, persist embeddings in pgvector, expose a FastAPI retrieval endpoint, and wire retrieved chunks into the extraction prompt as a quality quick win. Phase 9 is complete when:
1. Ingestion produces an embedding index alongside narrative records
2. `POST /api/projects/{id}/retrieval/search` returns ranked story passages for a query
3. Extraction uses retrieved chunks (not raw full-text) when an index exists
4. Re-ingestion re-indexes and cleans up old revision embeddings

This phase does NOT add LangChain chains, LangSmith tracing, or prompt experimentation — those belong in Phase 10.

</domain>

<decisions>
## Implementation Decisions

### Vector Store
- **D-01:** Use **pgvector** in the existing `storyteller` PostgreSQL database (same DB, same schema). No new service. Enable via `CREATE EXTENSION IF NOT EXISTS vector` in a new Alembic migration.
- **D-02:** Add a `story_chunk` table to the existing schema. Each row stores: project_id, project_revision_id, chunk_index, chunk_text, chunk_embedding (vector), char_offset_start, char_offset_end, section_label (nullable).
- **D-03:** Embedding index is scoped **per project revision**. When a new processing run creates a new revision, old `story_chunk` rows for the prior revision are deleted as part of the completion step (INDEX-03).
- **D-04:** Use **HNSW** index type for vector similarity search (`CREATE INDEX ON story_chunk USING hnsw (chunk_embedding vector_cosine_ops)`).
- **D-05:** Expose retrieval as a **FastAPI HTTP endpoint**: `POST /api/projects/{project_id}/retrieval/search` accepting `{ query: str, top_k: int = 5 }` and returning ranked chunk passages with metadata.

### Embedding Model
- **D-06:** Embedding provider is **switchable** — Ollama by default, OpenAI opt-in via env var. Mirrors the Phase 3 `ExtractionProvider` pattern.
- **D-07:** Default provider: **Ollama** with model **`nomic-embed-text`** (768 dimensions, fast, strong retrieval quality for narrative prose).
- **D-08:** Optional provider: OpenAI (model configurable — `text-embedding-3-small` or `text-embedding-ada-002`). Requires `OPENAI_API_KEY` env var.
- **D-09:** A separate `EmbeddingConfig` class (parallel to `ExtractionConfig`) loaded from env vars:
  - `STORYTELLER_EMBEDDING_PROVIDER` — `ollama` (default) or `openai`
  - `STORYTELLER_EMBEDDING_MODEL` — `nomic-embed-text` (default)
  - `STORYTELLER_EMBEDDING_BASE_URL` — `http://ollama:11434` (default when using docker-compose Ollama)
- **D-10:** **Hard-fail re-ingestion** if the configured embedding provider/dimensions differ from the provider used to build the existing index for that project. Clear error message telling the user to wipe the project index before switching providers.
- **D-11:** Add an **Ollama service to docker-compose** that serves BOTH the extraction LLM and the embedding model. Update `STORYTELLER_EXTRACTION_BASE_URL` and `STORYTELLER_EMBEDDING_BASE_URL` to point to this container. An entrypoint script pulls required models (`ollama pull <extraction_model>` + `ollama pull nomic-embed-text`) on first start.

### Chunking Strategy
- **D-12:** Use **LlamaIndex `SentenceSplitter`** — splits on sentence boundaries, respects prose narrative structure.
- **D-13:** Chunk parameters are **configurable via env vars** with sensible defaults:
  - `STORYTELLER_CHUNK_SIZE` — default `512` (tokens)
  - `STORYTELLER_CHUNK_OVERLAP` — default `64` (tokens)
- **D-14:** Each stored chunk includes **section metadata**: `char_offset_start`, `char_offset_end`, `chunk_index` (position in document), and `section_label` (chapter heading if detectable, else null). This enables retrieval responses to include source location for Phase 10 evidence linking.

### Pipeline Integration (Extraction Quick Win)
- **D-15:** The ingestion pipeline order changes from `normalize → extract` to **`normalize → index → retrieve → extract`**:
  1. **Index:** Chunk story text with SentenceSplitter, embed with configured provider, persist to `story_chunk` table for this revision
  2. **Retrieve:** For each extraction record type (characters, events, locations/organizations), run a targeted semantic query against the index to pull the top-K most relevant chunks
  3. **Extract:** Use the retrieved chunks as the extraction context window instead of the full story text
- **D-16:** The chunked extraction path is used **only when a completed index exists** for the current revision. If indexing fails (embedding provider unreachable, model missing, etc.), the pipeline **falls back to full-text extraction** and logs a warning. No regression in functionality.
- **D-17:** Indexing runs **synchronously within the same processing run** (same worker, same transaction boundary as extraction). This keeps a single revision as the atomic unit — either both indexing and extraction succeed, or the run fails and is retryed.
- **D-18:** Phase 10 (LangChain) will wrap Phase 9's retrieval + extraction flow inside a LangChain chain (prompt template + output parser) and add LangSmith tracing for experiment tracking. Phase 10 does NOT rewrite Phase 9's retrieval logic — it wraps it.

### Claude's Discretion
- The exact SQL schema for `story_chunk` (column types, constraints, indexes) — follow Phase 1 conventions (UUID PKs, TimestampMixin, SQLAlchemy ORM models).
- How to detect section/chapter labels from raw text — use heuristic newline/heading detection; don't require a perfect parser.
- The exact retrieval query shape (per-record-type queries vs single combined query) — researcher/planner can decide based on LlamaIndex API capabilities.
- Top-K value for retrieval-backed extraction — default 10, researcher can tune.
- Whether to store `embedding_provider` and `embedding_model` on each `story_chunk` row for auditability — Claude's call, adds useful metadata at minimal cost.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase Requirements
- `.planning/REQUIREMENTS.md` §Story Indexing — INDEX-01, INDEX-02, INDEX-03
- `.planning/ROADMAP.md` §Phase 9: Story Indexing with LlamaIndex — success criteria

### Existing Codebase Patterns (read before writing new code)
- `services/api/app/services/extraction/config.py` — ExtractionConfig pattern to mirror for EmbeddingConfig
- `services/api/app/services/extraction/base.py` — ExtractionProvider base class to mirror for EmbeddingProvider
- `services/api/app/services/extraction/ollama_provider.py` — OllamaExtractionProvider pattern (HTTP-based Ollama calls)
- `services/api/app/services/ingestion_pipeline.py` — Current normalize → extract pipeline to extend
- `services/api/app/db/models.py` — Existing ORM model conventions (UUID PKs, TimestampMixin, relationships)
- `services/api/alembic/versions/0001_canonical_story_foundation.py` — Alembic migration style
- `services/api/pyproject.toml` — Add llama-index + pgvector dependencies here
- `docker-compose.yml` — Add Ollama service here

### No external specs — requirements fully captured in decisions above

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `ExtractionConfig` / `ExtractionProvider` / `OllamaExtractionProvider` — exact pattern to clone for `EmbeddingConfig` / `EmbeddingProvider` / `OllamaEmbeddingProvider`
- `ingestion_pipeline.execute_processing_run()` — the function to extend with index → retrieve steps
- `persist_extraction_result()` — persistence pattern to follow for `persist_story_chunks()`
- `alembic/versions/` — existing migration style (single file, `op.create_table`, `op.add_column`)

### Established Patterns
- Local-first with explicit paid opt-in: default to Ollama, require env var to enable OpenAI (Phase 3 decision)
- Revision-scoped data: all extracted records are scoped to `project_revision_id` — story_chunk rows follow the same pattern
- Provider config via env vars: `STORYTELLER_EXTRACTION_PROVIDER`, `STORYTELLER_EXTRACTION_MODEL`, `STORYTELLER_EXTRACTION_BASE_URL` — embedding config follows identical naming convention
- Processing run stages logged via `mark_run_stage()` — add an `"indexing"` stage before `"extracting"`

### Integration Points
- `ingestion_pipeline.py` — primary integration point for adding the index step
- `app/api/projects.py` — add the retrieval search endpoint here (or a new `app/api/retrieval.py`)
- `app/main.py` — register new retrieval router
- `docker-compose.yml` — add ollama service, update STORYTELLER_*_BASE_URL env vars for api service
- `services/api/alembic/versions/` — new migration for pgvector extension + story_chunk table

</code_context>

<specifics>
## Specific Ideas

- The user explicitly wants the embedding provider to be **switchable** — test with Ollama locally, switch to OpenAI for production without code changes. This is a first-class requirement, not a nice-to-have.
- The user wants **Ollama in docker-compose** serving both extraction and embeddings — one container, one set of pulled models. The entrypoint script must pull both the extraction model and `nomic-embed-text` on first run.
- The pipeline quick win (D-15): retrieve-before-extract is the user's chosen approach for improving extraction quality in Phase 9. Downstream agents should implement this as the primary extraction path, not as a secondary feature.

</specifics>

<deferred>
## Deferred Ideas

- Streaming retrieval results to the frontend (live chunk fetch as user types a query) — out of scope for Phase 9, could be a Phase 10 or v2 feature
- Per-character or per-event focused retrieval (asking "what happened to Ged?" and getting character-scoped chunks) — Claude's discretion on whether to implement this in Phase 9 or leave for Phase 10 agents
- Multi-story semantic comparison across projects — v2 scope

</deferred>

---

*Phase: 09-story-indexing-with-llamaindex*
*Context gathered: 2026-04-20*
