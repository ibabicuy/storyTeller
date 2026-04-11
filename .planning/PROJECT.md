# Narrative Intelligence Platform

## What This Is

Narrative Intelligence Platform is a web-based story analysis product for fans and lore explorers who want to turn books, scripts, and story documents into structured, explorable story maps. The first version focuses on uploading a story, extracting characters, events, and per-character knowledge, then letting users inspect and correct that data through visual views for characters, timelines, and events.

## Core Value

Make complex fictional narratives explorable and understandable by turning raw story text into a living story graph that users can inspect and refine.

## Requirements

### Validated

- [x] Users can upload a story document and process it into structured narrative data.
  Validated in Phase 03: Reviewable Extraction delivered structured character, event, location, and organization records plus active-revision review APIs.

### Active

- [ ] Users can explore extracted character profiles, timeline events, and character knowledge states through visual interfaces.
- [ ] Users can manually edit extracted narrative data to correct model or parsing mistakes.

### Out of Scope

- Automated plot-hole and consistency detection in v1 — deferred until the core exploration workflow is trustworthy.
- AI character simulation and scene generation in v1 — long-term vision, but too broad for the initial product.
- Writer/editor optimization in v1 — the first release is intentionally tuned for fans and lore exploration first.

## Context

The source vision describes a long-term narrative intelligence platform for writers, editors, roleplayers, and fans. It ingests books, scripts, story bibles, and pasted text, then extracts characters, locations, events, dialogue, relationships, time markers, emotional cues, and knowledge transfers.

For v1, the focus is narrower: fans and lore enthusiasts upload a story, receive usable structured outputs, and explore that data through visual interfaces. The MVP experience is considered done when a user can upload one story, inspect character profiles, timeline/events, and knowledge views, manually fix extraction mistakes, and save a coherent project state for continued exploration.

The product description suggests a web stack centered on React/Next.js for the frontend, FastAPI for the backend, PostgreSQL for relational data, and a graph database for story relationships. Those are inputs to validate during research rather than fixed implementation commitments at initialization.

## Current State

Phase 03 is complete. The backend now extracts reviewable narrative records with evidence-backed persistence and exposes active-revision character, event, and location/organization list endpoints. Phase 04 can focus on manual curation rather than foundational extraction plumbing.

## Constraints

- **Scope**: MVP must stay focused on story ingestion, exploration, visualization, and manual correction — prevents the first release from being diluted by advanced AI features.
- **Audience**: v1 is optimized for fans and lore explorers first — prioritization should favor discoverability and exploration over professional writing workflows.
- **Product shape**: Web-based experience — the first roadmap should assume browser-first delivery.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Prioritize fans and lore explorers for v1 | The project needs a clear initial audience instead of serving every narrative use case at once | — Pending |
| Ship an exploration-first MVP without automatic consistency detection | Core extraction, visualization, and correction need to be reliable before higher-order analysis features are added | — Pending |
| Define v1 success as upload + visualization + manual correction | This creates a concrete, testable first-release experience instead of a broad AI narrative platform claim | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-11 after Phase 03 completion*
