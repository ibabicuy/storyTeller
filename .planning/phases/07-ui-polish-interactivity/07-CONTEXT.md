# Phase 7: UI Polish & Interactivity - Context

**Gathered:** 2026-04-15
**Status:** Ready for planning

<domain>
## Phase Boundary

Elevate the visual quality, animation, and interactive feel of all existing exploration, curation, and shell surfaces into a cohesive, production-grade design. Requirements UI-01 (consistent visual language), UI-02 (smooth micro-animations on panel opens, card selections, drawer animations, tab switches), UI-03 (production-grade cohesion across views).

**In scope:** exploration workspace (character atlas, timeline, relationships tab), character/event detail panels, evidence drawer, curation workspace (incl. merge + inline confirms), shell header/nav, project overview. Home and project-creation screens get a consistency pass so they do not jar against the polished surfaces.

**Out of scope (explicit):** dark mode, mobile-first redesign, new features, graph visualization (Phase 8), LlamaIndex/LangChain work (Phases 9-10).
</domain>

<decisions>
## Implementation Decisions

### Animation Stack
- **D-01:** Introduce **Framer Motion** as the animation library. Used for panel enter/exit via `AnimatePresence`, tab-content crossfades, drawer slide-in, card-select micro-scale, and list reorder/layout transitions. CSS transitions remain acceptable for pure hover and focus styling.
- **D-02:** Motion vibe is **editorial / book-paging**. Durations 200–280ms, easing `ease-out` (or equivalent cubic-bezier), gentle slide + fade on enter/exit, subtle scale (1.00 → 1.01 → 1.00) on card select. No bouncy springs, no overshoot.
- **D-03:** Respect `prefers-reduced-motion`. When set, animations collapse to instant state changes (or fade-only under 120ms).

### Design System Formalization
- **D-04:** **Retrofit shadcn/ui** — run `shadcn init`, install required primitives incrementally as surfaces migrate.
- **D-05:** Bring **Tailwind CSS** in as the styling base; port the current palette into CSS variables consumed by Tailwind theme tokens. As components migrate to shadcn, delete the equivalent hand-rolled classes from `globals.css`; keep custom classes only where shadcn has no equivalent (e.g., radial page background).
- **D-06:** Installation uses the shadcn CSS-variables mode (not hard-coded Tailwind colors) so the palette is swappable.

### Typography
- **D-07:** **Keep Georgia (serif)** as the primary font family across headings and body. Configure it in the shadcn base layer (`@layer base`). No secondary sans-serif for body copy.
- **D-08:** Maintain the existing type scale from Phase 6 UI-SPEC (body 16/1.5, label 15/1.4, section heading 18/1.3, panel heading 20/1.2).

### Palette
- **D-09:** Full **palette rethink** — the current warm-paper palette is replaced. Georgia serif stays; colors are freshly chosen.
- **D-10:** Claude proposes **2–3 candidate palettes** during Phase 7 research (`gsd-phase-researcher` + optional `gsd-ui-researcher`), each as a concrete token set (page bg, panel bg, ink, muted, accent, accent-soft, line, shadow, success, error) with a preview mock for each. User picks during planning. **LOCKED 2026-04-15: Palette B — Print Journal** (page `#FAFAF7`, primary `#A02538` crimson, near-black ink `#13110F`, radius `0.5rem`). Full token table in `07-RESEARCH.md §3 Palette B` and `07-UI-SPEC.md Palette B`. Plans MUST treat B as the single active palette — no runtime gate, no conditional-swap branches; Palettes A and C remain in `globals.css` as commented reference blocks only.
- **D-11:** **Light mode only** this phase. Dark-mode parity is explicitly deferred (see Deferred Ideas). Tokens should be structured so dark mode can be layered on later without rework.

### Icon System
- **D-12:** Add a **lightweight icon set**. Default to **lucide-react** (shadcn's pairing) unless palette mock-ups reveal a better fit. Icons used for back-arrow, close/chevron affordances, drawer toggles, tab icons, empty-state illustrations. Text-only labels remain for major CTAs.

### Scope Breadth
- **D-13:** Polish pass covers: **exploration workspace** (atlas, timeline, relationships, detail panel, evidence drawer, back-navigation), **curation workspace** (edit forms, merge dialog, inline confirms), **shell** (header, nav, frame), and **project overview**. Home + project-creation routes receive a lighter consistency pass (token migration + font/spacing alignment) but not a redesign.
- **D-14:** Existing responsive breakpoint at 720px is preserved; no net-new mobile redesign in this phase.

### Migration Strategy
- **D-15:** Migration is **per-surface and incremental**, not a big-bang rewrite. Each plan in Phase 7 takes a slice of surfaces to shadcn + Framer Motion + new palette so TypeScript keeps compiling and the demo project stays exercisable throughout.

### Claude's Discretion
- Specific Framer Motion variant/transition coefficients (easing curve, exact ms values within the 200–280ms envelope).
- Exact shadcn component choices per surface (e.g., `Dialog` vs `Sheet` for the evidence drawer).
- Tailwind plugin selection (likely `tailwindcss-animate`, typography plugin if helpful).
- Whether to introduce `clsx`/`tailwind-merge` utilities (standard for shadcn).
- Empty-state illustration approach (lucide icon vs hand-drawn SVG) — decide during planning.
- Focus-ring styling under the new palette.
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Current visual system
- `apps/web/src/app/globals.css` — the full current CSS system to migrate from (tokens, shell, panel, card-link, pill, button, curation-*, exploration-* classes)
- `apps/web/src/app/layout.tsx` — shell wrapper, global imports
- `apps/web/src/components/project/` — all exploration + curation surfaces to polish
- `apps/web/src/components/project/project-overview.tsx` — polling/autosave surface
- `apps/web/src/components/project/project-exploration-workspace.tsx` — tabbed exploration root
- `apps/web/src/components/project/project-evidence-drawer.tsx` — reused drawer (relationship + character evidence)

### Prior phase visual contracts
- `.planning/phases/05-exploration-ui/05-CONTEXT.md` — exploration UX locked decisions
- `.planning/phases/06-relationship-knowledge-views/06-UI-SPEC.md` — current design tokens (colors, spacing scale, typography), component inventory, interaction contract — the Phase 7 polish must honor the Phase 6 interaction semantics while replacing the palette/system underneath
- `.planning/phases/06-relationship-knowledge-views/06-CONTEXT.md` — navigation history + tab-switching rules to preserve

### Requirements
- `.planning/REQUIREMENTS.md` §Visual & Interaction Quality — UI-01, UI-02, UI-03 acceptance text
- `.planning/ROADMAP.md` §Phase 7 — success criteria 1-3

### External documentation
- `shadcn/ui` install + theming docs (https://ui.shadcn.com/docs/installation/next) — canonical retrofit steps
- `shadcn/ui` theming via CSS variables (https://ui.shadcn.com/docs/theming)
- `Framer Motion` `AnimatePresence` + `layout` docs
- `Tailwind CSS v4` (or v3, researcher to pin exact version) install for Next.js 16

### Accessibility
- WCAG 2.1 §2.3.3 Animation from Interactions — basis for `prefers-reduced-motion` requirement
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **CSS variable tokens** (`--page-bg`, `--ink`, `--accent`, etc. in `globals.css`): directly portable to shadcn's CSS-variables theming mode — just renamed and restructured into `:root { --background, --foreground, --primary ... }` under `@layer base`.
- **Component naming convention** (`Project*` prefix): reusable; shadcn primitives can be composed into the same `Project*` wrappers so the import graph doesn't churn.
- **`card-link card-link--button` pattern**: maps cleanly to shadcn `Card` + `Button` composition.
- **`pill` class**: maps to shadcn `Badge`.
- **Existing `curation-evidence-card`, `curation-dialog`, `curation-inline-confirm`**: map to shadcn `Card`, `Dialog`, `Alert` respectively.
- **`ProjectEvidenceDrawer`**: already parameterized (Phase 6) — prime candidate for shadcn `Sheet` with `AnimatePresence` slide-in.

### Established Patterns
- **Hand-rolled, zero-runtime-CSS** up to now. Phase 7 breaks that constraint deliberately (shadcn + Tailwind + Framer Motion).
- **No URL state for tab/nav history** (Phase 6 decision) — polish must not accidentally introduce router transitions that reset tab state.
- **Drawer is a side panel in the grid, not a modal** — keep this even after migrating to shadcn primitives; `Sheet` needs to be configured as an inline side-by-side or substituted with a `Card` to preserve the layout.

### Integration Points
- `globals.css` is imported via `apps/web/src/app/layout.tsx` — Tailwind directives (`@tailwind base/components/utilities`) will replace or augment its top of file.
- Next.js 16 app router — shadcn install path is the Next.js variant; Tailwind's content glob must cover `src/app`, `src/components`, and `src/lib` where used.
- **No existing `tailwind.config.ts`** — will be created during retrofit.
- **No existing `postcss.config.js`** — will be created during retrofit.
- `package.json` is minimal — adding: `tailwindcss`, `postcss`, `autoprefixer`, `tailwindcss-animate`, `class-variance-authority`, `clsx`, `tailwind-merge`, `lucide-react`, `framer-motion`, `@radix-ui/*` (as shadcn components require).
</code_context>

<specifics>
## Specific Ideas

- "Editorial / book-paging" motion — think turning a page in a hardback, not a SaaS bounce. `ease-out` curves, gentle slide (≤ 8px), fade pairing, no scale > 1.02.
- Palette rethink is intentional: the current warm-paper look was fine for prototype; user wants a deliberate production-grade identity. Claude proposes 2–3 options during research — each with concrete token hex values and a rendered mock so the decision is made with the eye, not from words.
- shadcn retrofit, not a redesign of interactions. Tab structure, Relationships tab, drawer layout, curation flows all stay identical — only their visual skin + motion changes.
</specifics>

<deferred>
## Deferred Ideas

- **Dark mode** — structure tokens so it can be layered on without rework, but ship light-only in Phase 7. Potential Phase 7.1 or a slot under Phase 8 housekeeping.
- **Mobile-first redesign** — 720px breakpoint stays as-is. True mobile polish (touch targets, drawer-as-bottom-sheet on narrow screens, responsive nav) is a separate follow-up.
- **Home + project-creation redesign** — they get a consistency pass (tokens, font, spacing) but not a full rethink; a future phase can take them further if justified.
- **Empty-state illustrations** — lucide icons + copy for Phase 7; richer hand-drawn illustrations can come later.
- **Page-transition animations between routes** — out of scope for this phase; intra-view micro-animations only.

### Reviewed Todos (not folded)
- None — no phase-7-matching todos in the backlog.
</deferred>

---

*Phase: 07-ui-polish-interactivity*
*Context gathered: 2026-04-15*
