# Feature Research

**Domain:** Narrative intelligence platform for fans and lore explorers
**Researched:** 2026-04-09
**Confidence:** MEDIUM

## Feature Landscape

### Table Stakes (Users Expect These)

Features users assume exist. Missing these = product feels incomplete.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Story ingestion and reprocessing | Users expect to upload a source text and get a usable project without manual setup. NotebookLM and manuscript-analysis tools normalized source upload as the entry point. | MEDIUM | Support PDF, DOCX, pasted text, and basic retry/reprocess flow. |
| Structured entity extraction | A narrative product must produce characters, locations, organizations, items, and events, not just a blob of notes. | HIGH | Extraction quality drives perceived product quality more than UI polish. |
| Linked entity pages | Lore explorers expect every character/event/location to have its own page with backlinks and cross-links, similar to wiki and worldbuilding products. | MEDIUM | Include aliases, short summaries, appearances, related entities, and source references. |
| Timeline and event browsing | Users expect chronology, especially when exploring long stories with flashbacks, arcs, or parallel plotlines. | HIGH | Needs sortable events plus fuzzy/relative time support when exact dates are absent. |
| Search, filters, and fast navigation | Lore exploration fails if users cannot quickly find a name, event, tag, or relationship. | MEDIUM | Search should span entities, aliases, and event text. Filters should cover character, chapter, arc, and location. |
| Relationship graph or relationship view | Users expect to understand who knows whom, who is related, and how entities connect. | HIGH | v1 can ship a focused relationship view without full graph-database-grade visualization. |
| Source-grounded evidence display | Users need to trust extracted claims and inspect the passage they came from. Without provenance, correction becomes guesswork. | HIGH | Every extracted fact should show supporting passages or chapter references. |
| Manual correction and curation | Extraction errors are guaranteed. Users expect to edit names, merge duplicates, fix events, and adjust relationships. | HIGH | This is a hard requirement for v1 because trust depends on recoverability. |
| Persistent projects and saved state | Fans exploring a large story expect to return later without losing curation work. | MEDIUM | Include autosave, project status, and resumable processing state. |
| Spoiler-aware exploration controls | Lore products routinely need private/secret access layers or spoiler markers. Fans expect to avoid future-story spoilers when possible. | MEDIUM | For v1, simple modes such as "full story" vs "up to chapter/episode X" are enough. |

### Differentiators (Competitive Advantage)

Features that set the product apart. Not required, but valuable.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Character knowledge state tracking | Lets users explore not just what happened, but who knows what and when they learned it. This is rare and strongly aligned with narrative intelligence. | HIGH | This is the clearest product differentiator in the current project vision. |
| Source-grounded narrative Q&A | Makes the platform feel intelligent instead of static: users ask "When did X learn Y?" and get cited answers. | HIGH | Only valuable if answers are grounded in project sources and linked to evidence. |
| Contradiction and ambiguity surfacing | Highlighting competing interpretations, uncertain timelines, or conflicting evidence helps fans explore lore deeply without pretending extraction is perfect. | HIGH | Frame as "possible conflicts" or "needs review", not definitive plot-hole detection in v1. |
| Multi-view synchronization | Clicking a character should update timeline, relationship, and evidence panes together. This creates an "explorable story map" experience rather than separate tools. | HIGH | Strong UX differentiator even if underlying features are individually common. |
| Arc and subplot clustering | Automatically grouping events into arcs, factions, mysteries, or themes reduces the work of understanding large stories. | HIGH | Useful after base extraction is reliable; likely v1.x rather than launch. |
| Comparative view across adaptations or editions | Fans often compare book vs show vs screenplay versions. This is differentiated and valuable for lore communities. | HIGH | Defer until the single-story workflow is strong. |
| Public read-only lore atlas sharing | A polished public share mode turns private analysis into a fan-facing artifact. | MEDIUM | Read-only first; community editing should remain out of v1. |

### Anti-Features (Commonly Requested, Often Problematic)

Features that seem good but create problems.

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|-----------------|-------------|
| AI character chat / roleplay personas in v1 | Feels flashy and marketable. Fans like talking to characters. | Pulls the product toward entertainment and hallucination, not trustworthy lore exploration. It also dilutes effort away from extraction quality and provenance. | Ship source-grounded Q&A about the story world, not freeform persona simulation. |
| Automatic plot-hole detection as a launch promise | Sounds like the ultimate narrative intelligence feature. | High false-positive risk, subjective outputs, and weak user trust before the base graph is accurate. The project context already marks this out of scope for v1. | Start with contradiction flags and "needs review" signals backed by evidence. |
| Open public wiki editing in v1 | Community contribution sounds like fast content growth. | Adds moderation, abuse, permissions, versioning, and canon-dispute problems before the single-user workflow is stable. | Use single-owner projects and optional read-only sharing first. |
| Full authoring suite for writers | Seems efficient to merge analysis and creation into one platform. | Expands scope into drafting, outlining, and editing tools where strong incumbents already exist. | Stay focused on ingestion, exploration, and correction for existing stories. |
| Highly custom worldbuilding modules at launch | Worldbuilding tools often offer calendars, species systems, magic systems, and custom templates. | These features fit original-world creation more than fan lore exploration and would sprawl schema design early. | Hardcode a small core schema for characters, events, locations, organizations, and knowledge states. |
| Real-time collaborative editing in v1 | Teams and communities may want simultaneous editing. | Operationally expensive and unnecessary for early validation. Conflict resolution and permissions become major hidden work. | Support async edits, version history, and simple sharing later. |

## Feature Dependencies

```text
Story ingestion and reprocessing
    └──requires──> Structured entity extraction
                         ├──requires──> Linked entity pages
                         ├──requires──> Timeline and event browsing
                         ├──requires──> Relationship graph or relationship view
                         └──requires──> Source-grounded evidence display

Source-grounded evidence display
    └──enables──> Manual correction and curation
                        └──enables──> Persistent projects and saved state

Structured entity extraction
    └──enables──> Spoiler-aware exploration controls

Linked entity pages
    └──enhances──> Search, filters, and fast navigation

Source-grounded evidence display
    └──enables──> Source-grounded narrative Q&A
                        └──enables──> Contradiction and ambiguity surfacing

Timeline and event browsing
    └──enables──> Character knowledge state tracking

Open public wiki editing
    └──conflicts──> v1 scope discipline

AI character chat / roleplay personas
    └──conflicts──> Trustworthy source-grounded analysis
```

### Dependency Notes

- **Structured entity extraction requires story ingestion:** no useful narrative graph exists until the platform can reliably parse uploaded source material.
- **Linked pages, timeline, relationships, and evidence all depend on extraction:** these are presentation layers over the same core narrative model.
- **Manual correction requires evidence display:** users cannot confidently fix model mistakes if they cannot inspect the supporting passage.
- **Character knowledge tracking depends on timeline quality:** "who knew what when" breaks if event ordering is unreliable.
- **Narrative Q&A depends on provenance:** without grounded evidence, the feature becomes generic chat and undermines trust.
- **Open community editing conflicts with v1:** it multiplies product surface area before the core single-user workflow is validated.

## MVP Definition

### Launch With (v1)

Minimum viable product for validating fan and lore exploration.

- [ ] Story ingestion and reprocessing — the product must turn source material into a project with minimal setup friction.
- [ ] Structured entity extraction — characters, events, locations, organizations, and relationships are the minimum useful narrative substrate.
- [ ] Linked entity pages — users need a stable place to inspect each extracted concept.
- [ ] Timeline and event browsing — chronology is core to lore exploration.
- [ ] Search, filters, and fast navigation — large stories are unusable without retrieval.
- [ ] Source-grounded evidence display — trust and correction depend on provenance.
- [ ] Manual correction and curation — extraction quality will not be good enough without user repair tools.
- [ ] Persistent projects and saved state — lore exploration is multi-session by default.
- [ ] Basic spoiler-aware exploration controls — enough to support "show me only what is known up to this point."

### Add After Validation (v1.x)

- [ ] Character knowledge state tracking — add once the event model and provenance model are stable.
- [ ] Source-grounded narrative Q&A — add when evidence retrieval is reliable enough to keep answers trustworthy.
- [ ] Multi-view synchronization — add when base views exist and usage patterns show users moving between them heavily.
- [ ] Contradiction and ambiguity surfacing — add when the system can flag uncertainty without overclaiming.
- [ ] Public read-only lore atlas sharing — add when users want to publish curated outputs, not just explore privately.

### Future Consideration (v2+)

- [ ] Arc and subplot clustering — valuable but depends on better extraction and narrative segmentation.
- [ ] Comparative view across adaptations or editions — powerful, but only after single-story workflows are robust.
- [ ] Community contribution workflows — requires moderation, permissions, and canon governance.
- [ ] Writer-facing authoring workflows — adjacent market, not the first one to win.

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Story ingestion and reprocessing | HIGH | MEDIUM | P1 |
| Structured entity extraction | HIGH | HIGH | P1 |
| Linked entity pages | HIGH | MEDIUM | P1 |
| Timeline and event browsing | HIGH | HIGH | P1 |
| Search, filters, and fast navigation | HIGH | MEDIUM | P1 |
| Source-grounded evidence display | HIGH | HIGH | P1 |
| Manual correction and curation | HIGH | HIGH | P1 |
| Persistent projects and saved state | HIGH | MEDIUM | P1 |
| Basic spoiler-aware exploration controls | MEDIUM | MEDIUM | P1 |
| Character knowledge state tracking | HIGH | HIGH | P2 |
| Source-grounded narrative Q&A | HIGH | HIGH | P2 |
| Contradiction and ambiguity surfacing | MEDIUM | HIGH | P2 |
| Multi-view synchronization | MEDIUM | HIGH | P2 |
| Public read-only lore atlas sharing | MEDIUM | MEDIUM | P2 |
| Comparative adaptation view | MEDIUM | HIGH | P3 |

## Competitor Feature Analysis

| Feature | Competitor A | Competitor B | Our Approach |
|---------|--------------|--------------|--------------|
| Linked entities and cross-references | World Anvil emphasizes article linking, search, categories, and cross-reference between world elements. | Kanka emphasizes linked entities via mentions, modular entity types, and quick lookup. | Match the navigability, but make links extraction-driven rather than manually authored first. |
| Timelines and chronology | World Anvil heavily promotes interactive timelines and parallel histories. | Kanka includes timelines and calendars as core organizational tools. | Ship a cleaner event-first timeline tied directly to evidence and entity pages. |
| Search and retrieval | World Anvil markets global search and tag-based findability. | Kanka positions "everything in one place" with quick lookup as a core value. | Search must span extracted entities, aliases, evidence, and story sections, not just page titles. |
| Grounded AI interaction | NotebookLM popularized source-grounded chat with inline citations over uploaded sources. | AutoCrit emphasizes automated structural analysis over uploaded manuscripts. | Combine grounded Q&A with explorable structured story data, instead of shipping only chat or only reports. |
| Advanced narrative analysis | AutoCrit markets plot, pacing, conflict, POV, and consistency analysis. | Traditional lore tools are weaker here and focus more on organization. | Defer definitive plot-hole detection; start with evidence-backed ambiguity and contradiction flags. |

## Sources

- Google NotebookLM Help: official feature overview covering uploaded sources, grounded chat with inline citations, and transformation features. https://support.google.com/notebooklm/answer/16164461?hl=en
- Kanka official site: official summary of core worldbuilding features including calendars, interactive maps, timelines, organizations, permissions, and linked entities. https://kanka.io/
- World Anvil official features page: official description of interactive maps, timelines, global search, cross-referencing, organization, spoiler/secrets controls, and access control. https://www.worldanvil.com/ironspire
- AutoCrit Story Analyzer product page: current example of manuscript upload plus structural analysis around plot development, character consistency, conflict resolution, pacing, and POV. https://www.autocrit.com/autocrit-story-analyzer-book-editing-ai-manuscript-analysis-lifetime-g/
- Fandom Community Central: current wiki-oriented expectations around searchable pages, categories, maps, discussions, and collaborative community structure. https://community.fandom.com/wiki/Help:Start_a_new_community

---
*Feature research for: Narrative intelligence platform for fans and lore explorers*
*Researched: 2026-04-09*
