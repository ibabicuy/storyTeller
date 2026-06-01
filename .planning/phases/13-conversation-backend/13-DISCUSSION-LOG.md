# Phase 13 Discussion Log

**Date:** 2026-05-21
**Phase:** 13-conversation-backend

## Areas Discussed

### 1. Persona Prompt Design

| Question | Options | User Choice |
|----------|---------|-------------|
| Persona construction approach | Full knowledge dump / Minimal persona + retrieval | Minimal persona + retrieval |
| Graceful ignorance phrasing (CONV-06) | Specific approach / Claude's discretion | Claude's discretion |
| LLM provider | Ollama only / Switchable (Ollama/OpenAI) | Switchable (Ollama/OpenAI) |
| Conversation history management | Token budget (4096) / Message count cap / Sliding window | Token budget (4096) |

**Decisions captured:** D-01 (minimal persona), D-02 (4096-token budget), D-03 (switchable provider)

### 2. Boundary Enforcement

| Question | Options | User Choice |
|----------|---------|-------------|
| Boundary enforcement strategy | Pre-retrieval SQL WHERE / Post-retrieval filter / Both (belt and suspenders) | Both (belt and suspenders) |
| Hybrid search implementation (RETR-01) | Score fusion / Vector-first with text fallback / Claude's discretion | Claude's discretion |
| Boundary scope within session | Locked at session creation / Changeable mid-session | Locked at session creation |

**Decisions captured:** D-04 (locked at creation), D-05 (belt-and-suspenders), D-06 (hybrid search is Claude's discretion)

### 3. Session Persistence

| Question | Options | User Choice |
|----------|---------|-------------|
| Message storage granularity | Full messages only / Messages + retrieval context / Messages + token counts | Full messages only |
| Session scoping | Per character per project / Per project only / Per character globally | Per character per project |
| Session naming | Auto-generated from first message / Manual user naming / Both | Auto-generated from first message |

**Decisions captured:** D-07 (per character per project), D-08 (full messages only), D-09 (auto-generated title)

## Claude's Discretion Items

- Graceful ignorance phrasing — in-persona deflection when retrieval returns no context
- Hybrid search implementation strategy — score fusion vs vector-first with text fallback vs other
- Exact system prompt template wording and structure
- Streaming chunking granularity (token-by-token vs sentence-level)
- SSE event format and error-mid-stream handling
- Exact table schema (column types, constraints)
- num_ctx value for Ollama conversation model
- Endpoint URL structure for conversation API

## Deferred Ideas

None — discussion stayed within Phase 13 scope.
