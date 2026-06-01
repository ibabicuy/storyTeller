---
phase: 5
phase_name: "exploration-ui"
project: "storyTeller"
generated: "2026-05-13"
counts:
  decisions: 8
  lessons: 3
  patterns: 2
  surprises: 2
missing_artifacts:
  - "VERIFICATION.md"
---

# Phase 5 Learnings: exploration-ui

## Decisions

### Exploration Reuses Canonical-Preferred Curation Layer
Phase 5 exploration reads reuse the canonical-preferred curation layer instead of inventing a second source of truth for character and event data.

**Rationale:** Exploration and curation must show the same canonical data; a separate read model would drift.
**Source:** 05-01-PLAN.md, 05-exploration-ui-01-SUMMARY.md

### Spoiler Boundaries Enforced in Backend
Spoiler boundaries are applied in the backend query/service layer before records are returned, narrowing visible content instead of cosmetically tagging it after return.

**Rationale:** Client-side spoiler filtering would expose spoiler content in API responses even if the UI hides it.
**Source:** 05-01-PLAN.md, 05-exploration-ui-01-SUMMARY.md

### Search Surfaces Multiple Matched Fields
Search results report broad matched fields (matchedOn array) instead of collapsing to a single "best" match type.

**Rationale:** Alias-based and cross-type discovery is more useful when users can see why a result matched.
**Source:** 05-exploration-ui-01-SUMMARY.md

### Shared Exploration Workspace
One project-scoped workspace switches between character and timeline modes instead of separate route trees.

**Rationale:** Keeps exploration contextual to the project; shared filter/search state works across both views.
**Source:** 05-exploration-ui-02-SUMMARY.md

### Read-First Character Detail
Character detail is a browse surface, not an edit form. It explicitly points users back to curation for edits.

**Rationale:** Exploration and curation serve different purposes; collapsing them back into one surface would recreate the admin UI problem.
**Source:** 05-exploration-ui-02-SUMMARY.md

### Readable Event Cards Over Chart Visualization
Timeline prioritizes readable event cards with order cues, participants, and location chips over chart-heavy timeline visualization.

**Rationale:** Fan/lore explorer use case values readability over data density.
**Source:** 05-exploration-ui-03-SUMMARY.md

### Shared Evidence Drawer
One evidence drawer component serves both character and timeline exploration contexts.

**Rationale:** Evidence inspection is the same interaction pattern regardless of the exploration view that triggered it.
**Source:** 05-exploration-ui-03-SUMMARY.md

### Cross-View Exploration State
Search, filters, and spoiler scope live in one workspace-level state object that drives both character and timeline views.

**Rationale:** Per-view filter state would lose context when switching views and force users to re-enter queries.
**Source:** 05-exploration-ui-04-SUMMARY.md

---

## Lessons

### Frontend Waves Combined into Single Commit
Waves 02-04 all depended on the same ProjectExplorationWorkspace and frontend API helper files. Strictly isolated implementation would have caused repeated overlapping rewrites, so the frontend was implemented as one combined commit.

**Context:** The plan had 4 waves but 3 frontend waves all touched the same files. Combining was more practical than artificial separation.
**Source:** 05-exploration-ui-02-SUMMARY.md

### Playwright Sandbox Restrictions Block Browser Verification
Playwright Chromium launch failed with a Mach-port permission error in the sandboxed execution environment. Browser specs were kept in place but verified through build-only mechanical checks.

**Context:** Affected all frontend plans (02, 03, 04). Browser verification needs to run in a less restricted environment.
**Source:** 05-exploration-ui-02-SUMMARY.md, 05-exploration-ui-03-SUMMARY.md, 05-exploration-ui-04-SUMMARY.md

### Pytest Package Init Files Required for Test Deduplication
Test packages needed explicit __init__.py files under services/api/tests/ and its subdirectories so pytest collection becomes package-scoped and avoids duplicate basename conflicts.

**Context:** Three exploration test files used the same basename pattern in different directories. Auto-fixed during Plan 01.
**Source:** 05-exploration-ui-01-SUMMARY.md

---

## Patterns

### Shared Exploration Read Layer
One query/filter model powers character browsing, character detail, timeline browsing, and project-wide search. Shared parameters (q, character, location, section, spoilerBoundary) apply uniformly across all exploration endpoints.

**When to use:** Any read-heavy UI with multiple views that share filtering, search, and scoping semantics.
**Source:** 05-exploration-ui-01-SUMMARY.md

### Incomplete Ordering as Visible Cue
Timeline shows uncertainty markers for events with incomplete narrative ordering rather than hiding uncertain events or guessing positions.

**When to use:** Any visualization where data quality varies and hiding gaps would mislead users about completeness.
**Source:** 05-exploration-ui-03-SUMMARY.md

---

## Surprises

### All 4 Plans Completed in ~90 Minutes Total
Backend exploration (24 min), character atlas (26 min), timeline (18 min), and filters/spoilers (22 min) completed in about 90 minutes combined.

**Impact:** Strong upstream contracts from Phases 3-4 and reusable patterns made Phase 5 execution fast despite being the most user-facing phase.
**Source:** 05-exploration-ui-01-SUMMARY.md through 05-exploration-ui-04-SUMMARY.md

### UAT Tests Still Pending
All 5 UAT tests (Character Atlas Browse, Character Detail Evidence, Timeline Browse, Shared Search and Filters, Spoiler Boundary Control) remain in pending state.

**Impact:** Phase 5 was verified through build and backend test passes, but manual browser UAT has not been completed. This is a gap in the verification chain.
**Source:** 05-UAT.md
