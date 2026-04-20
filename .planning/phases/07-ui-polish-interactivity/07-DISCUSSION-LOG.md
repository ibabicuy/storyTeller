# Phase 7: UI Polish & Interactivity - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions captured in CONTEXT.md — this log preserves the analysis.

**Date:** 2026-04-15
**Phase:** 07-ui-polish-interactivity
**Mode:** discuss (interactive)
**Areas analyzed:** Animation stack, Motion vibe, Design-system formalization, Scope breadth, Icon system, Reduced motion, shadcn retrofit shape, Palette direction, Dark-mode parity

## Gray Areas Presented

1. Animation stack (CSS-only / Framer Motion / Motion One)
2. Motion vibe (editorial / snappy spring / ultra-subtle)
3. Design-system formalization (stay hand-rolled / shadcn retrofit / leave as-is)
4. Scope breadth (exploration-only / most routes / + dark mode)
5. Icon system (text/Unicode / lightweight set / hand-rolled SVG sprite)
6. `prefers-reduced-motion` respect (yes / no)

## User Selections

| Area | Choice | Notes |
|------|--------|-------|
| Gray areas to discuss | All four (animation stack, vibe, design system, scope) | Rest handled as Claude's Discretion or locked via targeted questions |
| Icon system | Add lightweight icon set | lucide-react defaulted since shadcn was chosen |
| Reduced motion | Yes — respect `prefers-reduced-motion` | Recommended |
| Animation stack | Framer Motion (Recommended) | Full vocabulary needed for UI-02 |
| Motion vibe | Editorial / book-paging (Recommended) | 200–280ms ease-out, no bounce |
| Design system | **shadcn retrofit** | User overrode Claude's recommendation (which was "stay hand-rolled + promote tokens"); this is a larger refactor but establishes production-grade foundation |
| Scope breadth | Exploration + curation + shell (Recommended) | Home/creation get consistency pass only |

## shadcn Retrofit Follow-ups

| Question | Choice | Notes |
|----------|--------|-------|
| CSS approach | Tailwind + port palette to CSS variables (Recommended) | Clean single-system target |
| Palette | **Full rethink** | User overrode "preserve warm-paper" recommendation |
| Font | Keep Georgia serif (Recommended) | Literary identity preserved despite palette change |

## Palette Rethink Follow-ups

| Question | Choice | Notes |
|----------|--------|-------|
| Palette mood | **Let Claude propose 2–3 options** | Decision deferred to research; user picks during planning from concrete token sets + mock previews |
| Dark mode | Light-only this phase (Recommended) | Structure tokens so dark mode is a future layer |

## Overrides vs. Recommendations

User overrode Claude's recommendations on two decisions:

1. **Design-system formalization** — Claude recommended "promote globals.css into tokens + primitives." User chose "shadcn retrofit." Rationale (inferred): production-grade intent, Phase 8+ reusability, willingness to absorb retrofit cost.
2. **Palette direction** — Claude recommended "preserve current warm-paper palette." User chose "full rethink." Rationale (inferred): current palette was prototype-grade; wants a deliberate production identity.

Both overrides are larger-scope, higher-quality choices. Phase 7 plans must reflect the added retrofit work.

## External Research Needed (flagged to researcher)

- Shadcn on Next.js 16 — install path, any known issues.
- Tailwind version pin (v3 stable vs v4 if it's out of beta).
- Framer Motion compatibility with React 19 + Next.js 16 App Router.
- Three candidate palettes (with Georgia serif) — concrete hex tokens + mocks for user pick during planning.

---

*Phase: 07-ui-polish-interactivity*
*Discussion logged: 2026-04-15*
