# Phase 10: Arc Data Foundation - Research

**Researched:** 2026-05-07
**Domain:** SQLAlchemy models, Alembic migrations, ingestion pipeline extension, LLM extraction (Ollama), heuristic arc grouping
**Confidence:** HIGH

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| ARC-01 | System extracts narrative arcs from story events during processing using LLM | Ingestion pipeline hook point identified; Ollama extraction pattern verified in codebase; heuristic-first strategy with LLM gated behind env flag documented |
| ARC-03 | Events can belong to multiple arcs simultaneously | `story_arc_event` join table design with composite PK; no model constraint prevents this; standard many-to-many pattern in existing codebase |
| ARC-08 | System extracts chronological ordering from story events during processing (time markers, dates, relative in-world positioning) | `chronological_order` column added to `narrative_record` for record_type='event'; extracted alongside arc extraction after event persistence |

</phase_requirements>

---

## Summary

Phase 10 adds arc data infrastructure to the existing ingestion pipeline. The codebase already has all the patterns needed — SQLAlchemy 2.0 declarative models, Alembic raw-SQL migrations, and an Ollama HTTP extraction provider. No new libraries are required.

The three deliverables are: (1) a migration adding `story_arc`, `story_arc_event`, and `chronological_order` to the schema; (2) SQLAlchemy model classes for those tables; and (3) an arc extraction service wired into `execute_processing_run()` after `persist_extraction_result()` completes. The extraction strategy uses a heuristic grouper by default, with an LLM grouper gated behind `STORYTELLER_ARC_EXTRACTION=llm`.

Events in the existing schema are `NarrativeRecord` rows with `record_type='event'`. There is no dedicated `story_event` table — events live in `narrative_record`. The `chronological_order` column must be added to `narrative_record` (nullable, Integer or Float) and populated during arc extraction by parsing time markers from each event's `summary` and `attributes_json`.

**Primary recommendation:** Extend `narrative_record` with a nullable `chronological_order` column; add `story_arc` + `story_arc_event` tables; wire a new `arc_extraction` service into the pipeline after `persist_extraction_result()`.

---

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| SQLAlchemy | 2.0.49 (pinned in pyproject.toml) | ORM model definitions, typed mapped columns | Already the project ORM [VERIFIED: pyproject.toml] |
| Alembic | 1.18.x (pinned in pyproject.toml) | Schema migrations via raw SQL `op.execute()` / `op.create_table()` | Already the project migration tool [VERIFIED: pyproject.toml] |
| Pydantic v2 | (transitive via FastAPI) | Response/input type validation; used in existing extraction types | Already used in ExtractionEnvelope, ExtractionConfig [VERIFIED: codebase] |
| ollama (HTTP via urllib) | N/A — calls Ollama REST directly | LLM arc extraction when env flag set | Pattern used in OllamaExtractionProvider [VERIFIED: ollama_provider.py] |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pytest | 8.4.x (pinned) | Unit and integration tests | All new service logic needs pytest tests mirroring existing pattern |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Heuristic grouper (default) | LLM grouper | Heuristic is deterministic, fast, no Ollama dependency at test time; LLM grouper is richer but adds latency and requires a running model — gated behind env flag per STATE.md decision |
| Raw SQL in migration | Alembic autogenerate | Project uses explicit raw-SQL migrations only; autogenerate not used [VERIFIED: all 3 migration files] |

**Installation:** No new packages required. All dependencies already in pyproject.toml.

---

## Architecture Patterns

### Existing Model Layout (verified)
```
narrative_record           # characters, events, locations, orgs — record_type discriminates
  id (UUID PK)
  project_id (FK project)
  project_revision_id (FK project_revision, nullable)
  record_type              # 'character' | 'event' | 'location' | 'organization'
  canonical_name
  summary
  attributes_json (JSONB)
  chronological_order      # NEW: nullable Integer — populated for record_type='event'
  created_at / updated_at

story_arc                  # NEW table
  id (UUID PK)
  project_id (FK project, CASCADE)
  name
  description (nullable)
  origin                   # 'extracted' | 'manual' — CHECK constraint
  created_at / updated_at

story_arc_event            # NEW join table
  arc_id (FK story_arc, CASCADE)
  event_id (FK narrative_record, CASCADE)
  PRIMARY KEY (arc_id, event_id)
```

### Pattern 1: SQLAlchemy 2.0 Mapped Column (project standard)
**What:** All models use `Mapped[T]` + `mapped_column()` with `DeclarativeBase`. CheckConstraints and UniqueConstraints live in `__table_args__`.
**When to use:** All new model classes must follow this pattern exactly.
**Example:**
```python
# Source: services/api/app/db/models.py (verified)
from sqlalchemy import CheckConstraint, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

class StoryArc(Base, TimestampMixin):
    __tablename__ = "story_arc"
    __table_args__ = (
        CheckConstraint(
            "origin in ('extracted', 'manual')",
            name="ck_story_arc_origin",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    origin: Mapped[str] = mapped_column(Text, default="extracted")

    project: Mapped["Project"] = relationship(back_populates="story_arcs")
    arc_events: Mapped[list["StoryArcEvent"]] = relationship(
        back_populates="arc", cascade="all, delete-orphan"
    )
```

### Pattern 2: Join Table Without Surrogate PK (story_arc_event)
**What:** Many-to-many join table with composite PK (arc_id, event_id). No TimestampMixin needed.
**When to use:** `story_arc_event` — an event can belong to multiple arcs simultaneously (ARC-03).
**Example:**
```python
# Source: derived from existing EvidenceLink pattern in models.py (VERIFIED: pattern observed)
class StoryArcEvent(Base):
    __tablename__ = "story_arc_event"

    arc_id: Mapped[UUID] = mapped_column(
        ForeignKey("story_arc.id", ondelete="CASCADE"), primary_key=True
    )
    event_id: Mapped[UUID] = mapped_column(
        ForeignKey("narrative_record.id", ondelete="CASCADE"), primary_key=True
    )

    arc: Mapped["StoryArc"] = relationship(back_populates="arc_events")
    event: Mapped["NarrativeRecord"] = relationship()
```

### Pattern 3: Alembic Migration Style (project standard)
**What:** All migrations use explicit `op.create_table()` or `op.execute()` raw SQL. NEVER autogenerate. Use `postgresql.UUID(as_uuid=True)` for PK columns. Use `sa.text("now()")` for server defaults. Follow naming convention: `ck_<table>_<constraint>`, `ix_<column_label>`, `uq_<table>_<col>`.
**When to use:** All schema changes in Phase 10.
**Example structure:**
```python
# Source: services/api/alembic/versions/0002_manual_curation_foundation.py (verified)
revision = "0003_arc_data_foundation"
down_revision = "0002_story_indexing"
branch_labels = None
depends_on = None

def upgrade() -> None:
    # 1. Add chronological_order to narrative_record
    op.add_column(
        "narrative_record",
        sa.Column("chronological_order", sa.Integer(), nullable=True),
    )
    op.create_index("ix_narrative_record_chronological_order", "narrative_record", ["chronological_order"])

    # 2. Create story_arc table
    op.create_table("story_arc", ...)

    # 3. Create story_arc_event join table
    op.create_table("story_arc_event", ...)
```

### Pattern 4: Pipeline Hook Point
**What:** `execute_processing_run()` in `ingestion_pipeline.py` is the orchestrator. New steps are added after `persist_extraction_result()`, before `complete_run()`.
**When to use:** Arc extraction runs after events are in the DB — it reads `NarrativeRecord` rows of type 'event' for the current revision.
**Example:**
```python
# Source: services/api/app/services/ingestion_pipeline.py (verified)
persist_extraction_result(session, project_id=..., project_revision_id=revision.id, ...)

# --- NEW: Arc extraction step ---
extract_and_persist_arcs(session, project_id=run.project_id, revision_id=revision.id)

complete_run(session, run.id, active_revision=revision)
```

### Pattern 5: Heuristic Arc Grouper Logic
**What:** Default grouper (no Ollama dependency). Groups consecutive events into arcs based on structural signals: chapter boundaries (`chapter_label` from `SourceSpan`), significant time-gap markers in summaries, or fixed-window fallback (e.g., every N events = one arc).
**When to use:** Always; LLM grouper only used when `STORYTELLER_ARC_EXTRACTION=llm`.
**Note:** The heuristic grouper must produce named arcs (e.g., "Arc 1", "Arc 2" or derived from chapter labels). It must also populate `chronological_order` on each event — a monotonically increasing integer derived from event position in text or from time-marker regex parsing of the event summary.

### Pattern 6: Arc Re-extraction Safety
**What:** Before writing new arcs, delete only `origin='extracted'` rows for the project. `origin='manual'` arcs are never touched.
**When to use:** Every call to `extract_and_persist_arcs()` on re-processing.
**Implementation:**
```python
# Source: STATE.md decision (VERIFIED: STATE.md Decisions section)
session.execute(
    delete(StoryArc)
    .where(StoryArc.project_id == project_id)
    .where(StoryArc.origin == "extracted")
)
```

### Anti-Patterns to Avoid
- **LLM provider called during heuristic path:** The heuristic grouper must never call Ollama. If `STORYTELLER_ARC_EXTRACTION != 'llm'`, no HTTP call is made.
- **Deleting manual arcs on re-run:** The `origin` field enforces this — `DELETE WHERE origin='extracted'` only.
- **Boundary enforcement in the prompt:** STATE.md explicitly says boundary enforcement is a hard SQL WHERE on `chronological_order`, not prompt-only. Do not rely on LLM to respect boundaries.
- **Storing `chronological_order` in attributes_json:** It must be a real SQL column for Phase 13's hard WHERE clause to work efficiently.
- **Adding `story_arc` relationship to `Project` model without also adding it to the migration's `project` cascade:** Keep model and migration in sync.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Time-marker parsing | Custom NLP pipeline | Regex on event summary + integer sequence fallback | Events already have summaries; complex NLP overkill for chronological_order which only needs relative ordering |
| Many-to-many tracking | Custom association logic | Composite PK join table (story_arc_event) | SQLAlchemy handles cascade delete; referential integrity is DB-enforced |
| Re-run idempotency | Complex diff logic | DELETE WHERE origin='extracted' + INSERT fresh | Simpler, correct, matches pattern decision in STATE.md |

---

## Current Schema — Verified State

The following tables exist in the current codebase [VERIFIED: models.py + all 3 migration files]:

| Table | Relevant to Phase 10 |
|-------|---------------------|
| `project` | Parent — story_arc FKs here |
| `narrative_record` | Events live here (record_type='event'); needs `chronological_order` column |
| `project_revision` | Arc extraction reads events for current revision only |
| `source_span` | Has `chapter_label` — useful for heuristic arc boundary detection |
| `curated_record` | Irrelevant to Phase 10 |
| `evidence_link` | Irrelevant to Phase 10 |

**No existing arc-like structures or `origin` fields** exist in the current schema [VERIFIED: models.py full scan]. The `origin` field is net-new.

**No `story_event` table** — events are `NarrativeRecord` rows with `record_type='event'` [VERIFIED: models.py, types.py].

**No `chronological_order` field** exists anywhere yet [VERIFIED: models.py full scan].

---

## Event Records — What's Available for Extraction

When arc extraction runs, it queries `NarrativeRecord` for the current revision:
- `canonical_name` — event name (e.g., "The Battle of Helm's Deep")
- `summary` — free-text description (source for time-marker regex)
- `attributes_json` — arbitrary LLM-extracted key-value pairs; may contain `date`, `time`, `chapter`, `participants`, etc. — not guaranteed

For heuristic `chronological_order`: use row insertion order (sequence of events as they appear in extraction output, which mirrors narrative order) as a proxy for both narrative and chronological order initially. Phase 13 needs chronological_order to be a real SQL INTEGER, not null — so the heuristic must assign a value for every event even when no explicit time marker exists.

For LLM `chronological_order`: prompt the LLM with the full list of extracted events and ask it to assign a relative ordering (integers 1..N) based on in-world time markers in each summary.

---

## Ingestion Pipeline — Hook Point Verified

```
execute_processing_run()
  1. normalize (adapter.normalize)
  2. mark_run_stage 'indexing'
  3. _create_processing_revision()
  4. index_story() — LlamaIndex PGVectorStore
  5. retrieve_context_for_extraction()
  6. mark_run_stage 'extracting'
  7. extract_narrative_records() — Ollama LLM → NarrativeRecord rows
  8. persist_extraction_result()          ← events are in DB here
  9. [NEW] extract_and_persist_arcs()     ← Phase 10 inserts here
 10. complete_run()
 11. drop_revision_index() (old revision cleanup)
```

[VERIFIED: ingestion_pipeline.py full read]

The new step at position 9 receives `(session, project_id, revision_id)`. It reads all `NarrativeRecord` rows with `record_type='event'` and `project_revision_id=revision_id`, runs the grouper, and writes `story_arc` + `story_arc_event` rows plus updates `chronological_order` on each event record.

---

## LLM Extraction Pattern (for LLM grouper path)

The existing Ollama provider uses the synchronous `urllib` HTTP client (`/api/generate` endpoint with `format: "json"`). The arc extraction LLM path should follow the same pattern — **not** `ollama.AsyncClient` (not installed; the codebase uses raw urllib) [VERIFIED: ollama_provider.py].

```python
# Source: services/api/app/services/extraction/ollama_provider.py (verified)
payload = json.dumps({
    "model": config.model,
    "prompt": _build_arc_prompt(events),
    "stream": False,
    "format": "json",
}).encode("utf-8")
endpoint = f"{config.base_url.rstrip('/')}/api/generate"
```

The arc extraction prompt must provide: list of event names + summaries, and ask for JSON output: `{"arcs": [{"name": ..., "description": ..., "event_names": [...], "chronological_order_map": {"event_name": int}}]}`.

**Minimum arc span guard:** Include in prompt: "Group events into arcs of at least 3 events each. Do not create one arc per chapter." This addresses the concern in STATE.md about over-segmentation [VERIFIED: STATE.md Blockers/Concerns].

---

## Common Pitfalls

### Pitfall 1: `chronological_order` Null on Phase 13 Query
**What goes wrong:** Phase 13 enforces chronological boundary with `WHERE chronological_order <= boundary`. If any event has `chronological_order = NULL`, the SQL WHERE silently excludes it (NULL comparison = UNKNOWN in SQL), breaking boundary enforcement.
**Why it happens:** Heuristic path assigns no value for events where no time marker is found.
**How to avoid:** Heuristic grouper must assign a fallback integer (narrative position index) for every event, never leaving `chronological_order` null after processing.
**Warning signs:** Test: after processing, `SELECT COUNT(*) FROM narrative_record WHERE record_type='event' AND chronological_order IS NULL` returns 0.

### Pitfall 2: Re-processing Deletes Manual Arcs
**What goes wrong:** `DELETE FROM story_arc WHERE project_id=...` without the `origin='extracted'` filter wipes user-created arcs.
**Why it happens:** Forgetting the origin guard on re-extraction.
**How to avoid:** The DELETE must always include `AND origin='extracted'`. Add a test that creates a manual arc, re-processes, and verifies it survives.
**Warning signs:** Test failure: manual arc present before rerun, absent after rerun.

### Pitfall 3: Migration Revision Chain Conflict
**What goes wrong:** The new migration file has `down_revision` pointing to the wrong parent, breaking `alembic upgrade head`.
**Why it happens:** Two migration files both claim `down_revision = "0002_manual_curation_foundation"` — the story_indexing migration already does this.
**How to avoid:** The Phase 10 migration must use `down_revision = "0002_story_indexing"` (the last migration in the chain) [VERIFIED: 0002_story_indexing.py has `down_revision = "0002_manual_curation_foundation"`].
**Warning signs:** `alembic upgrade head` errors with "multiple heads detected".

### Pitfall 4: `story_arc_event.event_id` References Wrong Table
**What goes wrong:** Pointing `event_id` FK at a non-existent `story_event` table instead of `narrative_record`.
**Why it happens:** Phase design language says "story events" but the table is `narrative_record`.
**How to avoid:** FK must be `ForeignKey("narrative_record.id", ondelete="CASCADE")` [VERIFIED: no story_event table in models.py].

### Pitfall 5: Arc Extraction Fails Silently and Blocks the Run
**What goes wrong:** An exception in `extract_and_persist_arcs()` propagates to `execute_processing_run()` and causes the entire run to fail.
**Why it happens:** The new step is not wrapped in a try/except like the indexing step.
**How to avoid:** Wrap arc extraction in a try/except similar to how indexing failures are handled — log a warning, continue the run. Arc extraction failure should be non-fatal (events are still persisted; arcs will be absent until next rerun).

---

## Code Examples

### Query events for a revision (for arc grouper input)
```python
# Source: derived from list_active_revision_records pattern in narrative_records.py (VERIFIED: pattern verified)
from sqlalchemy import select
from app.db.models import NarrativeRecord

events = session.execute(
    select(NarrativeRecord)
    .where(NarrativeRecord.project_revision_id == revision_id)
    .where(NarrativeRecord.record_type == "event")
    .order_by(NarrativeRecord.created_at.asc())
).scalars().all()
```

### Delete only extracted arcs before re-extraction
```python
# Source: STATE.md decision; SQLAlchemy 2.0 delete pattern (VERIFIED: decision in STATE.md)
from sqlalchemy import delete
session.execute(
    delete(StoryArc)
    .where(StoryArc.project_id == project_id)
    .where(StoryArc.origin == "extracted")
)
session.flush()
```

### Env-gated arc extraction strategy
```python
# Source: ASSUMED pattern consistent with how embedding provider is gated in config.py
import os

def get_arc_extraction_strategy() -> str:
    return os.getenv("STORYTELLER_ARC_EXTRACTION", "heuristic")

def extract_and_persist_arcs(session, *, project_id, revision_id):
    strategy = get_arc_extraction_strategy()
    if strategy == "llm":
        grouper = LLMArcGrouper()
    else:
        grouper = HeuristicArcGrouper()
    # ...
```

---

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 8.4.x |
| Config file | `services/api/pyproject.toml` (`[tool.pytest.ini_options]`) |
| Quick run command | `cd services/api && .venv/bin/pytest tests/services/test_arc_extraction.py -x` |
| Full suite command | `cd services/api && .venv/bin/pytest` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| ARC-01 | Processing produces story_arc rows with name, description, boundary markers | integration | `pytest tests/services/test_arc_extraction.py::test_heuristic_grouper_produces_arc_rows -x` | Wave 0 |
| ARC-01 | LLM grouper triggered by env flag | unit | `pytest tests/services/test_arc_extraction.py::test_llm_grouper_gated_by_env_flag -x` | Wave 0 |
| ARC-01 | Arc extraction failure is non-fatal (run still completes) | integration | `pytest tests/services/test_arc_extraction.py::test_arc_extraction_failure_does_not_fail_run -x` | Wave 0 |
| ARC-03 | Event belongs to multiple arcs via story_arc_event | unit | `pytest tests/services/test_arc_extraction.py::test_event_can_belong_to_multiple_arcs -x` | Wave 0 |
| ARC-08 | chronological_order populated for all events after processing | integration | `pytest tests/services/test_arc_extraction.py::test_chronological_order_populated_for_all_events -x` | Wave 0 |
| ARC-08 | No event has NULL chronological_order after processing | integration | `pytest tests/services/test_arc_extraction.py::test_no_null_chronological_order_after_processing -x` | Wave 0 |
| SC-4 | Re-processing replaces extracted arcs; manual arcs survive | integration | `pytest tests/services/test_arc_extraction.py::test_reprocessing_preserves_manual_arcs -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `cd services/api && .venv/bin/pytest tests/services/test_arc_extraction.py -x`
- **Per wave merge:** `cd services/api && .venv/bin/pytest`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `tests/services/test_arc_extraction.py` — covers all ARC-01, ARC-03, ARC-08 requirements (7 test functions listed above)

---

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | — |
| V3 Session Management | no | — |
| V4 Access Control | no | — |
| V5 Input Validation | yes | Pydantic model for LLM arc extraction response; validate arc name/description length bounds |
| V6 Cryptography | no | — |

### Known Threat Patterns for this Stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| LLM prompt injection via event summaries | Tampering | LLM output parsed as structured JSON; Pydantic validates shape; raw event content is data, not control flow |
| Unbounded arc count from LLM | Denial of Service | Validate `len(arcs) <= MAX_ARCS` (e.g., 100) before inserting; heuristic path is inherently bounded |
| SQL injection via arc name | Tampering | SQLAlchemy ORM parameterizes all queries; no raw string interpolation in queries |

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| PostgreSQL | Migration target + integration tests | Runtime only (Docker Compose) | 18 (pgvector image) | SQLite for unit tests (models only) |
| Ollama (llama3.2) | LLM arc grouper (STORYTELLER_ARC_EXTRACTION=llm) | Runtime only | — | Heuristic grouper (default path) — LLM path is opt-in |
| pytest (venv) | Test execution | Available via `.venv/bin/pytest` | 8.4.x | — |

**Missing dependencies with no fallback:** None — the default (heuristic) path has no external dependencies.

**Missing dependencies with fallback:** Ollama is optional — heuristic grouper is the default and fully testable without a running model.

---

## Open Questions

1. **`chronological_order` data type: Integer or Float?**
   - What we know: Phase 13 uses it in a SQL WHERE comparison (`<= boundary`). Events need relative ordering.
   - What's unclear: Whether fractional positioning is ever needed (e.g., event inserted between two existing events later in Phase 11).
   - Recommendation: Use `Integer` for Phase 10 (simpler); Phase 11 can alter to `Numeric` if arc event ordering requires fractional insertion. Document this in migration comments.

2. **Source of `chapter_label` for heuristic boundary detection**
   - What we know: `SourceSpan` has `chapter_label` (nullable). Events have `EvidenceLink -> SourceSpan`.
   - What's unclear: Whether the heuristic grouper should join through evidence links to get chapter labels, or operate purely on event summary text.
   - Recommendation: Use event insertion order as primary grouping signal in Phase 10. Chapter label join is an enhancement for Phase 11 or later. Keep the heuristic simple.

3. **`arc_extraction` error handling: warning vs. stage flag**
   - What we know: The run must still complete even if arc extraction fails. The pattern for indexing failure is `logger.warning + index_available = False`.
   - What's unclear: Whether a partial-arc-failure should be surfaced to the user.
   - Recommendation: Log warning only, continue run, no new stage flag needed. Arcs will be absent; user can trigger rerun.

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | The existing Ollama provider uses `urllib` (not `ollama.AsyncClient`); the LLM arc grouper should follow the same pattern | LLM Extraction Pattern | Low — verified by reading ollama_provider.py; risk is only if someone added an async client dependency after last commit |
| A2 | `chronological_order` as Integer is sufficient for Phase 13's boundary WHERE clause | Open Questions | Low — if fractional positions are needed (Phase 11 manual event insertion), an ALTER COLUMN migration can change to Numeric |
| A3 | Heuristic grouper using event insertion-order index as `chronological_order` value is acceptable for Phase 10 | Current Schema section | Medium — if downstream phases assume time-derived ordering rather than narrative position, heuristic will need richer logic; Phase 10 success criteria only requires "extracted from in-world time markers OR relative positioning" |

---

## Sources

### Primary (HIGH confidence)
- `services/api/app/db/models.py` — full schema verified; no arc/origin/chronological_order fields exist
- `services/api/app/services/ingestion_pipeline.py` — pipeline orchestration; hook point at line 157 after persist_extraction_result
- `services/api/app/services/extraction/ollama_provider.py` — Ollama HTTP pattern; uses urllib not async client
- `services/api/alembic/versions/0001_canonical_story_foundation.py` — migration naming conventions
- `services/api/alembic/versions/0002_manual_curation_foundation.py` — add_column and create_table patterns
- `services/api/alembic/versions/0002_story_indexing.py` — revision chain; current head is `0002_story_indexing`
- `services/api/pyproject.toml` — package versions, pytest config
- `.planning/STATE.md` — locked decisions: heuristic default, origin field, hard SQL boundary

### Secondary (MEDIUM confidence)
- `.planning/REQUIREMENTS.md` — ARC-01, ARC-03, ARC-08 definitions
- `.planning/ROADMAP.md` — Phase 10 success criteria and dependency on Phase 9

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all libraries verified in pyproject.toml; no new dependencies
- Architecture: HIGH — all patterns observed directly in codebase; migration chain verified
- Pitfalls: HIGH — derived from code analysis (NULL issue, FK table name, revision chain conflict) and STATE.md decisions
- LLM prompt design: MEDIUM — prompt structure is assumed based on existing extraction prompt pattern; actual arc JSON output format needs validation against llama3.2 capabilities

**Research date:** 2026-05-07
**Valid until:** 2026-06-07 (stable stack; SQLAlchemy/Alembic APIs are stable)
