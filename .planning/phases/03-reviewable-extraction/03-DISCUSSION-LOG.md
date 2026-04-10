# Phase 3: Reviewable Extraction - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions captured in CONTEXT.md — this log preserves the discussion.

**Date:** 2026-04-10
**Phase:** 03-reviewable-extraction
**Mode:** discuss
**Areas discussed:** LLM extraction engine, Record field depth, Evidence linking strategy, Reviewable boundary

---

## Gray Areas Presented

| Area | Description |
|------|-------------|
| LLM extraction engine | Which model/API, how structured output is produced, provider choice |
| Record field depth | What goes into attributes_json per record type |
| Evidence linking strategy | Whether Phase 3 produces SourceSpan evidence or defers it |
| "Reviewable" boundary | Whether Phase 3 adds API endpoints or just populates the DB |

All four areas were selected for discussion.

---

## Discussion

### LLM Extraction Engine

**Initial question:** Claude vs OpenAI vs local model?

**User clarification:** Wants local Ollama as default to avoid API costs. But the architecture must be provider-swappable so Claude, OpenAI, or any other LLM can be used later with minimal effort. Requires:
- A config file for provider selection
- A CLI command to switch providers easily
- Guardrails on any paid API provider to prevent accidental charges

**Decision recorded:** D-01 through D-05 — Ollama default, pluggable adapter architecture, config + CLI command, cost guardrail on paid APIs.

---

### Record Field Depth

**Question:** Minimal core vs richer fields upfront?

**User choice:** Richer fields upfront.

Characters: name, aliases, summary, traits, roles, relationship stubs.
Events: title, summary, participants, location ref, time markers / narrative order.
Locations/orgs: name, brief description (orgs also get member stubs).

All stored in `attributes_json`. Extraction quality is best-effort.

**Decision recorded:** D-06 through D-08.

---

### Evidence Linking Strategy

**Question:** Produce SourceSpan evidence in Phase 3, or just records?

**User choice:** Best-effort evidence per record — LLM cites passages, stored as EvidenceLinks. Imperfect span matching is OK; Phase 4 curation corrects.

**Decision recorded:** D-09 through D-11.

---

### "Reviewable" Boundary

**Question:** Minimal list API endpoints, or DB-only for now?

**User choice:** Minimal list endpoints — GET /projects/{id}/characters, /events, /locations. Returns active revision records with evidence. Needed for Phase 5 UI and integration tests.

**Decision recorded:** D-12 through D-14.

---

## Corrections Made

None — all options accepted as presented (one clarification on LLM engine, rest were direct choices).

---

## Deferred Ideas

None surfaced during discussion.
