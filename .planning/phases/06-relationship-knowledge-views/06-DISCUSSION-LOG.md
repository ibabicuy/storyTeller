# Phase 6: Relationship & Knowledge Views - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions captured in CONTEXT.md — this log preserves the discussion.

**Date:** 2026-04-13
**Phase:** 06-relationship-knowledge-views
**Mode:** discuss
**Areas discussed:** Relationship surface, Knowledge-state scope, Cross-entity navigation, Evidence for relationships

## Decisions Recorded

### Relationship surface
- **Question:** Where do relationships live in the Phase 6 exploration UI?
- **Answer:** Both — relationship section in character detail panel + new standalone "Relationships" tab
- **Rationale:** The detail section enables contextual navigation; the standalone tab enables project-wide browsing

### Knowledge-state scope
- **Question:** What does 'character knowledge state' mean in v1?
- **Answer:** Facts + evidence, ordered by story section
- **Rationale:** Surfaces existing extraction output in a meaningful, section-ordered way without new inference

### Cross-entity navigation
- **Question:** When a user clicks a related entity in a character detail view, what happens?
- **Answer:** In-place panel swap with back button/breadcrumb
- **Rationale:** Preserves exploration context; back affordance sufficient for v1

### Evidence for relationships
- **Question:** How is the supporting evidence for a relationship shown?
- **Answer:** Same evidence drawer from Phase 5 (ProjectEvidenceDrawer)
- **Rationale:** Consistent with existing evidence patterns; no new component needed

## No Corrections

All selected options were first-pass choices — no backtracking or corrections made.
