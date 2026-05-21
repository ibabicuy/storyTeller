---
gsd_state_version: 1.0
milestone: v1.1
milestone_name: Story Arcs & Character Conversations
status: context-gathered
stopped_at: Phase 13 context gathered — ready for planning
last_updated: "2026-05-21"
last_activity: 2026-05-21 -- Phase 13 context discussion complete
progress:
  total_phases: 6
  completed_phases: 3
  total_plans: 11
  completed_plans: 11
  percent: 100
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-05-07)

**Core value:** Make complex fictional narratives explorable and understandable by turning raw story text into a living story graph that users can inspect and refine.
**Current focus:** v1.1 — Phase 13: Conversation Backend (context gathered, ready for planning)

## Current Position

Phase: 13 of 15 (conversation backend)
Plan: 0 of ? (not yet planned)
Status: Context gathered — ready for planning
Last activity: 2026-05-21 -- Phase 13 context discussion complete, 9 decisions captured

Progress: [░░░░░░░░░░] 0%

## Accumulated Context

### Decisions

All key decisions logged in PROJECT.md Key Decisions table.

Recent decisions affecting current work:

- Heuristic arc grouper as default; LLM grouper gated behind STORYTELLER_ARC_EXTRACTION=llm env flag
- Arc re-extraction deletes only origin='extracted' rows; origin='manual' arcs are never overwritten
- Boundary enforcement is a hard SQL WHERE on chronological_order — not prompt-only
- Streaming via FastAPI StreamingResponse + fetch() ReadableStream (not EventSource)
- LlamaIndex used for retrieval only; ollama.AsyncClient().chat() called directly for generation
- Hybrid search (pgvector + PostgreSQL tsvector) in Phase 13 for conversation retrieval

### Blockers/Concerns

- num_ctx=8192 for conversations adds 2-4 GB RAM in Docker Compose — needs measurement before committing to that value in Phase 13
- conversation_session + conversation_message tables are required by CONV-07/CONV-08 but architecture notes say "client-side only" — confirm server-side persistence approach before Phase 13 planning
- Arc extraction prompt must encode minimum arc span length to prevent over-segmentation (one arc per chapter anti-pattern)

## Session Continuity

Last session: 2026-05-21
Stopped at: Phase 13 context gathered — ready for planning
Resume file: .planning/phases/13-conversation-backend/13-CONTEXT.md
