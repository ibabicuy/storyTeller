---
phase: 9
slug: story-indexing-with-llamaindex
status: complete
nyquist_compliant: true
wave_0_complete: true
created: 2026-04-20
---

# Phase 9 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.4 |
| **Config file** | `services/api/pyproject.toml` → `[tool.pytest.ini_options]` |
| **Quick run command** | `cd services/api && python -m pytest tests/services/test_indexing_service.py -x -q` |
| **Full suite command** | `cd services/api && python -m pytest tests/ -x -q` |
| **Estimated runtime** | ~15 seconds |

---

## Sampling Rate

- **After every task commit:** Run `cd services/api && python -m pytest tests/services/test_indexing_service.py -x -q`
- **After every plan wave:** Run `cd services/api && python -m pytest tests/ -x -q`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 15 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 09-01-01 | 01 | 1 | INDEX-01 | — | N/A | unit | `pytest tests/services/test_indexing_service.py::test_embedding_config_defaults -x -q` | ✅ | ✅ green |
| 09-01-02 | 01 | 1 | INDEX-01 | — | N/A | unit | `pytest tests/services/test_indexing_service.py::test_index_story_chunks_text -x -q` | ✅ | ✅ green |
| 09-01-03 | 01 | 1 | INDEX-01 | — | N/A | unit | `pytest tests/services/test_indexing_service.py::test_chunk_metadata -x -q` | ✅ | ✅ green |
| 09-01-04 | 01 | 1 | INDEX-01 | — | N/A | unit | `pytest tests/services/test_indexing_service.py::test_dimension_mismatch_raises -x -q` | ✅ | ✅ green |
| 09-01-05 | 01 | 1 | INDEX-01 | — | N/A | unit | `pytest tests/services/test_indexing_service.py::test_fallback_on_embedding_failure -x -q` | ✅ | ✅ green |
| 09-02-01 | 02 | 2 | INDEX-02 | — | N/A | integration | `pytest tests/api/test_retrieval.py::test_search_endpoint_returns_results -x -q` | ✅ | ✅ green |
| 09-02-02 | 02 | 2 | INDEX-02 | — | N/A | integration | `pytest tests/api/test_retrieval.py::test_search_endpoint_no_index_returns_404 -x -q` | ✅ | ✅ green |
| 09-03-01 | 03 | 3 | INDEX-03 | — | N/A | unit | `pytest tests/services/test_indexing_service.py::test_reingestion_cleans_old_chunks -x -q` | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `services/api/tests/services/test_indexing_service.py` — stubs for INDEX-01 and INDEX-03 unit tests (all embedding calls mocked with `unittest.mock.patch`)
- [ ] `services/api/tests/api/test_retrieval.py` — stubs for INDEX-02 retrieval endpoint tests (PGVectorStore mocked)
- [ ] `services/api/tests/services/__init__.py` — module init if directory is new

### Mock Strategy

All embedding calls must be mocked (Ollama unavailable in CI):

```python
# tests/services/test_indexing_service.py pattern
from unittest.mock import patch
import pytest

@pytest.fixture()
def mock_ollama_embedding():
    with patch("llama_index.embeddings.ollama.OllamaEmbedding.get_text_embedding_batch") as m:
        m.return_value = [[0.1] * 768] * 10
        yield m
```

PGVectorStore must be mocked to avoid real DB connections in unit tests.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Ollama container pulls nomic-embed-text on startup | INDEX-01 | Requires docker-compose stack with real Ollama | `docker compose up ollama` → `docker logs storyteller-ollama` → confirm "pull complete: nomic-embed-text" |
| End-to-end: ingest story → index created → retrieval returns results | INDEX-01 + INDEX-02 | Requires full stack with live pgvector + Ollama | Create project, trigger processing, POST /api/projects/{id}/retrieval/search, verify non-empty results |
| Re-ingestion cleans old chunks from PG | INDEX-03 | Requires full stack | Run ingestion twice, verify story_chunk_* table count matches latest revision only |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 15s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** 2026-04-21 — Phase 9 validation complete. All INDEX-01, INDEX-02, INDEX-03 tests passing (63 passed, 0 failed). Migration 0002_story_indexing applied to live pgvector/pgvector:pg18 DB. Docker compose valid. Full pytest suite green.
