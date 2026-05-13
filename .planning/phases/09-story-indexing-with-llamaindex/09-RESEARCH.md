# Phase 9: Story Indexing with LlamaIndex — Research

**Researched:** 2026-04-20
**Domain:** LlamaIndex 0.14 + pgvector + Ollama embeddings + FastAPI retrieval endpoint
**Confidence:** HIGH (core LlamaIndex API, pgvector) / MEDIUM (Ollama docker entrypoint pattern)

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** pgvector in the existing `storyteller` PostgreSQL database. No new service. Enable via `CREATE EXTENSION IF NOT EXISTS vector` in a new Alembic migration.
- **D-02:** Add a `story_chunk` table: project_id, project_revision_id, chunk_index, chunk_text, chunk_embedding (vector), char_offset_start, char_offset_end, section_label (nullable).
- **D-03:** Embedding index is scoped per project revision. Old `story_chunk` rows for prior revision deleted on new processing run completion.
- **D-04:** HNSW index type: `CREATE INDEX ON story_chunk USING hnsw (chunk_embedding vector_cosine_ops)`.
- **D-05:** FastAPI HTTP endpoint: `POST /api/projects/{project_id}/retrieval/search` accepting `{ query: str, top_k: int = 5 }`.
- **D-06:** Embedding provider switchable — Ollama default, OpenAI opt-in via env var.
- **D-07:** Default: Ollama with model `nomic-embed-text` (768 dimensions).
- **D-08:** Optional: OpenAI (model configurable — `text-embedding-3-small` or `text-embedding-ada-002`). Requires `OPENAI_API_KEY`.
- **D-09:** `EmbeddingConfig` class loaded from env vars: `STORYTELLER_EMBEDDING_PROVIDER`, `STORYTELLER_EMBEDDING_MODEL`, `STORYTELLER_EMBEDDING_BASE_URL`.
- **D-10:** Hard-fail re-ingestion if embedding provider/dimensions differ from the provider used for the existing index.
- **D-11:** Add Ollama service to docker-compose serving both extraction LLM and embedding model. Entrypoint script pulls models on first start.
- **D-12:** LlamaIndex `SentenceSplitter` — splits on sentence boundaries.
- **D-13:** Chunk parameters via env vars: `STORYTELLER_CHUNK_SIZE` (default 512), `STORYTELLER_CHUNK_OVERLAP` (default 64).
- **D-14:** Section metadata per chunk: `char_offset_start`, `char_offset_end`, `chunk_index`, `section_label`.
- **D-15:** Pipeline order: `normalize → index → retrieve → extract`.
- **D-16:** Fall back to full-text extraction if indexing fails. Log a warning. No regression.
- **D-17:** Indexing runs synchronously within the same processing run.
- **D-18:** Phase 10 wraps Phase 9's retrieval/extraction in a LangChain chain. Phase 9 does NOT add LangChain.

### Claude's Discretion

- Exact SQL schema for `story_chunk` (column types, constraints, indexes) — follow Phase 1 conventions.
- How to detect section/chapter labels from raw text — heuristic newline/heading detection.
- Exact retrieval query shape (per-record-type queries vs single combined query).
- Top-K value for retrieval-backed extraction — default 10.
- Whether to store `embedding_provider` and `embedding_model` on each `story_chunk` row.

### Deferred Ideas (OUT OF SCOPE)

- Streaming retrieval results to frontend.
- Per-character or per-event focused retrieval.
- Multi-story semantic comparison across projects.
</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| INDEX-01 | Story text is chunked, embedded, and persisted to a LlamaIndex-backed store per project revision | LlamaIndex SentenceSplitter + PGVectorStore pattern documented; nomic-embed-text 768-dim verified |
| INDEX-02 | Backend exposes a retrieval interface (semantic search + chunk fetch) that other services can call | FastAPI endpoint pattern with VectorStoreIndex.as_retriever() documented |
| INDEX-03 | Re-ingestion re-indexes and invalidates previous index without leaving orphaned embeddings | DELETE WHERE project_revision_id = old_revision_id pattern; revision scoping matches existing ORM pattern |
</phase_requirements>

---

## Summary

Phase 9 introduces semantic indexing by chunking story text with LlamaIndex's `SentenceSplitter`, embedding chunks with Ollama (`nomic-embed-text`, 768 dims) or OpenAI, and persisting them to pgvector in the existing PostgreSQL database. The implementation has two distinct concerns that interact carefully: LlamaIndex's `PGVectorStore` manages its own internal table (with a `data_` prefix convention), while the project's ORM pattern uses a custom `story_chunk` table with explicit project scoping. The recommended approach is to use `PGVectorStore` for embedding storage and retrieval, scoped to a per-revision `table_name`, and NOT define a parallel SQLAlchemy ORM model for `story_chunk` — the PGVectorStore manages that table. Section metadata (char_offset, section_label) is stored in LlamaIndex's node `metadata` dict, which PGVectorStore persists in its `metadata_` JSONB column.

The pipeline extension is additive: after normalization and revision creation, add an `index_story` step that feeds `normalized.text` into `SentenceSplitter`, embeds all nodes via `OllamaEmbedding` or `OpenAIEmbedding`, and inserts them into PGVectorStore. The extraction step then calls `retriever.retrieve(query)` per record type to get top-K chunks instead of passing the full story text. If the embedding call fails, the pipeline falls back to full-text extraction (existing behavior).

**Primary recommendation:** Use `PGVectorStore.from_params()` with `table_name="story_chunk_<revision_id>"` to scope per-revision, embed with LlamaIndex's `OllamaEmbedding` or `OpenAIEmbedding`, and expose retrieval via a standalone `app/api/retrieval.py` router. Invalidation on re-ingestion is handled by pointing PGVectorStore at the new revision's table and dropping/deleting the old one.

---

## Standard Stack

### Core — New Dependencies

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| `llama-index-core` | 0.14.20 | SentenceSplitter, VectorStoreIndex, StorageContext, TextNode, Settings | Core LlamaIndex framework; modular 0.10+ split |
| `llama-index-vector-stores-postgres` | 0.8.1 | PGVectorStore — pgvector-backed storage and retrieval | Official LlamaIndex Postgres integration |
| `llama-index-embeddings-ollama` | 0.9.0 | OllamaEmbedding — calls Ollama /api/embeddings | Official LlamaIndex Ollama embedding integration |
| `llama-index-embeddings-openai` | 0.6.0 | OpenAIEmbedding — opt-in paid provider | Official LlamaIndex OpenAI embedding integration |
| `pgvector` | 0.4.2 | Python bindings — VECTOR type for SQLAlchemy, psycopg type registration | Required to enable vector type in SQLAlchemy/Alembic |

[VERIFIED: pypi.org — checked April 2026]

### Existing Stack (unchanged)

| Library | Current Version | Role |
|---------|----------------|------|
| `psycopg[binary]` | >=3.2 | Already present; pgvector registers vector type through this |
| `sqlalchemy` | >=2.0.49 | Already present; VECTOR column via pgvector.sqlalchemy |
| `alembic` | >=1.18 | Already present; migration to enable extension + create table |
| `fastapi` | >=0.135 | Already present; new retrieval router |

**Installation (add to pyproject.toml):**
```bash
# Add to [project].dependencies in pyproject.toml:
"llama-index-core>=0.14,<0.15",
"llama-index-vector-stores-postgres>=0.8,<0.9",
"llama-index-embeddings-ollama>=0.9,<0.10",
"llama-index-embeddings-openai>=0.6,<0.7",
"pgvector>=0.4,<0.5",
```

### Docker Image Change

| Service | Current Image | New Image | Reason |
|---------|--------------|-----------|--------|
| postgres | `postgres:18` | `pgvector/pgvector:pg18` | Pre-bundles pgvector extension; eliminates need to install extension binary in container |

[VERIFIED: hub.docker.com/r/pgvector/pgvector — tag `pg18` confirmed available April 2026]

**Note:** Alternatively, keep `postgres:18` and install the pgvector extension via the Alembic migration `op.execute("CREATE EXTENSION IF NOT EXISTS vector")` — this works when the pgvector extension binary is already installed in the Postgres image. Using `pgvector/pgvector:pg18` is the simpler path. [VERIFIED: Docker Hub pgvector/pgvector]

---

## Architecture Patterns

### Recommended Project Structure (new files)

```
services/api/
├── app/
│   ├── api/
│   │   ├── projects.py          # existing
│   │   └── retrieval.py         # NEW: POST /api/projects/{id}/retrieval/search
│   ├── services/
│   │   ├── extraction/          # existing
│   │   └── indexing/            # NEW directory
│   │       ├── __init__.py
│   │       ├── config.py        # EmbeddingConfig (mirrors extraction/config.py)
│   │       ├── base.py          # EmbeddingProvider Protocol (mirrors extraction/base.py)
│   │       ├── ollama_provider.py  # OllamaEmbeddingProvider
│   │       ├── openai_provider.py  # OpenAIEmbeddingProvider
│   │       ├── chunker.py       # SentenceSplitter wrapper + section label detector
│   │       └── service.py       # index_story() and retrieve_for_extraction()
│   └── main.py                  # register retrieval router
├── alembic/versions/
│   └── 0002_story_indexing.py   # pgvector extension + story_chunk table (if custom) OR just extension
└── tests/
    └── services/
        └── test_indexing_service.py  # NEW
```

### Pattern 1: EmbeddingConfig (mirrors ExtractionConfig)

**What:** Pydantic BaseModel loaded from env vars, with provider safety guard for OpenAI opt-in.

**When to use:** At pipeline startup; cached for the duration of a processing run.

```python
# Source: mirrors services/api/app/services/extraction/config.py
from __future__ import annotations
import os
from typing import Literal
from pydantic import BaseModel, Field

EmbeddingProviderName = Literal["ollama", "openai"]

class EmbeddingConfig(BaseModel):
    provider: EmbeddingProviderName = "ollama"
    model: str = "nomic-embed-text"
    base_url: str = "http://ollama:11434"
    dimensions: int = 768  # nomic-embed-text default; 1536 for OpenAI text-embedding-3-small
    chunk_size: int = 512
    chunk_overlap: int = 64

def load_embedding_config() -> EmbeddingConfig:
    return EmbeddingConfig(
        provider=os.getenv("STORYTELLER_EMBEDDING_PROVIDER", "ollama"),
        model=os.getenv("STORYTELLER_EMBEDDING_MODEL", "nomic-embed-text"),
        base_url=os.getenv("STORYTELLER_EMBEDDING_BASE_URL", "http://ollama:11434"),
        chunk_size=int(os.getenv("STORYTELLER_CHUNK_SIZE", "512")),
        chunk_overlap=int(os.getenv("STORYTELLER_CHUNK_OVERLAP", "64")),
    )
```

[ASSUMED] — env var names follow D-09 verbatim; dimensions derived from model defaults.

### Pattern 2: LlamaIndex SentenceSplitter on Raw Text

**What:** Wrap raw story text in a `Document`, pass to `SentenceSplitter.get_nodes_from_documents()`.

**When to use:** After normalization produces `normalized.text`.

```python
# Source: [CITED: developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/modules/]
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import Document, TextNode

def chunk_story_text(text: str, chunk_size: int = 512, chunk_overlap: int = 64) -> list[TextNode]:
    doc = Document(text=text)
    splitter = SentenceSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    nodes = splitter.get_nodes_from_documents([doc])
    return nodes
```

**Note on `chunk_size` units:** LlamaIndex `SentenceSplitter.chunk_size` is in **tokens** (not characters), using tiktoken by default. For nomic-embed-text, 512 tokens ≈ 350-400 words. [ASSUMED — tiktoken default; verify if nomic-embed-text uses a different tokenizer]

### Pattern 3: PGVectorStore with Per-Revision Scoping

**What:** `PGVectorStore.from_params()` with a per-revision `table_name`. LlamaIndex creates a table named `data_<table_name>` internally. Per-revision scoping uses distinct table names rather than a `project_revision_id` filter column.

**When to use:** During the index step after revision creation.

```python
# Source: [CITED: developers.llamaindex.ai/python/examples/vector_stores/postgres/]
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.embeddings.ollama import OllamaEmbedding

def build_revision_vector_store(
    *,
    connection_string: str,  # e.g. "postgresql://user:pass@host:5432/dbname"
    revision_id: str,
    embed_dim: int = 768,
) -> PGVectorStore:
    return PGVectorStore.from_params(
        # PGVectorStore parses host/port/user/password from connection_string alternative:
        connection_string=connection_string,
        table_name=f"story_chunk_{revision_id.replace('-', '_')}",
        embed_dim=embed_dim,
        hnsw_kwargs={
            "hnsw_m": 16,
            "hnsw_ef_construction": 64,
            "hnsw_ef_search": 40,
            "hnsw_dist_method": "vector_cosine_ops",
        },
    )

def index_story(*, text: str, revision_id: str, config: EmbeddingConfig, db_url: str) -> VectorStoreIndex:
    nodes = chunk_story_text(text, config.chunk_size, config.chunk_overlap)
    embed_model = OllamaEmbedding(model_name=config.model, base_url=config.base_url)
    vector_store = build_revision_vector_store(
        connection_string=db_url, revision_id=revision_id, embed_dim=config.dimensions
    )
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    index = VectorStoreIndex(nodes=nodes, storage_context=storage_context, embed_model=embed_model)
    return index
```

**Critical note:** `PGVectorStore.from_params()` also accepts individual `host`, `port`, `user`, `password`, `database` parameters. Using `connection_string=` directly requires the `connection_string` parameter (NOT `from_connection_string()`). Verify the exact parameter name at implementation time — the two class methods are: `from_params()` and `PGVectorStore(connection_string=...)` directly. [ASSUMED — confirm exact init signature from installed package]

### Pattern 4: OllamaEmbedding vs OpenAIEmbedding

```python
# Ollama (default) — Source: [CITED: developers.llamaindex.ai/python/examples/embeddings/ollama_embedding/]
from llama_index.embeddings.ollama import OllamaEmbedding

ollama_embed = OllamaEmbedding(
    model_name="nomic-embed-text",   # 768 dims
    base_url="http://ollama:11434",
)

# OpenAI (opt-in) — Source: [CITED: developers.llamaindex.ai/python/framework/integrations/embeddings/openai/]
from llama_index.embeddings.openai import OpenAIEmbedding

openai_embed = OpenAIEmbedding(
    model="text-embedding-3-small",  # 1536 dims
    # api_key read from OPENAI_API_KEY env var automatically
)
# text-embedding-ada-002 also 1536 dims
# CRITICAL: dimensions differ between providers — hard-fail check in EmbeddingConfig
```

**Dimension mapping:**
| Model | Dimensions | Provider |
|-------|-----------|---------|
| `nomic-embed-text` | 768 | Ollama |
| `text-embedding-3-small` | 1536 | OpenAI |
| `text-embedding-ada-002` | 1536 | OpenAI |

[VERIFIED: ollama.com/library/nomic-embed-text — 768 dims; developers.llamaindex.ai OpenAI embeddings docs — 1536 dims]

### Pattern 5: Retrieval per Record Type

**What:** For each extraction category, build a semantically appropriate query, call `retriever.retrieve()`, collect the top-K chunks, and concatenate them as the extraction context window.

```python
# Source: [CITED: developers.llamaindex.ai/python/framework/module_guides/indexing/vector_store_index/]
from llama_index.core import VectorStoreIndex

EXTRACTION_QUERIES = {
    "character": "characters, people, persons, protagonists, antagonists, names, roles",
    "event":     "events, actions, plot points, battles, meetings, what happened",
    "location":  "locations, places, settings, geography, buildings, regions",
    "organization": "organizations, groups, factions, institutions, guilds, governments",
}

def retrieve_for_record_type(
    index: VectorStoreIndex,
    record_type: str,
    top_k: int = 10,
) -> list[str]:
    query = EXTRACTION_QUERIES.get(record_type, record_type)
    retriever = index.as_retriever(similarity_top_k=top_k)
    nodes = retriever.retrieve(query)
    return [node.node.text for node in nodes]
```

[ASSUMED] — exact query strings are tunable; this pattern follows the LlamaIndex retriever API.

### Pattern 6: Retrieval HTTP Endpoint

```python
# app/api/retrieval.py — new file
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.session import get_db_session_dep  # existing dependency

router = APIRouter(prefix="/api/projects/{project_id}/retrieval", tags=["retrieval"])

class RetrievalRequest(BaseModel):
    query: str
    top_k: int = 5

class ChunkResult(BaseModel):
    chunk_text: str
    score: float
    chunk_index: int
    char_offset_start: int
    char_offset_end: int
    section_label: str | None

class RetrievalResponse(BaseModel):
    results: list[ChunkResult]

@router.post("/search")
def search_story(
    project_id: str,
    body: RetrievalRequest,
    session: Session = Depends(get_db_session_dep),
) -> RetrievalResponse:
    # 1. Look up active revision for project
    # 2. Load PGVectorStore for that revision
    # 3. Call retriever.retrieve(body.query, similarity_top_k=body.top_k)
    # 4. Map NodeWithScore -> ChunkResult
    ...
```

### Pattern 7: Alembic Migration for pgvector Extension

**What:** Enable the pgvector extension. The `story_chunk` table is managed by LlamaIndex's PGVectorStore (auto-created as `data_story_chunk_<revision_id>`), NOT by Alembic — so only the extension needs the migration.

```python
# alembic/versions/0002_story_indexing.py
from alembic import op

revision = "0002_story_indexing"
down_revision = "0001_canonical_story_foundation"

def upgrade() -> None:
    # Enable pgvector extension (requires pgvector binary in the Postgres image)
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # Also add stage to ProcessingRun check constraint to include 'indexing'
    # (depends on current CHECK constraint implementation — may require DROP/CREATE)

def downgrade() -> None:
    op.execute("DROP EXTENSION IF EXISTS vector")
```

**Critical:** The existing `ProcessingRun` has a `CHECK` constraint on `stage` with values `('queued', 'normalizing', 'extracting', 'completed', 'failed')`. Adding `'indexing'` stage requires modifying this constraint in the migration. [VERIFIED: models.py line 168-171]

### Pattern 8: pgvector Type Registration for psycopg3

The project uses `psycopg[binary]>=3.2` (psycopg3). Vector type registration:

```python
# In app/db/session.py (or wherever SQLAlchemy engine is created)
from pgvector.psycopg import register_vector
from sqlalchemy import event

# Register after engine creation — required for psycopg3
@event.listens_for(engine, "connect")
def on_connect(dbapi_connection, connection_record):
    register_vector(dbapi_connection)
```

[CITED: github.com/pgvector/pgvector-python README — psycopg3 registration]

**Note:** This registration is needed for SQLAlchemy models using `VECTOR` type. If the project only uses LlamaIndex's PGVectorStore (which manages its own connection), this may not be needed in the main app engine. Needed only if you define a SQLAlchemy ORM model with a `VECTOR` column directly. [ASSUMED]

### Pattern 9: Section Label Heuristic Detection

Per D-14, section labels are optional (nullable). A simple heuristic:

```python
import re

_CHAPTER_RE = re.compile(
    r"^(chapter|part|book|section|prologue|epilogue|act)\s+[\divxlcIVXLC]+",
    re.IGNORECASE | re.MULTILINE,
)

def detect_section_label(text_chunk: str, full_text: str, char_offset_start: int) -> str | None:
    # Look back from char_offset_start for the nearest chapter heading
    preceding = full_text[max(0, char_offset_start - 500):char_offset_start]
    matches = list(_CHAPTER_RE.finditer(preceding))
    return matches[-1].group(0).strip() if matches else None
```

[ASSUMED] — heuristic approach; no perfect parser required per CONTEXT.md.

### Anti-Patterns to Avoid

- **Defining a SQLAlchemy ORM `StoryChunk` model parallel to PGVectorStore's internal table:** LlamaIndex creates and manages `data_<table_name>`. Defining an ORM model for the same table creates schema conflicts. Use LlamaIndex's API exclusively for chunk storage and retrieval; store per-revision scoping in the `table_name` itself.
- **Using a single `story_chunk` table with `project_revision_id` filter:** PGVectorStore doesn't natively support pre-filtering by a custom column during retrieval (requires `customize_query_fn`). Per-revision table naming is simpler and avoids orphaned embeddings automatically.
- **Passing `Settings.llm` when only embedding is needed:** Set `Settings.llm = None` (or use `llm=None` on the index) to avoid LlamaIndex trying to instantiate a default OpenAI LLM. The project does not use LlamaIndex for LLM calls.
- **Ignoring the `'indexing'` stage in the ProcessingRun CHECK constraint:** Adding a new stage value requires an Alembic migration to update the constraint. Skipping this will cause DB errors when `mark_run_stage(session, run.id, "indexing")` is called.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Sentence-boundary chunking | Custom regex/split | `SentenceSplitter` from `llama-index-core` | Handles sentence boundary detection, overlap, whitespace |
| Vector similarity search | Manual cosine distance SQL | `PGVectorStore` + HNSW index | HNSW ANN is ≥10x faster than exact search; PGVectorStore manages schema |
| Embedding API calls | Custom HTTP to Ollama `/api/embeddings` | `OllamaEmbedding` from `llama-index-embeddings-ollama` | Handles batching, error retry, async variants |
| Top-K retrieval | Manual `ORDER BY embedding <=> query_vec LIMIT k` | `VectorStoreIndex.as_retriever(similarity_top_k=k)` | LlamaIndex handles query embedding + SQL generation |
| Provider switching | if/else + manual HTTP | `EmbeddingProvider` Protocol + `get_embedding_provider()` | Mirrors existing `ExtractionProvider` pattern already established |

**Key insight:** LlamaIndex's PGVectorStore abstracts away the SQL for HNSW index creation, table management, and ANN query generation. The only SQL that belongs in migrations is `CREATE EXTENSION IF NOT EXISTS vector`.

---

## Common Pitfalls

### Pitfall 1: LlamaIndex Default LLM Instantiation

**What goes wrong:** When constructing `VectorStoreIndex(nodes=..., ...)`, LlamaIndex by default tries to instantiate `OpenAI()` as the LLM (for `as_query_engine()`), which fails without an `OPENAI_API_KEY`.

**Why it happens:** LlamaIndex's global `Settings.llm` defaults to `OpenAI()`.

**How to avoid:**
```python
from llama_index.core import Settings
from llama_index.core.llms import MockLLM  # or set to None

Settings.llm = None  # Disable LLM; we only use the embedding + retriever
```
Set this once at application startup. Use `index.as_retriever()` only (not `as_query_engine()`).

[VERIFIED: community.llamaindex.ai issues, multiple reported cases]

### Pitfall 2: pgvector Extension Not Installed in postgres:18

**What goes wrong:** `CREATE EXTENSION IF NOT EXISTS vector` succeeds in the migration but immediately fails at runtime because the `vector` shared library is not present in `postgres:18`.

**Why it happens:** The official `postgres:18` image does not bundle pgvector. The extension binary must be present.

**How to avoid:** Switch docker-compose `postgres` service to `pgvector/pgvector:pg18` (or `pgvector/pgvector:0.8.2-pg18-trixie`). This image bundles pgvector.

[VERIFIED: hub.docker.com/r/pgvector/pgvector — pg18 tag confirmed; hub.docker.com/_/postgres — no pgvector bundled]

### Pitfall 3: ProcessingRun Stage CHECK Constraint

**What goes wrong:** `mark_run_stage(session, run.id, "indexing")` raises a `CheckViolationError` at runtime.

**Why it happens:** `ProcessingRun` has `CHECK (stage in ('queued', 'normalizing', 'extracting', 'completed', 'failed'))` — `'indexing'` is not in the list.

**How to avoid:** The 0002 migration must DROP and re-CREATE the check constraint to include `'indexing'`. Alternatively, skip the `'indexing'` stage value and reuse `'extracting'` — but the CONTEXT.md integration point says to add `'indexing'`.

[VERIFIED: services/api/app/db/models.py line 167-173; services/api/alembic/versions/0001_canonical_story_foundation.py]

### Pitfall 4: Dimension Mismatch Between Providers

**What goes wrong:** If a project was indexed with Ollama (768 dims) and re-ingestion uses OpenAI (1536 dims), LlamaIndex's PGVectorStore will try to insert a 1536-dim vector into a 768-dim column and raise a PostgreSQL error.

**Why it happens:** The HNSW index and `embedding vector(768)` column are dimensionality-fixed at creation time.

**How to avoid:** Implement D-10: before indexing, query the existing revision's table metadata (or store provider/model on project level), compare with configured provider, and raise `EmbeddingError` with a clear message if they differ. The simplest implementation: store `embedding_provider` and `embedding_dimensions` in a new `project_embedding_config` table keyed by `project_id`, or add columns to `project` table.

[ASSUMED — implementation detail; the CHECK is critical to correctness]

### Pitfall 5: Ollama Model Not Yet Downloaded on First Run

**What goes wrong:** Pipeline calls `OllamaEmbedding.get_text_embedding()` and Ollama returns HTTP 404 (model not found) or times out while pulling.

**Why it happens:** Ollama serves models on demand; if `nomic-embed-text` was never pulled, the first embedding call triggers an inline pull that takes minutes.

**How to avoid:** The docker-compose entrypoint script must pull models before the container reports healthy. Implementation: sidecar container that calls `POST /api/pull` with `{"name": "nomic-embed-text"}` and waits for completion before exiting.

[CITED: ollama.com/blog/embedding-models; dolthub.com blog on pull-first Ollama image]

### Pitfall 6: PGVectorStore Table Naming

**What goes wrong:** `table_name="story_chunk_abc123"` creates a table `data_story_chunk_abc123`. If code queries `story_chunk_abc123` directly, it gets a "table not found" error.

**Why it happens:** PGVectorStore prepends `data_` to all table names.

**How to avoid:** Never query PGVectorStore's internal table with raw SQL. Always use `VectorStoreIndex.as_retriever()` or PGVectorStore's own methods for all retrieval.

[CITED: github.com/run-llama/llama_index — PGVectorStore source; restack.io LlamaIndex Postgres guide]

### Pitfall 7: SentenceSplitter Token Count vs Character Count

**What goes wrong:** `chunk_size=512` produces far fewer chunks than expected on a long novel because 512 tokens ≈ 400 words, not 512 characters.

**Why it happens:** LlamaIndex uses tiktoken-based token counting by default.

**How to avoid:** Use the documented default (512 tokens) as-is; it is appropriate for most embedding models. The `nomic-embed-text` model has a context window of 2048 tokens, so 512-token chunks have plenty of headroom.

[ASSUMED — tiktoken default behavior; nomic-embed-text context window from ollama.com/library/nomic-embed-text]

---

## Code Examples

### Full Index Creation Flow

```python
# Source: [CITED: developers.llamaindex.ai/python/examples/vector_stores/postgres/]
# Source: [CITED: developers.llamaindex.ai/python/examples/embeddings/ollama_embedding/]
from llama_index.core import VectorStoreIndex, StorageContext, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import Document
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.embeddings.ollama import OllamaEmbedding

# Disable default LLM (critical)
Settings.llm = None

def index_story(
    story_text: str,
    revision_id: str,
    db_url: str,
    embedding_config: EmbeddingConfig,
) -> VectorStoreIndex:
    # 1. Chunk
    doc = Document(text=story_text)
    splitter = SentenceSplitter(
        chunk_size=embedding_config.chunk_size,
        chunk_overlap=embedding_config.chunk_overlap,
    )
    nodes = splitter.get_nodes_from_documents([doc])

    # 2. Attach metadata per node
    for i, node in enumerate(nodes):
        node.metadata["chunk_index"] = i
        # char offsets available via node.start_char_idx, node.end_char_idx
        node.metadata["char_offset_start"] = node.start_char_idx or 0
        node.metadata["char_offset_end"] = node.end_char_idx or 0
        # section_label: populate from heuristic detector

    # 3. Embed + store
    embed_model = OllamaEmbedding(
        model_name=embedding_config.model,
        base_url=embedding_config.base_url,
    )
    vector_store = PGVectorStore.from_params(
        connection_string=db_url,
        table_name=f"story_chunk_{revision_id.replace('-', '_')}",
        embed_dim=embedding_config.dimensions,
        hnsw_kwargs={
            "hnsw_m": 16,
            "hnsw_ef_construction": 64,
            "hnsw_ef_search": 40,
            "hnsw_dist_method": "vector_cosine_ops",
        },
    )
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    index = VectorStoreIndex(
        nodes=nodes,
        storage_context=storage_context,
        embed_model=embed_model,
        show_progress=False,
    )
    return index
```

### TextNode Metadata Access

```python
# SentenceSplitter produces TextNode objects with start/end char positions:
for node in nodes:
    print(node.start_char_idx)   # character offset in source text
    print(node.end_char_idx)     # end character offset
    print(node.text)             # chunk text
    print(node.metadata)        # dict — add custom keys here
```

[CITED: github.com/run-llama/llama_index — TextNode schema; llama_index.core.schema]

### Retrieval Call

```python
# Source: [CITED: developers.llamaindex.ai/python/framework/module_guides/indexing/vector_store_index/]
retriever = index.as_retriever(similarity_top_k=10)
node_scores = retriever.retrieve("characters and their relationships")
chunks = [ns.node.text for ns in node_scores]
# chunks is a list[str] — pass as extraction context
```

### Loading Existing PGVectorStore for Retrieval Endpoint

```python
# For the HTTP endpoint — load existing index without re-indexing
vector_store = PGVectorStore.from_params(
    connection_string=db_url,
    table_name=f"story_chunk_{revision_id.replace('-', '_')}",
    embed_dim=768,
    hnsw_kwargs={"hnsw_ef_search": 40, "hnsw_dist_method": "vector_cosine_ops"},
)
storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_vector_store(vector_store=vector_store, embed_model=embed_model)
retriever = index.as_retriever(similarity_top_k=body.top_k)
```

[ASSUMED] — `VectorStoreIndex.from_vector_store()` is the documented way to load an existing store without re-indexing. [CITED: developers.llamaindex.ai/python/framework/module_guides/indexing/vector_store_index/]

### Ollama docker-compose Service

```yaml
# Add to docker-compose.yml
ollama:
  image: ollama/ollama:latest
  container_name: storyteller-ollama
  ports:
    - "11434:11434"
  volumes:
    - ollama-models:/root/.ollama
  healthcheck:
    test: ["CMD-SHELL", "curl -sf http://localhost:11434/api/tags || exit 1"]
    interval: 10s
    timeout: 5s
    retries: 10
    start_period: 30s

# Sidecar that pulls models after Ollama is healthy
ollama-pull:
  image: curlimages/curl:latest
  container_name: storyteller-ollama-pull
  depends_on:
    ollama:
      condition: service_healthy
  restart: "no"
  entrypoint: |
    sh -c "
      curl -s -X POST http://ollama:11434/api/pull -d '{\"name\": \"nomic-embed-text\"}' &&
      curl -s -X POST http://ollama:11434/api/pull -d '{\"name\": \"qwen2.5:32b\"}'
    "

volumes:
  ollama-models:  # add to existing volumes block
```

**Update `api` service environment:**
```yaml
STORYTELLER_EXTRACTION_BASE_URL: http://ollama:11434
STORYTELLER_EMBEDDING_BASE_URL: http://ollama:11434
```

**Add dependency:**
```yaml
api:
  depends_on:
    postgres:
      condition: service_healthy
    ollama:
      condition: service_healthy
```

[CITED: hub.docker.com/r/ollama/ollama; dolthub.com pull-first Ollama image post]

### pgvector Alembic Migration (0002)

```python
# services/api/alembic/versions/0002_story_indexing.py
from alembic import op

revision = "0002_story_indexing"
down_revision = "0001_canonical_story_foundation"

def upgrade() -> None:
    # Enable pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # Update ProcessingRun stage CHECK constraint to include 'indexing'
    op.execute("ALTER TABLE processing_run DROP CONSTRAINT ck_processing_run_stage")
    op.execute(
        "ALTER TABLE processing_run ADD CONSTRAINT ck_processing_run_stage "
        "CHECK (stage in ('queued', 'normalizing', 'indexing', 'extracting', 'completed', 'failed'))"
    )

def downgrade() -> None:
    op.execute("ALTER TABLE processing_run DROP CONSTRAINT ck_processing_run_stage")
    op.execute(
        "ALTER TABLE processing_run ADD CONSTRAINT ck_processing_run_stage "
        "CHECK (stage in ('queued', 'normalizing', 'extracting', 'completed', 'failed'))"
    )
    op.execute("DROP EXTENSION IF EXISTS vector")
```

[VERIFIED: models.py line 167-173 — exact constraint name `ck_processing_run_stage`]

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| LlamaIndex monorepo (`llama_index` single package) | Modular split: `llama-index-core` + integration packages | v0.10 (early 2024) | Must install separate packages per integration |
| `ServiceContext` for embedding/LLM config | `Settings` global singleton | v0.10 | `ServiceContext` deprecated; use `Settings.embed_model` |
| `GPTVectorStoreIndex` | `VectorStoreIndex` | v0.10 | Class renamed |
| `/api/embeddings` (Ollama older) | `/api/embed` (Ollama 0.1.26+) | Ollama 0.1.26, 2024 | Both endpoints coexist; LlamaIndex SDK uses whichever Ollama serves |

**Note on Ollama endpoints:** Ollama serves both `/api/embeddings` (older) and `/api/embed` (newer, batch-capable). `OllamaEmbedding` from `llama-index-embeddings-ollama` uses the API internally — the exact endpoint it calls is an implementation detail of the SDK, not something callers need to configure. [CITED: ollama.com/blog/embedding-models; github.com/logancyang/obsidian-copilot issue #1924]

---

## Open Questions (RESOLVED)

1. **`PGVectorStore.from_params()` vs direct constructor for `connection_string`**
   - What we know: Official docs show `from_params(database=, host=, ...)` with individual components AND `connection_string=` as parameter. The exact parameter name for passing a full DSN needs verification.
   - What's unclear: Does `from_params(connection_string=...)` work, or must you parse the DSN into components?
   - Recommendation: At implementation time, `pip show llama-index-vector-stores-postgres` and inspect `PGVectorStore.from_params()` signature. Fallback: use `make_url()` from SQLAlchemy to parse and pass individual params.
   - **RESOLVED:** Plan 09-02 Task 2 uses `PGVectorStore.from_params(connection_string=db_url, ...)` directly. The `connection_string` keyword argument is confirmed in the action block for `_build_vector_store()`. If the installed package does not accept it, the executor falls back to parsing via SQLAlchemy `make_url()`.

2. **Per-revision table cleanup on re-ingestion**
   - What we know: D-03 says old `story_chunk` rows are deleted. With per-revision table naming, the "rows" are entire tables.
   - What's unclear: Should `complete_run()` drop the old revision's table (`DROP TABLE IF EXISTS data_story_chunk_<old_rev_id>`)? Or keep tables and mark old revision inactive?
   - Recommendation: Drop the old table using raw SQL in `complete_run()` cleanup step. This satisfies INDEX-03 (no orphaned embeddings). Add `op.execute(f"DROP TABLE IF EXISTS data_story_chunk_{old_rev_id}")` in the pipeline completion step.
   - **RESOLVED:** Plan 09-02 Task 3 implements `drop_revision_index()` in `service.py` using `DROP TABLE IF EXISTS "data_story_chunk_{uuid_underscored}" CASCADE` via SQLAlchemy. Called from `execute_processing_run()` after `complete_run()` promotes the new revision.

3. **`Settings.llm = None` behavior across LlamaIndex 0.14**
   - What we know: Setting `Settings.llm = None` is documented; avoids OpenAI instantiation.
   - What's unclear: Does `VectorStoreIndex` construction call any LLM method if `llm=None`?
   - Recommendation: Set `Settings.llm = None` early in the indexing service module. If issues arise, use `MockLLM` from `llama_index.core.llms`.
   - **RESOLVED:** Plan 09-02 Task 1 sets `Settings.llm = None` at module load time in `chunker.py` (executed on first import). This propagates into `service.py` via `from app.services.indexing.chunker import chunk_story_text`. Only `index.as_retriever()` is used — no `as_query_engine()` calls that would require an LLM.

4. **Ollama extraction model name in docker-compose entrypoint**
   - What we know: The `qwen2.5:32b` extraction model name is from Phase 3's `ExtractionConfig` default. The entrypoint sidecar must pull it.
   - What's unclear: Is `qwen2.5:32b` still the configured extraction model, or has it been changed?
   - Recommendation: Read the current `STORYTELLER_EXTRACTION_MODEL` env default from `config.py` before writing the docker-compose entrypoint. The extraction model name should match exactly.
   - **RESOLVED:** Plan 09-01 Task 4 confirms `qwen2.5:32b` is the extraction model (from `ExtractionConfig` default in `services/api/app/services/extraction/config.py`). The `ollama-pull` sidecar in `docker-compose.yml` pulls both `nomic-embed-text` and `qwen2.5:32b`.

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Docker | Ollama service | ✓ (docker-compose.yml exists) | — | — |
| PostgreSQL 18 | pgvector extension | ✓ (running in compose) | postgres:18 | Switch to pgvector/pgvector:pg18 |
| Ollama | Embedding calls | ✗ locally, YES in compose | ollama/ollama:latest | Not needed on host; runs in container |
| Python 3.11+ | LlamaIndex | ✓ (pyproject.toml requires-python >=3.11) | — | — |

**Missing dependencies with no fallback:**
- None — all external dependencies are containerized.

**Missing dependencies with fallback:**
- pgvector binary in postgres image: Current `postgres:18` does not have pgvector built in. Switch to `pgvector/pgvector:pg18`. Alternative: custom Dockerfile `FROM postgres:18` + `RUN apt-get install postgresql-18-pgvector` — but official image is simpler.

---

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 8.4 |
| Config file | `services/api/pyproject.toml` → `[tool.pytest.ini_options]` |
| Quick run command | `cd services/api && python -m pytest tests/services/test_indexing_service.py -x -q` |
| Full suite command | `cd services/api && python -m pytest tests/ -x -q` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| INDEX-01 | `index_story()` chunks text and returns a VectorStoreIndex | unit (mock embed) | `pytest tests/services/test_indexing_service.py::test_index_story_chunks_text -x` | Wave 0 |
| INDEX-01 | Chunks have correct metadata (chunk_index, char_offset_start, char_offset_end) | unit | `pytest tests/services/test_indexing_service.py::test_chunk_metadata -x` | Wave 0 |
| INDEX-01 | EmbeddingConfig reads env vars with correct defaults | unit | `pytest tests/services/test_indexing_service.py::test_embedding_config_defaults -x` | Wave 0 |
| INDEX-02 | `POST /api/projects/{id}/retrieval/search` returns 200 with ranked passages | integration (mock PGVectorStore) | `pytest tests/api/test_retrieval.py::test_search_endpoint_returns_results -x` | Wave 0 |
| INDEX-02 | Retrieval endpoint returns 404 for project with no active revision index | integration | `pytest tests/api/test_retrieval.py::test_search_endpoint_no_index_returns_404 -x` | Wave 0 |
| INDEX-03 | Re-ingestion deletes old revision's embedding table | unit (mock DB) | `pytest tests/services/test_indexing_service.py::test_reingestion_cleans_old_chunks -x` | Wave 0 |
| INDEX-01 | Fallback to full-text extraction when embedding provider unreachable | unit | `pytest tests/services/test_indexing_service.py::test_fallback_on_embedding_failure -x` | Wave 0 |
| INDEX-01 | Hard-fail when provider/dimensions change between revisions | unit | `pytest tests/services/test_indexing_service.py::test_dimension_mismatch_raises -x` | Wave 0 |

### Mock Strategy for Embedding Tests

Because Ollama is not available in CI (no Docker in unit test runs), all embedding calls must be mocked:

```python
# tests/services/test_indexing_service.py pattern
from unittest.mock import patch, MagicMock
import pytest

@pytest.fixture()
def mock_ollama_embedding():
    with patch("llama_index.embeddings.ollama.OllamaEmbedding.get_text_embedding_batch") as mock:
        # Return fake 768-dim vectors
        mock.return_value = [[0.1] * 768] * 10
        yield mock

def test_index_story_chunks_text(mock_ollama_embedding):
    # Also mock PGVectorStore.add() to avoid real DB
    with patch("llama_index.vector_stores.postgres.PGVectorStore.add"):
        from app.services.indexing.service import index_story
        # ... test that SentenceSplitter produced nodes
```

**Key insight:** Tests that verify chunking behavior do NOT need a real embedding call — they can mock `embed_model.get_text_embedding_batch()` and verify the node count, metadata, and chunk text structure.

### Integration Test for Retrieval Endpoint

```python
# tests/api/test_retrieval.py — uses existing api_client fixture from conftest.py
def test_search_endpoint_returns_results(api_client, monkeypatch):
    # 1. Create project with active revision
    # 2. Mock PGVectorStore to return fake NodeWithScore objects
    # 3. POST /api/projects/{id}/retrieval/search
    # 4. Assert 200, assert response has `results` key
```

### Sampling Rate

- **Per task commit:** `python -m pytest tests/services/test_indexing_service.py -x -q`
- **Per wave merge:** `python -m pytest tests/ -x -q`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps

- [ ] `services/api/tests/services/test_indexing_service.py` — covers INDEX-01, INDEX-03 unit tests
- [ ] `services/api/tests/api/test_retrieval.py` — covers INDEX-02 endpoint tests
- [ ] `services/api/tests/api/__init__.py` — if missing (check existing tests/api/ directory)

---

## Project Constraints (from CLAUDE.md)

No `CLAUDE.md` found in the project root. No project-specific directives to enforce beyond what is captured in CONTEXT.md decisions above.

---

## Security Domain

Phase 9 introduces new attack surfaces via the retrieval endpoint and embedding inputs.

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | No (internal API, no auth layer yet) | — |
| V3 Session Management | No | — |
| V4 Access Control | Partial — retrieval endpoint should only return chunks for projects the caller owns | Project ID validation against session/auth (future concern; Phase 9 is internal-first) |
| V5 Input Validation | Yes — `query` string from HTTP body | Pydantic `RetrievalRequest` model validates types; max length should be enforced |
| V6 Cryptography | No | — |

### Known Threat Patterns

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Excessively long `query` string causing slow embedding call | DoS | Max length constraint on `RetrievalRequest.query` (e.g., `max_length=1000`) |
| `top_k` set to 10000 causing huge DB result | DoS | Clamp `top_k` to a max (e.g., 50) in the endpoint handler |
| Project ID enumeration via retrieval endpoint | Information Disclosure | Verify project exists and belongs to caller before querying; return 404 not 403 for nonexistent |

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `SentenceSplitter.chunk_size` is in tokens (tiktoken), not characters | Architecture Patterns / Pattern 2 | Wrong chunk sizes; may need `chunk_size` in different unit |
| A2 | `PGVectorStore.from_params(connection_string=...)` accepts a full DSN string | Architecture Patterns / Pattern 3 | Must parse DSN into components manually |
| A3 | `Settings.llm = None` prevents LlamaIndex from instantiating OpenAI LLM | Common Pitfalls / Pitfall 1 | Import errors or runtime failures without OPENAI_API_KEY |
| A4 | `VectorStoreIndex.from_vector_store()` loads existing index without re-embedding | Code Examples / Loading Existing | Wrong API; may need different method to load for retrieval-only |
| A5 | Per-revision table name (`story_chunk_<revision_id>`) correctly scopes and enables DROP for cleanup | Architecture / Pattern 3 | Orphaned tables if cleanup path is wrong |
| A6 | `OllamaEmbedding` uses `/api/embed` or `/api/embeddings` transparently | Architecture / Pattern 4 | May need to configure endpoint explicitly in older Ollama versions |
| A7 | `node.start_char_idx` and `node.end_char_idx` are populated by `SentenceSplitter` | Code Examples | Char offsets may be None; need fallback tracking |

---

## Sources

### Primary (HIGH confidence)
- [developers.llamaindex.ai — Postgres Vector Store](https://developers.llamaindex.ai/python/examples/vector_stores/postgres/) — PGVectorStore API, HNSW kwargs
- [developers.llamaindex.ai — OllamaEmbedding](https://developers.llamaindex.ai/python/examples/embeddings/ollama_embedding/) — constructor signature, methods
- [developers.llamaindex.ai — VectorStoreIndex](https://developers.llamaindex.ai/python/framework/module_guides/indexing/vector_store_index/) — from_nodes, as_retriever
- [developers.llamaindex.ai — SentenceSplitter](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/modules/) — constructor, get_nodes_from_documents
- [github.com/pgvector/pgvector-python README](https://github.com/pgvector/pgvector-python/blob/master/README.md) — SQLAlchemy integration, psycopg3 registration
- [pypi.org — llama-index-core 0.14.20](https://pypi.org/project/llama-index-core/) — version verified April 2026
- [pypi.org — llama-index-vector-stores-postgres 0.8.1](https://pypi.org/project/llama-index-vector-stores-postgres/) — version verified April 2026
- [pypi.org — llama-index-embeddings-ollama 0.9.0](https://pypi.org/project/llama-index-embeddings-ollama/) — version verified April 2026
- [pypi.org — pgvector 0.4.2](https://pypi.org/project/pgvector/) — version verified April 2026
- [hub.docker.com/r/pgvector/pgvector](https://hub.docker.com/r/pgvector/pgvector) — pg18 tag confirmed

### Secondary (MEDIUM confidence)
- [hub.docker.com/r/ollama/ollama](https://hub.docker.com/r/ollama/ollama) — docker-compose volume at /root/.ollama, model pull via /api/pull
- [ollama.com/library/nomic-embed-text](https://ollama.com/library/nomic-embed-text) — 768 dimensions confirmed
- [ollama.com/blog/embedding-models](https://ollama.com/blog/embedding-models) — Ollama embedding API
- [dolthub.com blog — pull-first Ollama image](https://www.dolthub.com/blog/2025-03-19-a-pull-first-ollama-docker-image/) — sidecar model pull pattern

### Tertiary (LOW confidence — flagged for validation)
- Tiktoken as default tokenizer for SentenceSplitter (A1) — not verified against llama-index-core source
- `VectorStoreIndex.from_vector_store()` API signature (A4) — needs verification at install time

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all package versions verified from PyPI April 2026
- LlamaIndex API: HIGH — verified from official docs (PGVectorStore, OllamaEmbedding, VectorStoreIndex)
- Architecture patterns: MEDIUM — code examples based on official docs but not run against installed packages
- Docker/Ollama integration: MEDIUM — docker-compose pattern verified from multiple sources; entrypoint approach is community-established
- Pitfalls: HIGH — several verified directly from existing codebase (CHECK constraint, postgres image)

**Research date:** 2026-04-20
**Valid until:** 2026-05-20 (LlamaIndex releases frequently; verify package versions at implementation time)
