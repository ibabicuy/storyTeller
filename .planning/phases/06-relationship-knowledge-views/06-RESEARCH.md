# Phase 6: Relationship & Knowledge Views - Research

**Researched:** 2026-04-13
**Domain:** Exploration UI extension -- relationship browsing, knowledge-state views, cross-entity navigation
**Confidence:** HIGH

## Summary

Phase 6 extends the Phase 5 exploration workspace with three capabilities: (1) a standalone Relationships tab for project-wide relationship browsing, (2) structured relationship and knowledge sections inside the character detail panel, and (3) in-place cross-entity navigation with session-local back history. The work is predominantly frontend component additions and backend API extensions. No new database tables are needed -- relationships already live in `attributes_json["relationships"]` on character records, and knowledge facts will be assembled from existing attributes and evidence records.

The backend needs two additions: a new `GET /projects/{id}/exploration/relationships` endpoint returning project-wide relationships, and an extension to the existing character detail response to include structured `relationships` and `knowledgeFacts` arrays. The frontend needs four new components (`ProjectRelationshipsView`, `ProjectRelationshipSection`, `ProjectKnowledgeSection`, `ProjectDetailBackButton`) and modifications to `ProjectExplorationWorkspace` and `ProjectCharacterDetail`. The existing `ProjectEvidenceDrawer` is reused without structural changes.

**Primary recommendation:** Build backend API extensions first (relationship list endpoint + extended character detail response), then frontend components in dependency order: navigation history infrastructure, relationship section, knowledge section, standalone relationships tab.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Relationships appear in two places: (1) a Relationships section inside the existing character detail panel showing connected entities with type and evidence count, and (2) a new standalone "Relationships" tab in the exploration workspace alongside "Characters" and "Timeline" for project-wide relationship browsing.
- **D-02:** The character detail relationship section serves as a quick navigation surface; the standalone Relationships tab serves users who want to browse all connections across the project.
- **D-03:** The existing `relatedEntities: string[]` in `ExplorationCharacterDetailResponse` must be replaced or supplemented with structured relationship data including the related entity's recordId, relationship type, and evidence count so the frontend can link through and open evidence.
- **D-04:** The knowledge-state view for a character shows extracted facts (what the model surfaced about that character's role, knowledge, relationships, and significant events) alongside the source evidence that supports each fact, organized by story section/narrative order.
- **D-05:** This view lives inside the character detail panel as a "Knowledge" section or tab -- it does not require a separate top-level navigation entry.
- **D-06:** v1 scope stays narrow: facts come from the already-extracted attributes and evidence records; no new inference pass is required. The view renders what the extraction already produced in a structured, section-ordered way.
- **D-07:** Clicking a related entity (character, event, location, organization) in the relationship section loads that entity's detail in the same panel -- in-place swap. A back button or breadcrumb trail lets the user retrace their path.
- **D-08:** Navigation history is local to the exploration session (not URL-based breadcrumbs); the back affordance is sufficient for v1.
- **D-09:** The exploration workspace's shared filter/search/spoiler state from Phase 5 is preserved during in-place relationship navigation.
- **D-10:** Relationship evidence reuses the existing `ProjectEvidenceDrawer` pattern from Phase 5. Clicking the evidence count on a relationship entry opens the drawer showing excerpt text and source span -- consistent with character and event evidence behavior.
- **D-11:** No new drawer component is needed; the existing evidence drawer can be parameterized for relationship context.

### Claude's Discretion
- Exact layout of the Relationships tab (list vs. grouped by entity type vs. graph-adjacent table)
- Exact layout of the Knowledge section within character detail (accordion vs. flat section vs. tabbed sub-panel)
- Back/breadcrumb visual design within the detail panel
- Empty states when no relationships or knowledge facts are extracted
- API shape for the new relationship list endpoint (beyond the structured relationship requirement in D-03)

### Deferred Ideas (OUT OF SCOPE)
- Graph visualization (node/edge canvas) -- visual graph navigation is a natural Phase 7+ feature once the relationship data model is proven
- Knowledge-state spoiler filtering (what did this character know *before* chapter N) -- the spoiler-aware version of KNOW-01 deferred; v1 shows all facts ordered by section
- Relationship editing from the exploration surface -- curation remains the correction surface (Phase 4 decision)
- Automated relationship inference beyond what extraction already produced -- out of v1 scope per PROJECT.md
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| CHAR-03 | User can navigate from a character to related events and relationships | Cross-entity navigation infrastructure (D-07, D-08): navigation history stack in workspace state, entity detail loader that handles multiple record types, back button component |
| REL-01 | User can view extracted relationships between characters and other story entities | Standalone Relationships tab (D-01) + Relationship section in character detail (D-01, D-02): new `ProjectRelationshipsView` component, new `ProjectRelationshipSection` component, new API endpoint for project-wide relationships |
| REL-02 | User can inspect what narrative evidence supports an extracted relationship | Evidence drawer reuse (D-10, D-11): parameterize `ProjectEvidenceDrawer` for relationship context, wire evidence count badges as drawer triggers |
| KNOW-01 | User can view the extracted knowledge state for a character within the scope supported by v1 extraction | Knowledge section in character detail (D-04, D-05, D-06): new `ProjectKnowledgeSection` component, extended character detail API response with `knowledgeFacts` array assembled from attributes + evidence |
| EXP-03 | User can navigate between connected characters, events, and relationships without losing project context | Filter/search/spoiler state preservation (D-09) + in-place navigation (D-07): workspace state architecture preserves `ExplorationQueryParams` across entity swaps |
</phase_requirements>

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Next.js | 15.x (existing) | Frontend framework | Already in use, no change needed [VERIFIED: project package.json] |
| React | 19.x (existing) | UI library | Already in use, no change needed [VERIFIED: project package.json] |
| FastAPI | 0.135.x (existing) | Backend API framework | Already in use, locked in pyproject.toml [VERIFIED: services/api/pyproject.toml] |
| SQLAlchemy | 2.0.49 (existing) | ORM for data access | Already in use, no change needed [VERIFIED: services/api/pyproject.toml] |

### Supporting

No new libraries are needed for Phase 6. All work uses existing project dependencies.

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Pydantic | (existing via FastAPI) | Response schema validation | New response schemas for relationship and knowledge data |

### Alternatives Considered

None. Phase 6 is purely additive to the existing stack.

## Architecture Patterns

### Recommended Project Structure

```
services/api/app/
├── services/project_exploration.py     # Extended: relationship list, knowledge facts assembly
├── repositories/project_exploration.py # Extended: relationship-aware queries
├── schemas/projects.py                 # Extended: new response types
├── api/projects.py                     # Extended: new endpoint

apps/web/src/components/project/
├── project-exploration-workspace.tsx    # Modified: +relationships view, navigation history
├── project-character-detail.tsx        # Modified: +relationship section, knowledge section, back nav
├── project-relationships-view.tsx      # NEW: standalone relationships tab
├── project-relationship-section.tsx    # NEW: inline relationship list in character detail
├── project-knowledge-section.tsx       # NEW: knowledge facts with evidence in character detail
├── project-detail-back-button.tsx      # NEW: back navigation affordance

apps/web/src/lib/api/
├── contracts.ts                        # Extended: new types
├── projects.ts                         # Extended: new API functions
```

### Pattern 1: Navigation History Stack

**What:** A local React state array that tracks entity navigation history for in-place detail swaps.
**When to use:** When the user clicks a related entity in the relationship section (CHAR-03, EXP-03).
**Example:**
```typescript
// Source: Derived from D-07, D-08 decisions and existing selectedCharacterId pattern
type NavigationEntry = {
  entityType: "character" | "event" | "location" | "organization";
  entityId: string;
};

const [navigationHistory, setNavigationHistory] = useState<NavigationEntry[]>([]);

function navigateToEntity(entityType: string, entityId: string) {
  // Push current selection onto history
  if (selectedCharacterId) {
    setNavigationHistory((prev) => [
      ...prev,
      { entityType: "character", entityId: selectedCharacterId },
    ]);
  }
  // Load new entity detail
  setSelectedCharacterId(entityId);
}

function navigateBack() {
  setNavigationHistory((prev) => {
    const next = [...prev];
    const last = next.pop();
    if (last) {
      setSelectedCharacterId(last.entityId);
    }
    return next;
  });
}
```

### Pattern 2: Relationship Data Extraction from Attributes

**What:** Extract structured relationship data from `attributes_json["relationships"]` which is already normalized by the curation repository.
**When to use:** Building the new exploration relationship response.
**Example:**
```python
# Source: services/api/app/repositories/project_curation.py _relationship_list()
# Relationships are already stored as normalized dicts with fields:
# {"id": str, "targetName": str, "relationshipType": str, "summary": str}
# The exploration service reads these from view.attributes["relationships"]
```

### Pattern 3: Knowledge Facts Assembly from Existing Data

**What:** Assemble knowledge facts from character attributes (summary, roles, aliases, relationships) cross-referenced with evidence records, ordered by narrative section.
**When to use:** Building the `knowledgeFacts` array in the character detail response.
**Example:**
```python
# Source: Derived from D-04, D-06 decisions
# Knowledge facts are assembled from:
# 1. Character summary -> fact about character's role/identity
# 2. Character attributes (roles, aliases) -> facts about known roles/names
# 3. Character relationships -> facts about connections
# Each fact is associated with evidence that supports it, ordered by section label
```

### Anti-Patterns to Avoid

- **Creating new database tables for relationships or knowledge facts:** The data already exists in `attributes_json` and `evidence_links`. Phase 6 reads and shapes existing data, not creates new storage. [VERIFIED: codebase inspection of project_curation.py]
- **URL-based navigation history:** Per D-08, navigation is session-local. Do not push browser history entries or use URL params for the entity navigation stack.
- **Duplicating the evidence drawer:** Per D-10 and D-11, reuse `ProjectEvidenceDrawer` with parameterized title and empty message. Do not create a separate relationship evidence component.
- **Resetting filter state on entity navigation:** Per D-09, shared filter/search/spoiler state must persist when the user navigates between entities.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Evidence display for relationships | New evidence viewer component | Existing `ProjectEvidenceDrawer` with parameterized props | Already handles excerpt text, source span, chapter labels; just needs different title/empty message |
| Relationship data normalization | Custom relationship parsing | Existing `_relationship_list()` in `project_curation.py` | Already normalizes `targetName`, `relationshipType`, `summary` with stable IDs |
| Filter/search state management | New state management layer | Existing `ExplorationQueryParams` + `filters` state in workspace | Filters already shared across characters and timeline; relationships tab just plugs into the same state |

**Key insight:** Phase 6 is an extension phase, not a foundation phase. Almost every data pathway and UI pattern already exists -- the work is wiring new views to existing infrastructure.

## Common Pitfalls

### Pitfall 1: Relationship Target Resolution -- Names vs. Record IDs

**What goes wrong:** The existing relationship data in `attributes_json["relationships"]` stores `targetName` as a string but does NOT store a `targetRecordId`. The UI spec requires `targetRecordId` for navigation linking.
**Why it happens:** Extraction produces relationship stubs with target names, not foreign keys to other records.
**How to avoid:** The backend must resolve `targetName` to a matching record ID by searching other curated/narrative records in the same project by canonical name or alias. This resolution must handle: (a) no match found (render name without link), (b) multiple matches (pick the first active match), (c) case-insensitive matching.
**Warning signs:** Clicking a relationship entity name does nothing or navigates to the wrong entity.

### Pitfall 2: Navigation History Stack Growing Unbounded

**What goes wrong:** If the user clicks through many entities, the navigation history array grows without limit.
**Why it happens:** No cap on stack depth.
**How to avoid:** Cap the navigation history at a reasonable depth (e.g., 20 entries). When the cap is reached, drop the oldest entry.
**Warning signs:** Memory growth in long exploration sessions.

### Pitfall 3: Knowledge Facts Assembly -- Empty or Duplicate Facts

**What goes wrong:** The knowledge section renders duplicate facts or shows nothing when attributes have data.
**Why it happens:** Character attributes have overlapping data -- summary text may repeat in evidence excerpts, or roles may appear in both attributes and relationship descriptions.
**How to avoid:** Deduplicate facts by content. Use evidence `chapter_label` for section ordering. If a character has no structured attributes beyond name/summary, show the summary as the single knowledge fact with its supporting evidence rather than an empty state.
**Warning signs:** Knowledge section is always empty despite the character having evidence records.

### Pitfall 4: Tab Switching Resetting Detail Selection

**What goes wrong:** Switching from Characters to Relationships tab and back loses the selected character.
**Why it happens:** If the view state change triggers cleanup of character selection or navigation history.
**How to avoid:** Each tab should own its own selection state. The workspace already preserves `selectedCharacterId` independently of `view`. Navigation history should be scoped per tab (reset on tab switch per UI spec) but entity selection should persist.
**Warning signs:** User clicks Characters -> selects entity -> switches to Relationships -> switches back -> no entity selected.

### Pitfall 5: Evidence Drawer Context Confusion

**What goes wrong:** The evidence drawer shows character evidence when the user clicked a relationship evidence count.
**Why it happens:** The drawer reads from `characterDetail?.evidence` regardless of what triggered it.
**How to avoid:** Introduce a "drawer source" state that distinguishes between character evidence, timeline evidence, and relationship evidence. When the user clicks a relationship evidence badge, filter the evidence array to items relevant to that specific relationship.
**Warning signs:** Evidence in the drawer does not match the relationship the user clicked on.

## Code Examples

### Backend: New Exploration Relationship Item Schema

```python
# Source: Derived from UI Spec types + existing CamelModel pattern in schemas/projects.py
class ExplorationRelationshipItem(CamelModel):
    relationship_id: str = Field(
        validation_alias="relationshipId",
        serialization_alias="relationshipId",
    )
    source_record_id: str = Field(
        validation_alias="sourceRecordId",
        serialization_alias="sourceRecordId",
    )
    source_canonical_name: str = Field(
        validation_alias="sourceCanonicalName",
        serialization_alias="sourceCanonicalName",
    )
    source_record_type: NarrativeRecordType = Field(
        validation_alias="sourceRecordType",
        serialization_alias="sourceRecordType",
    )
    target_record_id: str = Field(
        validation_alias="targetRecordId",
        serialization_alias="targetRecordId",
    )
    target_canonical_name: str = Field(
        validation_alias="targetCanonicalName",
        serialization_alias="targetCanonicalName",
    )
    target_record_type: NarrativeRecordType = Field(
        validation_alias="targetRecordType",
        serialization_alias="targetRecordType",
    )
    relationship_type: str = Field(
        validation_alias="relationshipType",
        serialization_alias="relationshipType",
    )
    summary: str | None = None
    evidence_count: int = Field(
        validation_alias="evidenceCount",
        serialization_alias="evidenceCount",
    )
```

### Backend: Knowledge Fact Schema

```python
# Source: Derived from UI Spec types + existing CamelModel pattern
class ExplorationKnowledgeFact(CamelModel):
    fact_id: str = Field(
        validation_alias="factId",
        serialization_alias="factId",
    )
    description: str
    section_label: str | None = Field(
        default=None,
        validation_alias="sectionLabel",
        serialization_alias="sectionLabel",
    )
    narrative_order: int | None = Field(
        default=None,
        validation_alias="narrativeOrder",
        serialization_alias="narrativeOrder",
    )
    evidence: list[CuratedEvidenceItemResponse] = Field(default_factory=list)
```

### Backend: Target Name Resolution

```python
# Source: Derived from existing _related_entities() pattern in project_exploration.py
def _resolve_target_record_id(
    views: list[CuratedRecordView],
    target_name: str,
) -> tuple[str, str] | None:
    """Resolve a relationship target name to (record_id, record_type).

    Returns None if no matching record is found.
    """
    target_lower = target_name.lower().strip()
    for view in views:
        if view.canonical_name.lower().strip() == target_lower:
            return str(view.record_id), view.record_type
        aliases = view.attributes.get("aliases")
        if isinstance(aliases, list):
            for alias in aliases:
                if str(alias).lower().strip() == target_lower:
                    return str(view.record_id), view.record_type
    return None
```

### Frontend: Relationship Section Click Handler

```typescript
// Source: Derived from existing onSelect pattern in ProjectCharacterAtlas
type ProjectRelationshipSectionProps = {
  relationships: ExplorationRelationshipItem[];
  onEntityClick: (recordId: string, recordType: string) => void;
  onEvidenceClick: (relationshipId: string) => void;
};
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| `relatedEntities: string[]` flat name list | `relationships: ExplorationRelationshipItem[]` structured array | Phase 6 | Enables navigation linking and evidence drilling |
| No knowledge view | `knowledgeFacts: ExplorationKnowledgeFact[]` in character detail | Phase 6 | Surfaces extraction payoff to users |
| Single entity type in detail panel | Multi-type entity detail loading via navigation stack | Phase 6 | Enables cross-entity exploration without leaving context |

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Knowledge facts can be assembled from existing character attributes (summary, roles) cross-referenced with evidence records without a new extraction pass | Architecture Patterns / Pattern 3 | If attributes lack structured fact data, the knowledge section may be too thin -- would need to fall back to rendering evidence grouped by section as the "fact" content |
| A2 | Relationship target names in `attributes_json["relationships"][].targetName` will match canonical names or aliases of other records in the same project with sufficient accuracy for linking | Common Pitfalls / Pitfall 1 | If extraction produces target names that don't match any record, many relationships will render without navigation links |
| A3 | The existing evidence drawer can distinguish relationship evidence from character evidence by filtering on matching excerpt text or evidence link context | Common Pitfalls / Pitfall 5 | If evidence links don't carry relationship context, the drawer may not be able to isolate relationship-specific evidence |

**A1 is the most critical assumption.** The decision D-06 explicitly states "facts come from the already-extracted attributes and evidence records; no new inference pass is required." But the extraction output may not have structured "facts" as such -- it has a summary string, aliases, roles, and relationships. The knowledge section implementation will need to decompose these into presentable fact cards. If the attributes are too sparse, the fallback is grouping evidence excerpts by section label and presenting them as the knowledge view.

## Open Questions

1. **What attributes does extraction actually produce for characters?**
   - What we know: `aliases`, `relationships`, `roles` are confirmed in test fixtures and curation code. `summary` is a top-level field.
   - What's unclear: Are there other structured attributes (e.g., `significantEvents`, `motivations`, `factions`) that extraction produces and that should feed into knowledge facts?
   - Recommendation: Inspect a real extracted record's `attributes_json` to understand the full shape. If attributes are sparse, use evidence excerpts grouped by section as the knowledge fact content.

2. **How should relationship evidence be filtered?**
   - What we know: Evidence links connect to narrative records via `evidence_link_id`. Each character has evidence records.
   - What's unclear: There is no direct link between a specific relationship entry in `attributes_json` and specific evidence links. Evidence supports the whole character record, not individual relationships.
   - Recommendation: For v1, show all character evidence when a relationship evidence count is clicked, with a note that evidence supports the character's overall narrative context. Alternatively, text-match the relationship target name against evidence excerpt text to filter relevant excerpts.

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 8.4.x |
| Config file | `services/api/pyproject.toml` `[tool.pytest.ini_options]` |
| Quick run command | `cd services/api && python -m pytest tests/services/test_project_exploration.py -x` |
| Full suite command | `cd services/api && python -m pytest tests/ -x` |

### Phase Requirements to Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| REL-01 | Relationship list endpoint returns structured items | unit | `cd services/api && python -m pytest tests/services/test_project_exploration.py::test_list_project_exploration_relationships -x` | No -- Wave 0 |
| REL-02 | Relationship evidence filtering returns relevant evidence | unit | `cd services/api && python -m pytest tests/services/test_project_exploration.py::test_relationship_evidence_filtering -x` | No -- Wave 0 |
| KNOW-01 | Character detail includes knowledge facts ordered by section | unit | `cd services/api && python -m pytest tests/services/test_project_exploration.py::test_character_detail_includes_knowledge_facts -x` | No -- Wave 0 |
| CHAR-03 | Character detail returns structured relationships with target record IDs | unit | `cd services/api && python -m pytest tests/services/test_project_exploration.py::test_character_detail_structured_relationships -x` | No -- Wave 0 |
| EXP-03 | Exploration API preserves filter params across relationship queries | unit | `cd services/api && python -m pytest tests/services/test_project_exploration.py::test_relationship_list_respects_filters -x` | No -- Wave 0 |

### Sampling Rate
- **Per task commit:** `cd services/api && python -m pytest tests/services/test_project_exploration.py -x`
- **Per wave merge:** `cd services/api && python -m pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `tests/services/test_project_exploration.py` -- add tests for relationship list, knowledge facts, structured relationships, filter preservation
- [ ] `tests/api/test_project_exploration.py` -- add API-level tests for new relationship endpoint and extended character detail response

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | N/A (no auth in v1) |
| V3 Session Management | no | N/A |
| V4 Access Control | no | N/A (single-user, project-scoped) |
| V5 Input Validation | yes | Pydantic schema validation on query params (existing pattern) |
| V6 Cryptography | no | N/A |

### Known Threat Patterns

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Query parameter injection in exploration filters | Tampering | Pydantic validation + SQLAlchemy parameterized queries (existing) |
| Path traversal in record_id URL params | Tampering | UUID validation via FastAPI path parameter typing (existing) |

Phase 6 introduces no new security surface beyond what Phase 5 established. All new endpoints follow the same project-scoped, UUID-validated, Pydantic-schema pattern.

## Sources

### Primary (HIGH confidence)
- `services/api/app/repositories/project_curation.py` -- relationship data model, `_relationship_list()` normalization, `CuratedRecordView` dataclass
- `services/api/app/services/project_exploration.py` -- existing exploration service, `_related_entities()` extraction
- `services/api/app/schemas/projects.py` -- existing CamelModel response patterns
- `apps/web/src/lib/api/contracts.ts` -- existing TypeScript contract types
- `apps/web/src/components/project/project-exploration-workspace.tsx` -- workspace state architecture
- `apps/web/src/components/project/project-character-detail.tsx` -- current detail component
- `apps/web/src/components/project/project-evidence-drawer.tsx` -- reusable evidence component
- `.planning/phases/06-relationship-knowledge-views/06-UI-SPEC.md` -- UI design contract with component inventory, layout, interaction, and state contracts
- `.planning/phases/06-relationship-knowledge-views/06-CONTEXT.md` -- locked decisions D-01 through D-11

### Secondary (MEDIUM confidence)
- `.planning/phases/05-exploration-ui/05-CONTEXT.md` -- Phase 5 decisions establishing workspace patterns

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- no new libraries, all existing dependencies
- Architecture: HIGH -- patterns directly derived from existing codebase and UI spec
- Pitfalls: HIGH -- identified from concrete codebase analysis (relationship target resolution gap, evidence filtering ambiguity)
- Knowledge facts assembly: MEDIUM -- depends on assumption A1 about extraction output shape

**Research date:** 2026-04-13
**Valid until:** 2026-04-27 (stable -- no external dependencies or version changes)
