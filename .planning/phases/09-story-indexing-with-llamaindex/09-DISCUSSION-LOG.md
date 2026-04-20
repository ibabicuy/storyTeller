# Phase 9: Story Indexing with LlamaIndex — Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-20
**Phase:** 09-story-indexing-with-llamaindex
**Areas discussed:** Vector store backend, Embedding model, Chunking strategy, Phase 9/10 boundary

---

## Vector store backend

| Option | Description | Selected |
|--------|-------------|----------|
| pgvector | Extends existing PostgreSQL, no new service, single Alembic migration | ✓ |
| SimpleVectorStore (JSON files) | LlamaIndex file-backed store, zero DB changes | |
| ChromaDB container | New docker-compose service, purpose-built for embeddings | |

**User's choice:** pgvector in existing PostgreSQL

| Option | Description | Selected |
|--------|-------------|----------|
| Per revision | Each revision gets its own chunk rows, deleted on re-ingestion | ✓ |
| Per project | One index per project, overwritten on re-ingestion | |

**User's choice:** Per revision (INDEX-03 compliant)

| Option | Description | Selected |
|--------|-------------|----------|
| Same DB, same schema | story_chunk table in storyteller DB | ✓ |
| Same DB, separate schema | storyteller_vectors schema | |

**User's choice:** Same DB, same schema

| Option | Description | Selected |
|--------|-------------|----------|
| HNSW | Fast approximate NN search, better recall, pgvector 0.5+ | ✓ |
| IVFFlat | Older approach, requires upfront tuning | |

**User's choice:** HNSW

| Option | Description | Selected |
|--------|-------------|----------|
| FastAPI endpoint | POST /api/projects/{id}/retrieval/search | ✓ |
| Internal Python function only | No HTTP endpoint, Phase 10 imports directly | |

**User's choice:** FastAPI HTTP endpoint

---

## Embedding model

| Option | Description | Selected |
|--------|-------------|----------|
| Ollama (local) | Already running for extraction, offline, zero cost | |
| OpenAI text-embedding-3-small | Higher quality, cloud dependency | |
| Switchable | Ollama default, OpenAI opt-in via env var | ✓ |

**User's choice:** Switchable — the user explicitly wants to test with Ollama locally and run with OpenAI in production without code changes.

| Option | Description | Selected |
|--------|-------------|----------|
| Ollama | Consistent with local-first extraction principle | ✓ |
| OpenAI | Requires API key in all environments | |

**User's choice:** Ollama as default

| Option | Description | Selected |
|--------|-------------|----------|
| nomic-embed-text | 768-dim, fast, strong for prose | ✓ |
| mxbai-embed-large | 1024-dim, higher quality, slower | |
| Claude decides | Let planner pick | |

**User's choice:** nomic-embed-text

| Option | Description | Selected |
|--------|-------------|----------|
| Hard-fail re-ingestion | Error if provider changes between revisions | ✓ |
| Store provider per row | Safe by isolation, no hard fail | |
| Claude decides | | |

**User's choice:** Hard-fail if embedding provider changes

| Option | Description | Selected |
|--------|-------------|----------|
| Env vars + config file (EmbeddingConfig) | STORYTELLER_EMBEDDING_PROVIDER/MODEL/BASE_URL | ✓ |
| Same config as extraction | Reuse ExtractionConfig | |

**User's choice:** Separate EmbeddingConfig with env vars

| Option | Description | Selected |
|--------|-------------|----------|
| Separate (developer runs Ollama) | No docker change | |
| Add Ollama to docker-compose | Self-contained stack | ✓ |

**User's choice:** Add Ollama to docker-compose

| Option | Description | Selected |
|--------|-------------|----------|
| Both extraction + embeddings | One Ollama container for everything | ✓ |
| Embeddings only | Separate container from extraction Ollama | |

**User's choice:** One Ollama container serving both extraction LLM and embedding model

---

## Chunking strategy

| Option | Description | Selected |
|--------|-------------|----------|
| LlamaIndex SentenceSplitter | Sentence-boundary splits, 512 tokens, 64 overlap | ✓ |
| Paragraph / section boundaries | Natural story structure, variable chunk size | |
| Fixed character chunks | Simple, hurts retrieval quality | |

**User's choice:** LlamaIndex SentenceSplitter

| Option | Description | Selected |
|--------|-------------|----------|
| Configurable via env vars | STORYTELLER_CHUNK_SIZE / STORYTELLER_CHUNK_OVERLAP | ✓ |
| Hardcoded to defaults | Simpler, can tune in Phase 10 | |

**User's choice:** Configurable via env vars (defaults 512/64)

| Option | Description | Selected |
|--------|-------------|----------|
| Yes — store section metadata | char_offset, chunk_index, section_label | ✓ |
| No — plain text only | Simpler schema | |

**User's choice:** Store section metadata for evidence linking

---

## Phase 9 / Phase 10 boundary

| Option | Description | Selected |
|--------|-------------|----------|
| Index-only — extraction unchanged | Clean boundary, Phase 10 handles extraction wiring | |
| Quick win — also swap extraction to use chunks | Phase 9 does index + chunked extraction | ✓ |

**User's choice:** Phase 9 does the index AND wires retrieved chunks into extraction as a quick win.

| Option | Description | Selected |
|--------|-------------|----------|
| Chunked context window | Top-K retrieved chunks per record type replace full text | ✓ |
| Augment existing prompt | Prepend chunks to full text | |

**User's choice:** Chunked context window — retrieve top-K chunks per record type, use as sole extraction context.

| Option | Description | Selected |
|--------|-------------|----------|
| Chunked with fallback to full-text | If indexing fails, fall back to full-text extraction | ✓ |
| Always chunked — no fallback | Require indexing for extraction | |

**User's choice:** Chunked when index exists, fall back to full-text if indexing fails.

| Option | Description | Selected |
|--------|-------------|----------|
| normalize → index → retrieve → extract | Sequential, index first | ✓ |
| Index and extract in parallel | Faster but extraction can't use index | |

**User's choice:** Sequential — normalize → index → retrieve → extract

| Option | Description | Selected |
|--------|-------------|----------|
| Phase 10 wraps Phase 9 in LangChain chains + LangSmith | Retrieval logic stays in Phase 9 | ✓ |
| Phase 10 fully replaces Phase 9 extraction wiring | Clean LangChain ownership | |

**User's choice:** Phase 10 adds LangChain/LangSmith on top of Phase 9's retrieval — does not rewrite it.

---

## Claude's Discretion

- Exact `story_chunk` SQL schema details (column constraints, index creation params)
- Section/chapter label detection heuristic
- Top-K value for retrieval-backed extraction (suggested default: 10)
- Whether to store `embedding_provider` + `embedding_model` on each chunk row
- Whether to use per-record-type retrieval queries or a single combined query

## Deferred Ideas

- Streaming retrieval to frontend
- Per-character / per-event scoped retrieval queries
- Multi-story semantic comparison across projects
