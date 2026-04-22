# Project Retrospective

*A living document updated after each milestone. Lessons feed forward into future planning.*

## Milestone: v1.0 — MVP

**Shipped:** 2026-04-22
**Phases:** 9 | **Plans:** 30 | **Timeline:** 13 days (2026-04-09 → 2026-04-22)

### What Was Built

- Evidence-first story project model with canonical narrative records backed by source excerpts
- Durable ingestion pipeline for PDF/DOCX/EPUB/TXT/paste with processing-run tracking and safe rerun semantics
- Ollama-backed extraction of characters, events, locations, organizations with revision-scoped persistence
- Manual curation workspace: inline correction, duplicate merge with lineage, relationship correction, autosave
- Full exploration UI: character atlas, timeline, evidence drawer, search/filter, spoiler boundaries
- Relationship graph and character knowledge state views
- Tailwind v4 + shadcn design system with motion animations (Palette B, Georgia serif)
- 2D/3D force-directed graph visualization (react-force-graph) with in-context detail panels
- LlamaIndex + pgvector story indexing with Ollama embeddings (nomic-embed-text) and retrieval endpoint

### What Worked

- **Evidence-first sequencing** — building canonical model → ingestion → extraction → curation → exploration in strict order meant each phase had a solid foundation. No rework from architectural decisions.
- **Wave 0 test stubs** — creating failing tests before implementation kept the scope honest and caught contract drift early.
- **Active revision pointer pattern** — separating `active_revision` from in-flight `processing_run` eliminated duplicate project fragmentation at zero cost.
- **Curated-record overlay pattern** — keeping source extraction intact while overlaying corrections meant reprocessing never destroyed curation work.
- **shadcn migration in Phase 7** — migrating to a unified component library after functionality was complete (not during) avoided mid-feature churn.

### What Was Inefficient

- **Phase 9 executor branched from wrong base** — executor worktree was created from `main` instead of Phase 8 tip, reverting 25+ frontend files. Required manual diagnosis and restoration from `245b5ed`. Cost ~1 session of debugging time.
- **REQUIREMENTS.md went stale after Phase 4** — requirements were never updated during Phases 5–9 execution. The traceability table showed 8/35 complete when all 35 were actually delivered. Archival required manual reconstruction of completion status.
- **Docker pipeline debugging** — 4 sequential issues (URL parsing bug in PGVectorStore, missing llama3.2 model, wrong Ollama base URL in config file, evidence string coercion) required multiple rebuild-test-diagnose cycles. Each issue masked the next.
- **Turbopack + pnpm virtual store** — multiple failed config approaches (transpilePackages, turbopack.root, resolveAlias, shamefully-hoist) before finding the root cause: stale Docker volumes. `node-linker=hoisted` + volume recreation was the fix, but took several iterations.

### Patterns Established

- **`node-linker=hoisted` in `.npmrc`** — required for pnpm + Turbopack in Docker monorepos; virtual store symlinks break without it.
- **Individual DB params over connection_string** — LlamaIndex PGVectorStore async engine builder can't parse SQLAlchemy driver-prefixed URLs; always pass host/port/database/user/password individually.
- **Pydantic `coerce_evidence` validator** — local LLMs (llama3.2) return evidence as plain strings, not structured objects. Field validator that coerces strings to `{excerpt_text, relationship_type}` objects should be standard for any evidence field.
- **Executor worktrees must branch from the feature branch tip, not main** — the GSD executor creates worktrees; always verify `git log --oneline -3` on the worktree after creation to confirm the correct base.
- **Config files over env vars for extraction provider** — `load_extraction_config()` reads from `.data/extraction-config.json`, not environment variables. Docker service names must be set there, not in compose env.

### Key Lessons

1. **Verify worktree base before execution** — `git log --oneline -3` on the new worktree immediately after creation. A wrong base silently reverts months of work.
2. **Keep REQUIREMENTS.md updated at each phase transition** — stale requirements create archival debt and obscure actual progress. Update the traceability table in the same commit as the phase summary.
3. **Docker pipeline issues are sequential, not parallel** — when a pipeline fails, each fix reveals the next issue. Budget time for 3–5 iterations when wiring a new Docker service stack.
4. **Test config file values, not just env vars** — services that read from JSON config files (not env vars) won't pick up Docker compose environment overrides. Audit config loading paths before assuming env vars work.
5. **Stale Docker volumes cause phantom module errors** — when Turbopack/pnpm shows "can't resolve" errors that don't match the actual package state, recreate volumes before debugging config.

### Cost Observations

- Model mix: predominantly sonnet (execution), opus (research/planning phases)
- Sessions: ~15–20 across 13 days
- Notable: Phase 7 (UI Polish) and Phase 8 (Graph) executed cleanly with minimal rework; Phase 9 Docker debugging was the highest-cost single session

---

## Cross-Milestone Trends

### Process Evolution

| Milestone | Phases | Plans | Key Change |
|-----------|--------|-------|------------|
| v1.0 | 9 | 30 | First milestone — baseline established |

### Cumulative Quality

| Milestone | Phases | Requirements | Notes |
|-----------|--------|-------------|-------|
| v1.0 | 9 | 35/35 complete | All v1 requirements delivered |

### Top Lessons (Verified Across Milestones)

1. Evidence-first architecture sequencing prevents rework — build the canonical model before the UI that depends on it.
2. Keep living documents (REQUIREMENTS.md, STATE.md) updated at every phase transition, not just at milestone boundaries.
