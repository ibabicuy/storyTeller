# Narrative Intelligence Platform

## What This Is

Narrative Intelligence Platform is a web-based story analysis product for fans and lore explorers who want to turn books, scripts, and story documents into structured, explorable story maps. v1.0 ships with story upload, AI extraction (characters, events, locations, organizations, relationships), manual curation, visual exploration (character atlas, timeline, evidence-backed detail, relationship graph, knowledge states), and a 2D/3D interactive force-directed graph.

## Current Milestone: v1.1 Story Arcs & Character Conversations

**Goal:** Users can extract and organize story arcs, then have grounded in-character conversations scoped to a narrative moment.

**Target features:**
- Arc extraction — AI auto-detects arcs during processing; arcs surface in timeline and exploration
- Arc management — users create, rename, and group events into arcs manually
- Character conversations — chat with a character persona from character detail, specific event, or arc entry points
- Knowledge-bounded responses — character answers only from what they knew up to the selected event/arc endpoint; grounded in extracted events, relationships, and knowledge facts

## Core Value

Make complex fictional narratives explorable and understandable by turning raw story text into a living story graph that users can inspect and refine.

## Requirements

### Validated

- ✓ Users can upload a story document and process it into structured narrative data. — v1.0 (Phases 1–3)
- ✓ Users can explore extracted character profiles, timeline events, and character knowledge states through visual interfaces. — v1.0 (Phases 5–6)
- ✓ Users can manually edit extracted narrative data to correct model or parsing mistakes. — v1.0 (Phase 4)
- ✓ Exploration surfaces are visually polished with consistent design language and smooth micro-animations. — v1.0 (Phase 7)
- ✓ Character relationships and events are navigable as an interactive 2D/3D force-directed graph. — v1.0 (Phase 8)
- ✓ Story content is chunked, embedded, and indexed for retrieval-augmented extraction. — v1.0 (Phase 9)
- ✓ Story arcs are auto-extracted during processing and persisted with full schema support for multi-arc event membership and re-extraction safety. — v1.1 (Phase 10)
- ✓ Full arc CRUD API surface available: create, rename, delete arcs; add/remove events from arcs; project-scoped queries with cascade delete and 409 on duplicate membership. — v1.1 (Phase 11)

### Active

- [ ] Users can extract and browse story arcs — narrative groupings of events auto-detected during processing.
- [ ] Users can manually create, rename, and group events into arcs.
- [ ] Users can start an in-character conversation with a story character from their detail page, a specific event, or an arc.
- [ ] Character conversation responses are grounded in the character's extracted knowledge state scoped to a chosen narrative boundary.
- [ ] Users can query grounded story facts in natural language and receive cited answers (RAG pipeline exists; query surface not yet exposed).
- [ ] Extraction quality improves by using indexed story context during LLM extraction calls (pipeline wired but not active by default).

### Out of Scope

- Automated plot-hole and consistency detection — deferred until core extraction and correction loop are proven trustworthy.
- AI character simulation and scene generation — long-term vision, too broad for v1.
- Writer/editor optimization — v1 tuned for fans and lore exploration first.
- Real-time collaborative editing — high complexity, not required for v1 validation.
- Public wiki editing — adds moderation complexity before single-user workflow stable.

## Context

v1.0 shipped 2026-04-22 after 13 days, 9 phases, 30 plans.

**Tech stack:**
- Frontend: Next.js 16.1 (Turbopack), React 19, Tailwind v4, shadcn primitives, motion, react-force-graph
- Backend: FastAPI, SQLAlchemy, Alembic, PostgreSQL + pgvector
- AI: Ollama (llama3.2 extraction, nomic-embed-text embeddings), LlamaIndex
- Infra: Docker Compose, pnpm monorepo (node-linker=hoisted for Turbopack compat)

**Codebase:** ~114K LOC (TypeScript + Python)

**Known issues / tech debt:**
- RAG retrieval wired but not active in extraction by default — indexing improves coverage only when retrieval_context is explicitly requested.
- Phase 9 executor was branched from wrong base, requiring manual restoration of Phase 5–8 web files. Git history shows the fix in `acff911`.
- REQUIREMENTS.md was not updated after Phase 4 during execution — all requirements corrected in v1.0 archive.

## Constraints

- **Scope**: MVP stays focused on story ingestion, exploration, visualization, and manual correction.
- **Audience**: v1 optimized for fans and lore explorers — discoverability and exploration prioritized over professional writing workflows.
- **Product shape**: Web-based, browser-first delivery.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Prioritize fans and lore explorers for v1 | Clear initial audience instead of serving every narrative use case | ✓ Good — product shape stayed focused |
| Ship exploration-first MVP without automatic consistency detection | Core extraction and correction must be trustworthy before higher-order analysis | ✓ Good — correct sequencing |
| Define v1 success as upload + visualization + manual correction | Concrete, testable first-release experience | ✓ Good — all three delivered |
| Evidence-first architecture | Narrative records carry source excerpts throughout the stack | ✓ Good — enables trust and curation |
| Extraction defaults to local Ollama, paid provider opt-in | Avoids accidental cost and data leakage for users | ✓ Good — safe default |
| processing_run table + active_revision pointer | Separates stable state from in-flight reruns | ✓ Good — no duplicate project fragmentation |
| Curated-record overlays over source extraction | Manual corrections preserve extraction history | ✓ Good — enables reprocessing without losing curation |
| Tailwind v4 + shadcn as unified design system | Consistent visual language without bespoke CSS | ✓ Good — Phase 7 migration was clean |
| LlamaIndex + pgvector + Ollama for indexing | Local-first RAG without external API dependencies | ✓ Good — pipeline works end-to-end in Docker |
| node-linker=hoisted in .npmrc | Fix pnpm virtual-store symlink resolution with Turbopack in Docker | ✓ Good — resolved persistent module-not-found errors |

## Evolution

This document evolves at phase transitions and milestone boundaries.

---
*Last updated: 2026-05-07 after v1.1 milestone start*
