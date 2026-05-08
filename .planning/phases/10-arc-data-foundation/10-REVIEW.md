---
phase: 10-arc-data-foundation
reviewed: 2026-05-08T00:00:00Z
depth: standard
files_reviewed: 5
files_reviewed_list:
  - services/api/alembic/versions/0003_arc_data_foundation.py
  - services/api/app/db/models.py
  - services/api/app/services/arc_extraction.py
  - services/api/app/services/ingestion_pipeline.py
  - services/api/tests/services/test_arc_extraction.py
findings:
  critical: 0
  warning: 3
  info: 3
  total: 6
status: issues_found
---

# Phase 10: Code Review Report

**Reviewed:** 2026-05-08T00:00:00Z
**Depth:** standard
**Files Reviewed:** 5
**Status:** issues_found

## Summary

Phase 10 adds the `story_arc` and `story_arc_event` tables, a `chronological_order` column on `narrative_record`, and the arc extraction service with heuristic and LLM-backed groupers. The migration and ORM models are clean with no schema correctness issues. The ingestion pipeline integration is properly guarded as non-fatal. Three warnings were found: a heuristic grouper edge-case bug that produces fewer arcs than expected for certain event counts, a silent data-loss path in the LLM grouper when events share canonical names, and an unguarded index access in the pipeline. Three info-level items cover a missing null guard in a test helper, an untyped function parameter, and an unorthodox test lambda.

## Warnings

### WR-01: Heuristic grouper absorbs all events into one arc when `remaining < 3`

**File:** `services/api/app/services/arc_extraction.py:50-72`

**Issue:** When `len(events)` is between `WINDOW+1` and `WINDOW+2` (e.g., 6 or 7 events with `WINDOW=5`), `remaining` is 1 or 2 on the first iteration, which satisfies `0 < remaining < 3`. The code then sets `chunk = events[i:]` (absorbing all events into the first arc) and immediately breaks. This means 6 events produce **1 arc** instead of the expected 2 arcs. The test `test_heuristic_grouper_produces_arc_rows` passes only because it asserts `arc_count >= 1`, masking this behavior.

The absorption guard is meant to prevent a *trailing* chunk smaller than 3, but it fires on the *first* iteration for these event counts.

**Fix:** Only absorb the remainder into the current chunk when the current chunk is *not* the first chunk, or restructure to check whether the trailing group would be undersized after all full windows are consumed:

```python
# Move the absorption check to apply only when i > 0 (not the very first window)
# OR: compute upfront which windows need merging.

while i < len(events):
    chunk = events[i : i + window]
    remaining = len(events) - (i + window)
    # Only absorb a short trailing group — never collapse from the first window
    if 0 < remaining < 3 and i > 0:
        chunk = events[i:]
    # ... rest unchanged
    i += len(chunk)
    if 0 < remaining < 3 and i > 0:
        break
```

Alternatively, pre-compute the split points before the loop so the absorption logic is explicit and testable.

---

### WR-02: LLM grouper silently drops events with duplicate `canonical_name`

**File:** `services/api/app/services/arc_extraction.py:161-162`

**Issue:** The `name_to_event` dict is built with `{e.canonical_name: e for e in events}`. If two `NarrativeRecord` rows share the same `canonical_name`, the second silently overwrites the first. Any arc that references the first event's name via the LLM response will receive the second event's object instead, and the first event will never appear in any arc — its `chronological_order` may also be left unset (the fallback at line 247-249 covers it for the `all_chrono` dict, but the event will be absent from all arc memberships).

**Fix:** Deduplicate by falling back to a list-of-events per name, or use the record's UUID in the LLM prompt and match on UUID rather than name:

```python
# Option A: warn and keep first occurrence
name_to_event: dict[str, NarrativeRecord] = {}
for e in events:
    if e.canonical_name in name_to_event:
        logger.warning(
            "Duplicate canonical_name %r for events %s and %s; second will be ignored in LLM arc matching.",
            e.canonical_name, name_to_event[e.canonical_name].id, e.id,
        )
    else:
        name_to_event[e.canonical_name] = e
```

Long-term, include the event UUID in the prompt so matching is unambiguous.

---

### WR-03: Unguarded index access on `source_documents[0]`

**File:** `services/api/app/services/ingestion_pipeline.py:71`

**Issue:** `source_document = run.project.source_documents[0]` raises `IndexError` when a project has no source documents. The exception is caught by the bare `except Exception` at line 225, which reports the misleading message "Processing failed while normalizing the source document" with no indication that the document was missing entirely.

**Fix:** Add an explicit guard before the try block:

```python
if not run.project.source_documents:
    fail_run(
        session,
        run.id,
        error_summary="No source document attached to project.",
        error_detail="project.source_documents is empty",
    )
    return IngestionPipelineResult(
        run_id=run.id,
        stage="failed",
        adapter_name=None,
        error_summary="No source document attached to project.",
    )
source_document = run.project.source_documents[0]
```

---

## Info

### IN-01: Test helper `_create_project_with_revision` does not assert revision is non-None

**File:** `services/api/tests/services/test_arc_extraction.py:58-59`

**Issue:** `revision = session.query(ProjectRevision).filter_by(project_id=project.id).first()` returns `None` if `create_project` does not automatically create a revision. If this happens, the subsequent `revision.id` raises `AttributeError`, causing all dependent tests to fail with an opaque traceback rather than a meaningful assertion error.

**Fix:**
```python
revision = session.query(ProjectRevision).filter_by(project_id=project.id).first()
assert revision is not None, "create_project must create an initial revision"
return project.id, revision.id
```

---

### IN-02: `_create_processing_revision` has an untyped `project_id` parameter

**File:** `services/api/app/services/ingestion_pipeline.py:239`

**Issue:** The `project_id` parameter is declared without a type annotation while all other parameters in the same function are typed. This is inconsistent with the rest of the module and suppresses type-checker coverage.

**Fix:**
```python
def _create_processing_revision(
    session: Session,
    *,
    project_id: UUID,   # add type annotation
    run_kind: str,
    media_type: str,
) -> ProjectRevision:
```

---

### IN-03: Unorthodox generator-throw pattern used to raise in test lambda

**File:** `services/api/tests/services/test_arc_extraction.py:257`

**Issue:** `lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("arc extraction failed"))` uses a generator's deprecated `.throw()` method to raise from a lambda. This pattern is obscure, was deprecated for external use in Python 3.12, and will confuse readers.

**Fix:** Replace with a named stub function for clarity:
```python
def _raise_arc_error(*args, **kwargs):
    raise RuntimeError("arc extraction failed")

monkeypatch.setattr(
    "app.services.ingestion_pipeline.extract_and_persist_arcs",
    _raise_arc_error,
)
```

---

_Reviewed: 2026-05-08T00:00:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
