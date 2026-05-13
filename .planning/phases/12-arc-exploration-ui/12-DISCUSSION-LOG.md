# Phase 12: Arc Exploration UI - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-13
**Phase:** 12-arc-exploration-ui
**Areas discussed:** Arcs tab & workspace integration, Timeline order toggle, Arc CRUD interactions, Event-arc assignment

---

## Arcs tab & workspace integration

| Option | Description | Selected |
|--------|-------------|----------|
| 5th tab (Characters / Timeline / Relationships / Graph / Arcs) | Consistent with existing tab pattern | ✓ |
| Nested under Timeline tab | Arcs as sub-view within Timeline | |
| Sidebar panel alongside timeline | Persistent sidebar when Timeline active | |

**Arc list layout:**

| Option | Description | Selected |
|--------|-------------|----------|
| Collapsed cards, expand to see events | Name, origin badge, event count; expand inline | ✓ |
| Always-expanded list | All events visible immediately | |
| Arc cards link to arc detail page | Full detail view on click | |

**Cross-tab link:**

| Option | Description | Selected |
|--------|-------------|----------|
| No link — tabs stay independent | Simpler, each tab is its own lens | ✓ |
| Selecting arc highlights events in Timeline | Cross-tab state, more connected UX | |

---

## Timeline order toggle

| Option | Description | Selected |
|--------|-------------|----------|
| Inside Timeline tab header, above event list | Contextual, only visible when Timeline active | ✓ |
| In the shared exploration filter bar | Visible on all tabs | |

**Default order:**

| Option | Description | Selected |
|--------|-------------|----------|
| Narrative order (story position) | Matches story reading flow | ✓ |
| Chronological order (in-world time) | Useful for complex timelines | |

**Toggle UI style:**

| Option | Description | Selected |
|--------|-------------|----------|
| Segmented button / tab-style | Two buttons, active highlighted — mirrors TabsList | ✓ |
| Icon + label toggle switch | Single switch, compact | |
| Dropdown select | Scalable for future sort modes | |

---

## Arc CRUD interactions

**Create arc:**

| Option | Description | Selected |
|--------|-------------|----------|
| Inline 'New arc' button, expands to name input | No modal, inline-first | ✓ |
| Floating action button opens modal form | Modal with name + description | |
| You decide | Claude picks | |

**Rename/delete arc:**

| Option | Description | Selected |
|--------|-------------|----------|
| Inline pencil (edit) + trash (delete) icons | In-place, consistent with curation | ✓ |
| Three-dot context menu | Hidden until needed | |
| You decide | Claude picks | |

**Delete confirmation:**

| Option | Description | Selected |
|--------|-------------|----------|
| Inline confirmation (Confirm delete? Yes/Cancel) | No modal, matches curation pattern | ✓ |
| Modal confirmation dialog | Heavier but explicit | |
| Immediate with undo toast | Fast, risky without backend undo support | |

---

## Event-arc assignment

**Add events:**

| Option | Description | Selected |
|--------|-------------|----------|
| Event picker inside expanded arc card (shadcn Command) | In-context, searchable | ✓ |
| Checkboxes in Timeline tab + 'Add to arc' | Multi-select in Timeline | |
| You decide | Claude picks | |

**Remove events:**

| Option | Description | Selected |
|--------|-------------|----------|
| X button on event row in expanded arc card | Direct, discoverable | ✓ |
| Uncheck in event picker | Unified add/remove surface | |

**Arc badges in Timeline:**

| Option | Description | Selected |
|--------|-------------|----------|
| Yes — small arc name badges on timeline event cards | Shows membership at a glance | ✓ |
| No — arc membership only visible in Arcs tab | Cleaner Timeline | |

---

## Claude's Discretion

- Arc tab icon choice (lucide icon)
- Expand/collapse animation for arc cards
- Event picker debounce behavior
- Empty state for Arcs tab
- Badge color for arc badges in Timeline
- Focus/keyboard behavior in inline edit fields

## Deferred Ideas

None.
