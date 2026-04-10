# Phase 2: Ingestion Orchestration - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-10
**Phase:** 02-Ingestion Orchestration
**Areas discussed:** Input handling path, Processing model, Status visibility, Reprocess semantics, Failure handling

---

## Input handling path

| Option | Description | Selected |
|--------|-------------|----------|
| Single normalization pipeline | PDF, DOCX, EPUB, TXT, and pasted text all enter one backend ingestion flow. | ✓ |
| Format-by-format handling | Accept all inputs, but backend behavior may differ visibly in Phase 2. | |
| Text-first internally | Accept all formats, but immediately reduce them to plain text only for now. | |
| You decide | Leave the choice to the agent. | |

**User's choice:** Single normalization pipeline
**Notes:** Follow-up decision: all listed formats should be treated as genuine best-effort support in Phase 2.

---

## Processing model

| Option | Description | Selected |
|--------|-------------|----------|
| Background jobs inside the app | API creates a processing run and returns immediately. | ✓ |
| Inline request/response | Upload waits until processing finishes. | |
| Separate worker service from day one | Explicit queue and worker boundary immediately. | |
| You decide | Leave the choice to the agent. | |

**User's choice:** Background jobs inside the app
**Notes:** Follow-up decision: use database-backed job records with an in-process worker first rather than a dedicated worker service.

---

## Status visibility

| Option | Description | Selected |
|--------|-------------|----------|
| Polling-based status timeline | UI polls the backend for discrete run states and messages. | ✓ |
| Live push updates | Use websockets or SSE from day one. | |
| Minimal refresh-only status | User refreshes manually to see updates. | |
| You decide | Leave the choice to the agent. | |

**User's choice:** Polling-based status timeline
**Notes:** Follow-up decision: expose discrete pipeline stages instead of a single coarse running state.

---

## Reprocess semantics

| Option | Description | Selected |
|--------|-------------|----------|
| New run, replace active output on success, keep history | Stable UX with recoverable provenance. | ✓ |
| Overwrite everything in place | Simplest behavior with no run history. | |
| Keep multiple outputs side by side | Compare runs directly in Phase 2. | |
| You decide | Leave the choice to the agent. | |

**User's choice:** New run, replace active output on success, keep history
**Notes:** Follow-up decision: keep the last successful output visible while reruns are still in progress.

---

## Failure handling

| Option | Description | Selected |
|--------|-------------|----------|
| Keep project and failed run record, preserve last successful output if any | Durable failure state without data loss. | ✓ |
| Keep project but discard failed run details | |
| Roll back the attempt entirely | |
| You decide | Leave the choice to the agent. | |

**User's choice:** Keep project and failed run record, preserve last successful output if any
**Notes:** Follow-up decision: show the failed stage plus a short error summary in v1.

---

## the agent's Discretion

- Exact processing status payloads
- Exact parser library choices
- Polling cadence
- Exact run-history schema shape

## Deferred Ideas

- Separate worker service
- Push-based status updates
- Side-by-side run output comparison
- Raw parser/extractor errors in the end-user UI
