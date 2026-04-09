# Phase 1: Canonical Story Foundation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-09
**Phase:** 01-Canonical Story Foundation
**Areas discussed:** Project creation flow, Evidence granularity, Project persistence model, Story-to-project boundary

---

## Project creation flow

| Option | Description | Selected |
|--------|-------------|----------|
| Upload or paste first | The first screen asks for source material immediately because the product starts from story ingestion. | |
| Create project first, add source second | User names and describes the project before attaching story content. | ✓ |
| Either path | Support both flows from the start. | |
| You decide | Leave the choice to the agent. | |

**User's choice:** Create project first, add source second
**Notes:** Follow-up decision: require a project title and short description before attaching source material.

---

## Evidence granularity

| Option | Description | Selected |
|--------|-------------|----------|
| Excerpt + source location | Store quoted passage plus where it came from. | |
| Excerpt only | Simplest possible evidence model. | |
| Rich provenance from day one | Store excerpt, source location, offsets or spans, confidence, and extraction-run metadata. | |
| You decide | Leave the choice to the agent. | ✓ |

**User's choice:** You decide
**Notes:** The agent locked rich provenance from day one because this is the foundation phase and later extraction, correction, and reprocessing depend on a durable evidence model.

---

## Project persistence model

| Option | Description | Selected |
|--------|-------------|----------|
| Autosave by default | Project and canonical records persist automatically as the user creates or updates them. | ✓ |
| Explicit save action | User must manually save to persist changes. | |
| Hybrid | Autosave core state, but require explicit save or publish actions for bigger milestones. | |
| You decide | Leave the choice to the agent. | |

**User's choice:** Autosave by default
**Notes:** Follow-up decision: reopening should go to a default overview rather than restoring the last-opened UI state.

---

## Story-to-project boundary

| Option | Description | Selected |
|--------|-------------|----------|
| One story per project | Simplest canonical boundary for the foundation model. | ✓ |
| Multiple source documents for one story | One project can hold several files that together define the same story. | |
| Multiple unrelated stories in one project | Project acts like a collection or workspace. | |
| You decide | Leave the choice to the agent. | |

**User's choice:** One story per project
**Notes:** Multi-document story support is deferred out of this foundation phase.

---

## the agent's Discretion

- Exact provenance schema details
- Autosave implementation mechanics
- Default overview layout on reopen

## Deferred Ideas

None.
