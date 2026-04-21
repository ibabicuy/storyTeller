---
phase: 09-story-indexing-with-llamaindex
reviewed: 2026-04-21T00:00:00Z
depth: standard
files_reviewed: 16
files_reviewed_list:
  - docker-compose.yml
  - services/api/alembic/versions/0002_story_indexing.py
  - services/api/app/api/retrieval.py
  - services/api/app/db/models.py
  - services/api/app/main.py
  - services/api/app/services/indexing/__init__.py
  - services/api/app/services/indexing/base.py
  - services/api/app/services/indexing/chunker.py
  - services/api/app/services/indexing/config.py
  - services/api/app/services/indexing/ollama_provider.py
  - services/api/app/services/indexing/openai_provider.py
  - services/api/app/services/indexing/service.py
  - services/api/app/services/ingestion_pipeline.py
  - services/api/pyproject.toml
  - services/api/tests/api/test_retrieval.py
  - services/api/tests/services/test_indexing_service.py
findings:
  critical: 1
  warning: 5
  info: 4
  total: 10
status: issues_found
---

# Phase 09: Code Review Report

**Reviewed:** 2026-04-21T00:00:00Z
**Depth:** standard
**Files Reviewed:** 16
**Status:** issues_found

## Summary

This phase introduces LlamaIndex-based story chunking, embedding, and retrieval over pgvector. The implementation is well-structured overall: the provider abstraction, D-10 cross-revision mismatch guard, and fallback-to-full-text path are all sound design decisions. The migration and model changes are consistent.

One critical issue was found: the retrieval endpoint crashes with an unhandled `KeyError` when `STORYTELLER_DATABASE_URL` is not set, unlike every other path in the codebase which uses `os.environ.get()`. Five warnings were found covering an unchecked list index access, a misleading catch-all error message, an incomplete Protocol definition, unhandled `ValueError` in config parsing, and `pytest` appearing as a runtime dependency. Four informational items cover code duplication, misleading comments, a hardcoded dev safety flag in docker-compose, and a raw-SQL f-string with low-but-nonzero injection surface.

---

## Critical Issues

### CR-01: `KeyError` crash when `STORYTELLER_DATABASE_URL` is unset in retrieval endpoint

**File:** `services/api/app/api/retrieval.py:96`
**Issue:** `os.environ["STORYTELLER_DATABASE_URL"]` raises an unhandled `KeyError` if the environment variable is absent. Every other callsite in the codebase (e.g., `ingestion_pipeline.py:82`) uses `os.environ.get(...)` with a fallback. The KeyError propagates past the `except EmbeddingError` handler (line 118) and the `except Exception` handler on line 124 only catches it inside the `try` block, but the `os.environ["..."]` call is *outside* that block (line 96 precedes the `try` on line 98). This means the unhandled exception surfaces as a raw 500 with no structured error response.

**Fix:**
```python
db_url = os.environ.get("STORYTELLER_DATABASE_URL")
if not db_url:
    logger.error("STORYTELLER_DATABASE_URL is not set")
    raise HTTPException(status_code=503, detail="Database configuration missing.")
```
Or move the `os.environ["STORYTELLER_DATABASE_URL"]` call inside the `try` block so it is caught by the existing `except Exception` handler.

---

## Warnings

### WR-01: Unchecked index access on `source_documents[0]` may raise misleading `IndexError`

**File:** `services/api/app/services/ingestion_pipeline.py:70`
**Issue:** `source_document = run.project.source_documents[0]` is called without verifying the list is non-empty. If a `ProcessingRun` is created for a project with no source documents (possible via race condition or data corruption), this raises an `IndexError`. That exception falls through to the catch-all `except Exception` handler on line 209, which sets `error_summary` to "Processing failed while normalizing the source document." — a misleading message for what is actually a missing-document error.

**Fix:**
```python
if not run.project.source_documents:
    raise NormalizationError(
        "No source document found for this processing run.",
        detail="Project has no source documents attached.",
    )
source_document = run.project.source_documents[0]
```

### WR-02: Catch-all `except Exception` error message is inaccurate for non-normalization failures

**File:** `services/api/app/services/ingestion_pipeline.py:209-212`
**Issue:** The final `except Exception` handler emits the summary "Processing failed while normalizing the source document." However, this handler catches *any* untyped exception from the entire pipeline — including failures in `_create_processing_revision`, `extract_narrative_records`, `persist_extraction_result`, and `complete_run`. The message is only accurate for the normalization stage and will mislead operators debugging extraction or persistence failures.

**Fix:**
```python
except Exception as exc:
    summary = "Processing failed due to an unexpected internal error."
    fail_run(session, run.id, error_summary=summary, error_detail=str(exc))
    ...
```

### WR-03: `EmbeddingProvider` Protocol is missing `get_llama_embed_model` — incomplete type contract

**File:** `services/api/app/services/indexing/base.py:12-14`
**Issue:** The `EmbeddingProvider` Protocol only declares `provider_name`. Both concrete implementations (`OllamaEmbeddingProvider`, `OpenAIEmbeddingProvider`) also implement `get_llama_embed_model`, which is called in `service.py:79`, `service.py:119`, and `retrieval.py:100`. Because the Protocol does not declare this method, type checkers (mypy, pyright) will not verify that a new provider implementation provides it, allowing a missing-method bug to slip through silently at runtime.

**Fix:**
```python
from typing import Protocol, Any

class EmbeddingProvider(Protocol):
    @property
    def provider_name(self) -> str: ...

    def get_llama_embed_model(self, config: "EmbeddingConfig") -> Any: ...
```

### WR-04: `ValueError` not handled when integer env vars contain non-numeric values

**File:** `services/api/app/services/indexing/config.py:49-50`
**Issue:** `int(os.getenv("STORYTELLER_CHUNK_SIZE", "512"))` and `int(os.getenv("STORYTELLER_CHUNK_OVERLAP", "64"))` will raise a bare `ValueError` if the environment variable is set to a non-integer string (e.g., `STORYTELLER_CHUNK_SIZE=auto`). This causes an unhandled exception at application startup or first use rather than a clear configuration error.

**Fix:**
```python
def _parse_int_env(name: str, default: int) -> int:
    raw = os.getenv(name, str(default))
    try:
        return int(raw)
    except ValueError:
        raise ValueError(
            f"Environment variable {name} must be an integer, got: {raw!r}"
        ) from None

# then in load_embedding_config():
chunk_size=_parse_int_env("STORYTELLER_CHUNK_SIZE", 512),
chunk_overlap=_parse_int_env("STORYTELLER_CHUNK_OVERLAP", 64),
```

### WR-05: `pytest` listed as a runtime production dependency

**File:** `services/api/pyproject.toml:13`
**Issue:** `pytest>=8.4,<8.5` is in the `[project.dependencies]` (runtime) section rather than `[project.optional-dependencies].dev`. This installs pytest into the production Docker image, unnecessarily increasing image size and attack surface.

**Fix:**
```toml
[project.dependencies]
# remove pytest from here

[project.optional-dependencies]
dev = [
  "pytest>=8.4,<8.5",
  "python-lsp-server>=1.12,<2",
]
```

---

## Info

### IN-01: `_revision_table_name` is duplicated between `retrieval.py` and `service.py`

**File:** `services/api/app/api/retrieval.py:71-72` and `services/api/app/services/indexing/service.py:36-38`
**Issue:** The same function body (`f"story_chunk_{revision_id.replace('-', '_')}"`) appears identically in both files. If the naming convention changes, both must be updated in sync.

**Fix:** Export `_revision_table_name` from `service.py` (rename without leading underscore if needed) and import it in `retrieval.py`:
```python
# service.py
def revision_table_name(revision_id: str) -> str:
    return f"story_chunk_{revision_id.replace('-', '_')}"

# retrieval.py
from app.services.indexing.service import revision_table_name
```

### IN-02: `allow_paid` comment says "explicit opt-in" but the mechanism is just the provider env var

**File:** `services/api/app/services/indexing/config.py:44`
**Issue:** `allow_paid = provider == "openai"  # OpenAI requires explicit opt-in via env` — the comment implies a separate opt-in flag but the implementation derives `allow_paid` purely from the provider name. Any operator who sets `STORYTELLER_EMBEDDING_PROVIDER=openai` automatically satisfies the `allow_paid_provider=True` requirement. This is not a bug (the guard still functions as a circuit-breaker for the default ollama path), but the comment is misleading.

**Fix:** Update the comment:
```python
# allow_paid is derived from provider selection: choosing openai IS the opt-in.
allow_paid = provider == "openai"
```

### IN-03: Raw SQL f-string in `drop_revision_index` has nonzero injection surface

**File:** `services/api/app/services/indexing/service.py:148-149`
**Issue:** `conn.execute(sa.text(f'DROP TABLE IF EXISTS "{table_name}" CASCADE'))` constructs the table name via f-string. Currently `revision_id` is always a UUID string (safe), but if the call site ever changes to accept non-UUID identifiers, this would be an injection vector. Using `sa.text` with an f-string bypasses SQLAlchemy's parameterization.

**Fix:** Add an explicit UUID-format validation guard before constructing the table name:
```python
import re
_UUID_RE = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.IGNORECASE)

def drop_revision_index(*, db_url: str, revision_id: str) -> None:
    if not _UUID_RE.match(revision_id):
        raise ValueError(f"revision_id must be a UUID, got: {revision_id!r}")
    ...
```

### IN-04: `STORYTELLER_DEV_AUTO_RESET_SCHEMA` hardcoded to `"1"` in docker-compose

**File:** `docker-compose.yml:28`
**Issue:** `STORYTELLER_DEV_AUTO_RESET_SCHEMA: "1"` is committed in the compose file. While this is a dev-only compose, if this file were adapted for staging/CI without stripping that flag, the schema would be wiped on startup. There is no warning in the compose file that this flag is destructive.

**Fix:** Add a comment:
```yaml
# WARNING: auto-resets DB schema on startup — dev-only, never use in staging/prod
STORYTELLER_DEV_AUTO_RESET_SCHEMA: "1"
```

---

_Reviewed: 2026-04-21T00:00:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
