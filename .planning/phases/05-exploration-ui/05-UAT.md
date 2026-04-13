---
status: testing
phase: 05-exploration-ui
source:
  - 05-exploration-ui-01-SUMMARY.md
  - 05-exploration-ui-02-SUMMARY.md
  - 05-exploration-ui-03-SUMMARY.md
  - 05-exploration-ui-04-SUMMARY.md
started: 2026-04-13T10:20:00Z
updated: 2026-04-13T10:20:00Z
---

## Current Test

number: 1
name: Character Atlas Browse
expected: |
  Open a project and scroll to the Exploration workspace.
  In Character view, you should see a visual list of character cards rather than a plain table.
  Selecting a card should highlight it and load that character into the detail panel without leaving the project page.
awaiting: user response

## Tests

### 1. Character Atlas Browse
expected: Open a project and scroll to the Exploration workspace. In Character view, you should see a visual list of character cards rather than a plain table. Selecting a card should highlight it and load that character into the detail panel without leaving the project page.
result: pending

### 2. Character Detail Evidence
expected: After selecting a character, the detail panel should show the canonical name, aliases when available, related entities when available, and a nearby evidence section with supporting excerpts. The page should read like an explorer view, not an edit form.
result: pending

### 3. Timeline Browse
expected: Switching to Timeline should show event cards in readable story order. Each card should show event title, summary, participants, and location or section metadata when available. Selecting an event should update the evidence panel without navigating away.
result: pending

### 4. Shared Search And Filters
expected: Typing a search term or changing character/location/section filters should narrow the exploration view and search results inside the same workspace. Search should be useful for alias-based discovery, not just exact visible titles.
result: pending

### 5. Spoiler Boundary Control
expected: Setting a spoiler boundary should reduce what is visible in the exploration workspace before out-of-bound events or details are shown. Changing the boundary should affect both character/timeline exploration scope and the visible search context.
result: pending

## Summary

total: 5
passed: 0
issues: 0
pending: 5
skipped: 0
blocked: 0

## Gaps

none yet
