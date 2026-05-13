# Milestones: Narrative Intelligence Platform

## v1.0 MVP

**Shipped:** 2026-04-22
**Phases:** 1–9 (9 phases, 30 plans)
**Timeline:** 2026-04-09 → 2026-04-22 (13 days)
**Stats:** 296 files changed, 47K insertions, ~114K LOC (TypeScript + Python)

### Delivered

Full story analysis MVP: upload a story, watch it processed into structured narrative records, curate extracted data inline, and explore characters, timeline, relationships, knowledge states, and a 2D/3D force-directed graph — all backed by source evidence and indexed with LlamaIndex + pgvector.

### Accomplishments

1. **Evidence-first project model** — Canonical story projects with source-evidence-backed narrative records persisted across sessions (Phases 1–3)
2. **Durable ingestion pipeline** — PDF/DOCX/EPUB/TXT/paste ingestion with processing-run tracking, status polling, and safe rerun semantics (Phase 2)
3. **Reviewable extraction** — Ollama-backed character, event, location, and organization extraction with revision-scoped persistence and active-revision review APIs (Phase 3)
4. **Manual curation workspace** — Inline character/event correction, duplicate merge with lineage, relationship correction, all autosaved and persisted (Phase 4)
5. **Exploration UI** — Character atlas, evidence-backed detail pages, timeline explorer, search/filter, and spoiler boundary controls (Phases 5–6)
6. **Polished UI + Graph visualization** — Tailwind v4 + shadcn design system, motion animations, 2D/3D force-directed graph with in-context node detail panels (Phases 7–8)
7. **LlamaIndex story indexing** — Story content chunked, embedded (nomic-embed-text), indexed with pgvector, retrieval endpoint exposed (Phase 9)

### Requirements

**35/35 v1 requirements complete**

See: `.planning/milestones/v1.0-REQUIREMENTS.md`

### Archives

- Roadmap: `.planning/milestones/v1.0-ROADMAP.md`
- Requirements: `.planning/milestones/v1.0-REQUIREMENTS.md`
