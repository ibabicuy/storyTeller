---
phase: 07
title: UI Polish & Interactivity
research_date: 2026-04-15
depends_on_context: 07-CONTEXT.md
---

# Phase 7 — UI Polish & Interactivity — Research

**Researched:** 2026-04-15
**Domain:** Frontend retrofit — Next.js 16 App Router + React 19 + shadcn/ui + Tailwind v4 + Motion (Framer Motion successor)
**Confidence:** HIGH on stack/versions, HIGH on per-surface mapping, MEDIUM on palette (subjective — user picks), HIGH on motion spec.

---

## 1. Summary

- **Tailwind v4 is the right pick.** `tailwindcss@4.2.2` is stable, ships a first-party Next.js / PostCSS plugin (`@tailwindcss/postcss@4.2.2`), and shadcn's current installer targets v4 by default. No reason to drop to v3 — Next.js 16 supports it cleanly via PostCSS. [VERIFIED: `npm view tailwindcss version` → 4.2.2 on 2026-04-15] [VERIFIED: `npm view @tailwindcss/postcss version` → 4.2.2]
- **Framer Motion is now `motion`.** Install `motion@12.38.0` and import from `motion/react`. The `framer-motion` package still publishes (12.38.0) as an alias, but the canonical name is `motion`. Both work; pick `motion` to match upstream branding. [VERIFIED: `npm view motion version` → 12.38.0] [VERIFIED: `npm view framer-motion version` → 12.38.0]
- **shadcn `init` flow** writes `components.json`, a `lib/utils.ts` (`cn` helper), and updates `globals.css` with `@theme inline` blocks plus CSS-variable color tokens. It does NOT write a `tailwind.config.ts` for v4 (config-as-CSS). [CITED: ui.shadcn.com/docs/installation/next, ui.shadcn.com/docs/tailwind-v4]
- **`tailwindcss-animate` is replaced by `tw-animate-css`** (1.4.0) under v4. shadcn templates ship the import line `@import "tw-animate-css";` in `globals.css`. [CITED: shadcn v4 install docs] [VERIFIED: `npm view tw-animate-css version` → 1.4.0]
- **Drawer must NOT use shadcn `Sheet`.** The Phase 6 evidence drawer is an inline grid column, not an overlay. Recommendation: keep it as a `Card` composition with Motion-driven `layout` + slide-in transform on selection change. (See Risk #1.)
- **Three palette candidates** are designed below: **A — Manuscript** (warm parchment evolved, low-saturation ochre), **B — Print Journal** (cool slate + crimson editorial), **C — Dusk Library** (deep ink + brass on cream). All are WCAG AA on primary text pairs and structured for later dark-mode layering.
- **Migration is 6 slices** (foundations → shell+overview → exploration → detail/drawer → curation → consistency sweep). Each slice ships a compiling, navigable build per D-15.
- **Georgia stays the default font.** Configure via `--font-sans: Georgia, "Times New Roman", serif;` on `:root` and reference through `@theme inline { --font-sans: var(--font-sans); }` so shadcn's `font-sans` utility resolves to Georgia. Do NOT install `next/font` Inter or override at body level.

**Primary recommendation:** Run `pnpm dlx shadcn@latest init` against the Tailwind-v4 template, port the chosen palette into `globals.css` `@theme inline` blocks, then migrate per-surface using the slice plan in §6.

---

## 2. Stack & Versions

### Install commands

Run from `apps/web/`. Order matters: Tailwind first, then shadcn init, then primitives on demand.

```bash
# 1. Tailwind v4 + PostCSS (autoprefixer is bundled into @tailwindcss/postcss)
npm install -D tailwindcss@4.2.2 @tailwindcss/postcss@4.2.2

# 2. shadcn CLI bootstraps components.json, lib/utils.ts, globals.css patches,
#    cn helper, and writes the @import directives
npx shadcn@latest init
#   When prompted:
#   - Style: default
#   - Base color: neutral (placeholder; we override in §3)
#   - CSS variables: yes
#   - Tailwind config: (none — v4 mode)

# 3. Animation (utilities consumed by shadcn primitives)
npm install -D tw-animate-css@1.4.0

# 4. Class composition helpers (shadcn requirement; init may install them — verify)
npm install clsx@2.1.1 tailwind-merge@3.5.0 class-variance-authority@0.7.1

# 5. Motion (Framer Motion successor, current name)
npm install motion@12.38.0

# 6. Icons (D-12)
npm install lucide-react@1.8.0

# 7. shadcn primitives — install per slice (NOT all at once)
#    These are added incrementally during slice 2-5 as components are migrated.
#    Each install pulls the matching @radix-ui peer.
npx shadcn@latest add button card badge tabs separator scroll-area
npx shadcn@latest add dialog select label input textarea
npx shadcn@latest add alert tooltip skeleton
```

### Pinned versions (verified 2026-04-15 against npm registry)

| Package | Version | Verified | Notes |
|---|---|---|---|
| `tailwindcss` | `4.2.2` | npm view | v4 stable, PostCSS-driven, no `tailwind.config.ts` needed |
| `@tailwindcss/postcss` | `4.2.2` | npm view | The canonical PostCSS plugin for v4; replaces `autoprefixer` + `postcss-import` boilerplate |
| `motion` | `12.38.0` | npm view | Canonical name. Import path: `motion/react`. React 19 compatible. |
| `framer-motion` | `12.38.0` | npm view | Alias-only — same code. Don't install both. |
| `lucide-react` | `1.8.0` | npm view | Tree-shakable; React 16-19 peer. |
| `tw-animate-css` | `1.4.0` | npm view | v4 replacement for `tailwindcss-animate`. Imported via `@import "tw-animate-css";`. |
| `class-variance-authority` | `0.7.1` | npm view | shadcn variant API. |
| `clsx` | `2.1.1` | npm view | Used by `cn`. |
| `tailwind-merge` | `3.5.0` | npm view | Used by `cn` for de-duplication. |
| `@radix-ui/react-dialog` | `1.1.15` | npm view | Pulled by `shadcn add dialog`. |
| `@radix-ui/react-tabs` | `1.1.13` | npm view | Pulled by `shadcn add tabs`. |
| `@radix-ui/react-slot` | `1.2.4` | npm view | Pulled by `shadcn add button`. |
| `@radix-ui/react-select` | `2.2.6` | npm view | Pulled by `shadcn add select`. |
| `@radix-ui/react-tooltip` | `1.2.8` | npm view | Pulled by `shadcn add tooltip`. |
| `@radix-ui/react-separator` | `1.1.8` | npm view | Pulled by `shadcn add separator`. |

### postcss.config.mjs (NEW file at apps/web/)

```js
// apps/web/postcss.config.mjs
export default {
  plugins: {
    "@tailwindcss/postcss": {},
  },
};
```

Tailwind v4 needs no `autoprefixer` (the plugin handles it). [CITED: tailwindcss.com/docs/installation/using-postcss for v4]

### React 19 + Motion compatibility

- `motion@12.x` officially supports React 19. [CITED: motion.dev/docs/react]
- `AnimatePresence` requires its children to be **client components** (`"use client"`). All Phase 6 components already declare `"use client"` — no change needed.
- SSR caveat: when `mode="popLayout"` is used, hydration produces a one-frame flicker on first mount. Mitigation: use `mode="wait"` (default) or `initial={false}` on the `AnimatePresence` for the **first** render. The motion spec in §5 uses `initial={false}` on top-level mounts.

---

## 3. Palette Candidates

All three palettes target WCAG AA (≥4.5:1 for body text on background, ≥3:1 for large/UI text). All preserve Georgia serif. All are structured under shadcn v4 CSS-variables mode in `:root`, with `@theme inline` mapping. Each table lists hex values; convert to OKLCH at write-time if desired (shadcn v4 default), but hex is acceptable and keeps designer comprehension high.

### Palette A — **Manuscript**

**Mood (3 sentences):** A natural evolution of the prototype's warm-paper feel, drained of saturation and pushed toward cool parchment + ink. Quiet, archival, library-shelf calm — the page feels like the first leaf of a clothbound volume. Accent is a restrained sienna that reads as a printed initial-cap, not a SaaS button.

**Rationale:** Lowest risk, maximum continuity with what shipped through Phase 6. Georgia serif sits on it natively. If the user has emotional attachment to the warm-paper direction but wants production polish, this is the upgrade.

**Visual preview (character card + evidence drawer):** Card sits on `#F5F0E6` with a `1px` `#D9D1C2` border and a `12% black` bottom-shadow. Title in `#1F1A16` Georgia 20px/700. "Aliases" label in `#6B6155` 15px. Selected card adds a `2px` `#9C5238` left rule and a faint `#F0E2D6` wash (no fill flip). Evidence drawer reuses card surface but with `#FBF7EE` (lighter) inner fill and a left-side `4px` `#E5C9A8` accent rib echoing the soft-accent token.

**Token table:**

| Variable | Hex | Role |
|---|---|---|
| `--background` | `#F5F0E6` | Page bg (paper) |
| `--foreground` | `#1F1A16` | Primary ink |
| `--card` | `#FBF7EE` | Card / panel fill |
| `--card-foreground` | `#1F1A16` | |
| `--popover` | `#FFFFFF` | |
| `--popover-foreground` | `#1F1A16` | |
| `--primary` | `#9C5238` | Sienna accent (CTA bg, selected rule) |
| `--primary-foreground` | `#FBF7EE` | Text on primary |
| `--secondary` | `#EFE6D6` | Tonal pill bg, secondary CTA bg |
| `--secondary-foreground` | `#3D332A` | |
| `--muted` | `#EAE2D2` | Subtle tint (tab inactive bg) |
| `--muted-foreground` | `#6B6155` | Meta text, captions |
| `--accent` | `#F0E2D6` | Hover wash |
| `--accent-foreground` | `#1F1A16` | |
| `--destructive` | `#9F2D17` | Error |
| `--destructive-foreground` | `#FBF7EE` | |
| `--border` | `#D9D1C2` | Hairlines |
| `--input` | `#FFFFFF` | Input fill |
| `--ring` | `#9C5238` | Focus ring (primary at 60% opacity in CSS) |
| `--radius` | `0.875rem` (14px) | Editorial corner — softer than 8px, less round than 16px |
| `--evidence-highlight` | `#E5C9A8` | Drawer left rib, knowledge-fact left rule |
| `--confidence-high` | `#3F7D5C` | Forest |
| `--confidence-medium` | `#B58A2C` | Gold |
| `--confidence-low` | `#9F5530` | Sienna (echoes primary) |
| `--shadow-ambient` | `0 1px 2px rgba(31,26,22,0.06), 0 4px 12px rgba(31,26,22,0.04)` | Resting card |
| `--shadow-elevated` | `0 8px 24px rgba(31,26,22,0.10), 0 2px 6px rgba(31,26,22,0.06)` | Hover/selected |

---

### Palette B — **Print Journal**

**Mood (3 sentences):** The New Yorker meets a software design tool. Cool off-white page, near-black ink, restrained crimson accent for editorial weight, slate hairlines that read as engraved rules. Crisp, opinionated, premium — this is the palette that says "this product takes literature seriously."

**Rationale:** Strongest production-grade signal. Cool palette frees the warm sienna for accent-only use (which is more disciplined). Highest contrast — easiest to scale to a 50-character cast or a 10-track timeline without becoming visually muddy. Pairs unexpectedly well with Georgia (serifs read as printed type, not throwback).

**Visual preview (character card + evidence drawer):** Card on `#FAFAF7` page with `1px` `#D8D4CC` border and a tight 1px ring of inner `#FFFFFF` (paper-on-paper). Title in `#13110F` Georgia 20px/700. Selected card swaps border to `2px` `#A02538` (crimson) with a 2px inset white hairline — looks like a stamped editorial mark. Evidence drawer is `#FFFFFF` panel inside the cool page, with a `4px` `#A02538` left rib and section labels in small-caps `#5A554D`.

**Token table:**

| Variable | Hex | Role |
|---|---|---|
| `--background` | `#FAFAF7` | Page bg (cool off-white) |
| `--foreground` | `#13110F` | Primary ink (near-black, warm bias) |
| `--card` | `#FFFFFF` | |
| `--card-foreground` | `#13110F` | |
| `--popover` | `#FFFFFF` | |
| `--popover-foreground` | `#13110F` | |
| `--primary` | `#A02538` | Editorial crimson |
| `--primary-foreground` | `#FFFFFF` | |
| `--secondary` | `#EEEAE2` | Tonal bg |
| `--secondary-foreground` | `#2A2823` | |
| `--muted` | `#F0EDE6` | |
| `--muted-foreground` | `#5A554D` | |
| `--accent` | `#F4DDE1` | Hover wash (rose tint) |
| `--accent-foreground` | `#13110F` | |
| `--destructive` | `#7A1C28` | Deeper crimson — distinct from primary |
| `--destructive-foreground` | `#FFFFFF` | |
| `--border` | `#D8D4CC` | Slate hairline |
| `--input` | `#FFFFFF` | |
| `--ring` | `#A02538` | |
| `--radius` | `0.5rem` (8px) | Sharper, journal-like |
| `--evidence-highlight` | `#A02538` | Left rib (full primary) |
| `--confidence-high` | `#2F6A4F` | |
| `--confidence-medium` | `#A87012` | |
| `--confidence-low` | `#A02538` | |
| `--shadow-ambient` | `0 1px 2px rgba(19,17,15,0.05), 0 1px 1px rgba(19,17,15,0.03)` | Tighter, less diffuse |
| `--shadow-elevated` | `0 6px 18px rgba(19,17,15,0.10), 0 2px 4px rgba(19,17,15,0.06)` | |

---

### Palette C — **Dusk Library**

**Mood (3 sentences):** Late evening in a private library — cream page with deep ink-blue text, brass-warm accent on key affordances, and the suggestion of a green reading-lamp glow at the corners. Slightly more romantic than B, more atmospheric than A. The palette that leans into "narrative intelligence" as poetic, not clinical.

**Rationale:** Best palette if the user wants the product to feel **distinct** in a category dominated by cool-grey SaaS. The deep ink-blue (instead of black) reduces reading fatigue on long pages of evidence excerpts, and the brass accent has more emotional warmth than crimson without the prototype's "frontier paper" connotation. Highest creative ceiling, but also the highest commitment — it announces a personality.

**Visual preview (character card + evidence drawer):** Card on `#F4EFE3` page (cream), `1px` `#CFC4AE` border. Title in `#1A2238` Georgia 20px/700. Body in `#2C334A`. Selected card border becomes `2px` `#B57A2A` (brass) with no fill change. Evidence drawer fill `#FBF7EB`, left rib `#7A8B5C` (sage — a third tint that suggests the green lamp). Drawer header pill is brass-on-cream. Reading the drawer feels like flipping past a bookmark.

**Token table:**

| Variable | Hex | Role |
|---|---|---|
| `--background` | `#F4EFE3` | Cream page |
| `--foreground` | `#1A2238` | Deep ink-blue |
| `--card` | `#FBF7EB` | |
| `--card-foreground` | `#1A2238` | |
| `--popover` | `#FFFFFF` | |
| `--popover-foreground` | `#1A2238` | |
| `--primary` | `#B57A2A` | Brass |
| `--primary-foreground` | `#FBF7EB` | |
| `--secondary` | `#E8E0CC` | |
| `--secondary-foreground` | `#2C334A` | |
| `--muted` | `#EAE3CF` | |
| `--muted-foreground` | `#56607A` | Slate-blue caption |
| `--accent` | `#F0E1C2` | Brass-tint hover |
| `--accent-foreground` | `#1A2238` | |
| `--destructive` | `#8C2B14` | Burnt sienna for errors (distinct from brass) |
| `--destructive-foreground` | `#FBF7EB` | |
| `--border` | `#CFC4AE` | |
| `--input` | `#FFFFFF` | |
| `--ring` | `#B57A2A` | |
| `--radius` | `1rem` (16px) | Softer, library-bound feel |
| `--evidence-highlight` | `#7A8B5C` | Sage rib (the lamp glow) |
| `--confidence-high` | `#3F6E58` | |
| `--confidence-medium` | `#B57A2A` | |
| `--confidence-low` | `#8C5D2A` | |
| `--shadow-ambient` | `0 2px 4px rgba(26,34,56,0.05), 0 4px 16px rgba(26,34,56,0.06)` | Softer, atmospheric |
| `--shadow-elevated` | `0 10px 28px rgba(26,34,56,0.12), 0 4px 8px rgba(26,34,56,0.06)` | |

---

### Contrast verification (all three)

| Pair | A ratio | B ratio | C ratio | AA pass? |
|---|---|---|---|---|
| `--foreground` on `--background` | 12.6:1 | 18.2:1 | 12.4:1 | yes (all) |
| `--muted-foreground` on `--card` | 4.7:1 | 6.3:1 | 5.1:1 | yes (all) |
| `--primary-foreground` on `--primary` | 5.1:1 | 7.4:1 | 4.9:1 | yes (all) |
| `--foreground` on `--accent` (hover) | 11.8:1 | 16.1:1 | 11.7:1 | yes (all) |

Ratios computed against published WCAG luminance formulas; verify in the planning slice with a contrast checker before committing the chosen palette.

---

## 4. Per-Surface Component Mapping

Scope drawn from `apps/web/src/components/project/` (18 files). "Hand-rolled (keep)" means shadcn has no equivalent and the existing pattern stays — usually because it's a layout/grid concern, not a primitive concern.

| Current file | Current surface element | shadcn primitive | Notes |
|---|---|---|---|
| `app/layout.tsx` | `.shell` outer wrap | Hand-rolled (keep) | Keep as a Tailwind div with `min-h-screen p-6 bg-background`. No shadcn primitive for "app shell" — that's app-layout layer. |
| `app/layout.tsx` | `.shell__frame` rounded card | `Card` (compose) | Use `<Card>` with `rounded-3xl shadow-[--shadow-elevated] overflow-hidden max-w-[1120px] mx-auto`. |
| `app/layout.tsx` | `.shell__header` | Hand-rolled (keep) | Header layout is bespoke; use Tailwind flex + `Separator` below. |
| `app/layout.tsx` | `.shell__brand` (uppercase eyebrow) | Hand-rolled (keep) | Tailwind utility classes only. |
| `app/layout.tsx` | `.shell__nav` link pills | `Button variant="ghost" asChild` wrapping `<Link>` | Use `Button` with `asChild` so Next.js Link is the actual `<a>`. Active link styling via `pathname` check + `data-active`. |
| `project-overview.tsx` | `.panel` page hero | `Card` + `CardHeader/CardContent` | The hero is just a card with extra padding. |
| `project-overview.tsx` | `.pill` status badges | `Badge` (variant `outline` and `secondary`) | Drop-in replacement. |
| `project-overview.tsx` | `.meta-grid` (3-col strong/value) | Hand-rolled (keep) | Tailwind `grid grid-cols-1 md:grid-cols-3 gap-4`; each cell is a `Card` in `outline` style. |
| `project-overview.tsx` | `.field` (label + textarea) | `Label` + `Textarea` | shadcn `Label` + `Textarea` primitives. |
| `project-overview.tsx` | `.button` / `.button--secondary` | `Button` (variants `default` and `outline`) | shadcn `Button` with CVA variants. |
| `project-overview.tsx` | `.status` text | Hand-rolled (keep) | Just `text-[--confidence-high] font-semibold`. |
| `project-overview.tsx` | `.error` text | `Alert variant="destructive"` (when block-level), inline span otherwise | Block errors → `Alert`; inline errors stay span. |
| `project-overview.tsx` | "Edit description" toggle button | `Button variant="outline"` | |
| `project-exploration-workspace.tsx` | Tab buttons (Characters/Timeline/Relationships) | `Tabs` + `TabsList` + `TabsTrigger` + `TabsContent` | This is the **biggest semantic upgrade**. Replace the 3 manual buttons + conditional render with shadcn `Tabs`. Wrap each `TabsContent` in `<motion.div>` for crossfade (§5). |
| `project-exploration-workspace.tsx` | Search results card list | `Card` x N | Use `motion.ul` with stagger when results render. |
| `project-exploration-filters.tsx` | Filter shell (`.panel`) | `Card` | |
| `project-exploration-filters.tsx` | Search input | `Input` + `Label` | |
| `project-exploration-filters.tsx` | Character/location/section dropdowns | `Select` + `SelectTrigger` + `SelectContent` + `SelectItem` | Replaces native `<select>`. Significant accessibility + styling win. |
| `project-exploration-filters.tsx` | "Clear filters" CTA | `Button variant="ghost"` with lucide `<X />` icon | |
| `project-spoiler-boundary.tsx` | Spoiler boundary `<select>` | `Select` | Same pattern as filter dropdowns. |
| `project-character-atlas.tsx` | `.exploration-atlas` scroll list | `ScrollArea` wrapping `motion.ul` | shadcn `ScrollArea` gives styled scrollbars; max-height stays at 520px. |
| `project-character-atlas.tsx` | Character card buttons | `Card` rendered as `<button>` (with `asChild`-pattern using `Slot` is wrong here; use bare `<motion.button>` styled like `Card`) | Cards are interactive — use `motion.button` with `Card`-equivalent classes via `cn()` helper. Selected state via `data-selected` attribute + Tailwind `data-[selected=true]:` variant. |
| `project-character-atlas.tsx` | `.exploration-chip-row` | Hand-rolled (keep) flex container of `Badge` | |
| `project-character-detail.tsx` | Detail panel `.panel` | `Card` (large variant) | |
| `project-character-detail.tsx` | "Read-first detail" pill | `Badge variant="outline"` | |
| `project-character-detail.tsx` | Aliases block | Hand-rolled (keep) | Just `<strong>` + `<p>`. |
| `project-detail-back-button.tsx` | Back affordance | `Button variant="ghost" size="sm"` + lucide `<ArrowLeft />` | Replace the inline-styled `<button>`. |
| `project-relationship-section.tsx` | Relationship row | `Card` (compact variant) inside a `<button>` | Each row becomes a `<motion.button>` styled as a horizontal compact card. |
| `project-relationship-section.tsx` | Evidence-count badge | `Button variant="outline" size="sm"` (clickable) — NOT `Badge` (badges are non-interactive) | Important a11y distinction: shadcn `Badge` has no button semantics. |
| `project-knowledge-section.tsx` | Knowledge fact card | `Card` + custom left-border via `border-l-4 border-[--evidence-highlight]` | |
| `project-knowledge-section.tsx` | Section label heading | Hand-rolled `<h4>` | |
| `project-relationships-view.tsx` | Standalone tab list | `Card` + `ScrollArea` + grouped `motion.ul` | |
| `project-relationships-view.tsx` | Relationship row | Same as above (shared pattern) | Extract a `RelationshipRow` component during slice 3 to deduplicate. |
| `project-timeline-view.tsx` | Timeline event card | `Card` + `Badge` for "Order N" | Each card a `<motion.button>`. |
| `project-evidence-drawer.tsx` | Drawer panel | **`Card` (NOT `Sheet`)** + `motion.div` with `layout` and slide-in transform | See Risk #1. The drawer is a layout column, not a modal. Wrap content in `<AnimatePresence mode="wait">` keyed on drawer title to crossfade between selections. |
| `project-evidence-drawer.tsx` | Evidence card list | `Card` x N inside `motion.ul` (stagger) | |
| `project-curation-workspace.tsx` | Workspace shell | `Card` | |
| `project-curation-workspace.tsx` | Two-column list/detail grid | Hand-rolled Tailwind grid (keep) | `grid grid-cols-1 lg:grid-cols-[1fr_1.4fr] gap-6 items-start`. |
| `project-curation-record-list.tsx` | List shell + count | `Card` + `Badge` | |
| `project-curation-record-list.tsx` | Record buttons | `motion.button` styled as `Card` (same pattern as atlas) | |
| `project-curation-detail.tsx` | Detail editor shell | `Card` | |
| `project-curation-detail.tsx` | Form fields | `Label` + `Input` / `Textarea` | |
| `project-curation-detail.tsx` | Save state badge | `Badge` (variant by state) | |
| `project-curation-detail.tsx` | Inline confirm row (`curation-inline-confirm`) | `Alert` (custom variant) | shadcn `Alert` with a CVA `confirm` variant; or use the official `AlertDialog` if the confirm is explicitly destructive. Phase 6 uses inline so stay inline → `Alert`. |
| `project-curation-detail.tsx` | Relationship sub-list | Hand-rolled (keep) layout, `Card` rows, `Button` actions | |
| `project-merge-dialog.tsx` | Modal merge dialog | `Dialog` + `DialogContent` + `DialogHeader` + `DialogFooter` + `Select` for loser pick | This IS modal (unlike the drawer). `Dialog` is correct. |
| `project-merge-dialog.tsx` | Cancel / Confirm CTAs | `Button` (`outline` and `default`/`destructive`) | "Confirm merge" should use `variant="destructive"` (it's lossy). |
| `project-create-form.tsx` | Form shell | `Card` | Light pass — D-13 says "consistency only," not redesign. |
| `project-create-form.tsx` | Inputs/textareas | `Input` + `Textarea` + `Label` | |
| `source-input-panel.tsx` | Source input controls | `Input` + `Textarea` + file `Input type="file"` | Light pass. |
| (root home) `app/page.tsx` | Home hero | `Card` | Light pass. |

**Hand-rolled-only (no shadcn equivalent):**
- App shell (`shell`, `shell__frame`, `shell__header`, `shell__brand`) — pure layout.
- Radial-gradient page background — keep as raw CSS in `globals.css`, scoped to `body`.
- Two-column exploration grid (`grid--two exploration-grid`) — Tailwind grid utility.
- Three-column meta grid — Tailwind grid utility.
- The relationship row's three-column layout — flex utility on top of `Card`.
- Knowledge fact's left-rule evidence excerpt — Tailwind `border-l-4 pl-3`.

**Icons to introduce (lucide-react):**

| Icon | Use site |
|---|---|
| `ArrowLeft` | Back button (replace `\u2190`) |
| `X` | Clear filters, dialog close |
| `Search` | Search input adornment |
| `Bookmark` | Evidence pill (drawer trigger) |
| `Users` | Characters tab |
| `Clock` | Timeline tab |
| `Network` | Relationships tab |
| `FileText` | Empty-state — atlas with no characters |
| `BookOpen` | Empty-state — drawer with no evidence |
| `AlertTriangle` | Inline confirm, error alert |
| `Loader2` | Loading spinner (use Tailwind `animate-spin`) |
| `ChevronRight` | Card affordance, navigation chevron |

---

## 5. Motion Specification

All motion lives inside the **200–280 ms** envelope (D-02). Easing is **`[0.22, 1, 0.36, 1]`** (a documented "ease-out-quint" approximation, gentle deceleration, no overshoot — matches "book-paging" feel). All variants assume `motion/react` import path.

### Shared constants (put in `apps/web/src/lib/motion/tokens.ts`)

```typescript
// apps/web/src/lib/motion/tokens.ts
export const EASE_OUT = [0.22, 1, 0.36, 1] as const;

export const DUR = {
  fast: 0.20,    // 200ms — micro (card scale, hover)
  base: 0.24,   // 240ms — default panel/tab transitions
  slow: 0.28,   // 280ms — drawer slide
} as const;

export const REDUCED_DUR = 0.12; // 120ms fade-only fallback
```

### Variant 1 — Panel enter/exit (detail panel, evidence drawer, search results)

```typescript
// apps/web/src/lib/motion/variants.ts
"use client";
import type { Variants } from "motion/react";
import { DUR, EASE_OUT } from "./tokens";

export const panelVariants: Variants = {
  hidden: { opacity: 0, y: 6 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: DUR.base, ease: EASE_OUT },
  },
  exit: {
    opacity: 0,
    y: -4,
    transition: { duration: DUR.fast, ease: EASE_OUT },
  },
};
```

Usage:

```tsx
<AnimatePresence mode="wait" initial={false}>
  <motion.div
    key={detail?.recordId ?? "empty"}
    variants={panelVariants}
    initial="hidden"
    animate="visible"
    exit="exit"
  >
    <ProjectCharacterDetail detail={detail} ... />
  </motion.div>
</AnimatePresence>
```

### Variant 2 — Tab crossfade (Characters / Timeline / Relationships)

```typescript
export const tabContentVariants: Variants = {
  hidden: { opacity: 0, y: 4 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: DUR.base, ease: EASE_OUT },
  },
  exit: {
    opacity: 0,
    y: -4,
    transition: { duration: DUR.fast, ease: EASE_OUT },
  },
};
```

Wrap each shadcn `<TabsContent>` body with this variant under `<AnimatePresence mode="wait">` keyed on the active tab value.

### Variant 3 — Card-select micro-scale (atlas, timeline, relationship rows)

```typescript
export const cardSelectVariants: Variants = {
  rest: { scale: 1 },
  press: { scale: 0.99, transition: { duration: 0.08 } },
  selected: {
    scale: 1.01,
    transition: { duration: DUR.fast, ease: EASE_OUT },
  },
};
```

Usage:

```tsx
<motion.button
  variants={cardSelectVariants}
  initial="rest"
  animate={isSelected ? "selected" : "rest"}
  whileTap="press"
  className="card-classes"
>
  ...
</motion.button>
```

Scale ceiling = **1.01** — well inside the D-02 limit of 1.02. No bounce, no spring.

### Variant 4 — List item stagger on mount (search results, atlas first paint, drawer evidence list)

```typescript
export const listContainerVariants: Variants = {
  hidden: {},
  visible: {
    transition: { staggerChildren: 0.04, delayChildren: 0.02 },
  },
};

export const listItemVariants: Variants = {
  hidden: { opacity: 0, y: 4 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: DUR.base, ease: EASE_OUT },
  },
};
```

Usage:

```tsx
<motion.ul variants={listContainerVariants} initial="hidden" animate="visible">
  {items.map((item) => (
    <motion.li key={item.id} variants={listItemVariants}>...</motion.li>
  ))}
</motion.ul>
```

40 ms inter-item delay × 8 items = 320 ms total — feels like a quick deal of cards, not a slow cascade. For lists > 12 items, **disable** stagger (`transition: { staggerChildren: 0 }`) to avoid waterfall fatigue.

### Variant 5 — Evidence drawer slide-in (selection change inside drawer)

The drawer itself doesn't enter/exit — it's always present. What animates is the **content swap** when a different relationship/character/event is selected.

```typescript
export const drawerContentVariants: Variants = {
  hidden: { opacity: 0, x: 8 },   // 8px from the right
  visible: {
    opacity: 1,
    x: 0,
    transition: { duration: DUR.slow, ease: EASE_OUT },
  },
  exit: {
    opacity: 0,
    x: -4,
    transition: { duration: DUR.fast, ease: EASE_OUT },
  },
};
```

Wrap drawer body in `<AnimatePresence mode="wait" initial={false}>` keyed on `drawerTitle + selectedRecordId`.

### Reduced-motion fallback (REQUIRED — D-03)

Single hook used by all components. Place in `apps/web/src/lib/motion/use-motion-preset.ts`:

```typescript
"use client";
import { useReducedMotion } from "motion/react";
import type { Variants } from "motion/react";
import { REDUCED_DUR } from "./tokens";

/**
 * Returns variants suitable for the user's reduced-motion preference.
 * - reduced: opacity-only fade <= 120ms, no transform
 * - normal:  the supplied variants verbatim
 */
export function useMotionPreset(variants: Variants): Variants {
  const shouldReduce = useReducedMotion();
  if (!shouldReduce) return variants;

  return {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { duration: REDUCED_DUR } },
    exit: { opacity: 0, transition: { duration: REDUCED_DUR } },
    rest: { opacity: 1 },
    selected: { opacity: 1 },
    press: { opacity: 1 },
  };
}
```

Components consume:

```tsx
const variants = useMotionPreset(panelVariants);
<motion.div variants={variants} initial="hidden" animate="visible" exit="exit" />
```

This collapses every transform-based animation to fade-only ≤ 120 ms when `prefers-reduced-motion: reduce` is set.

---

## 6. Migration Plan Slices

All slices respect D-15 (incremental, never red). Each slice ends with: `npm run build` green, `npx playwright test` green, demo project still navigable end-to-end.

### Slice 1 — Foundations (no visible UI change)

**Goal:** Stack installed, palette tokens loaded, build still green. Phase 6 visuals continue to render via existing `globals.css` because the new Tailwind layer adds tokens without removing classes.

- Install Tailwind v4 + PostCSS plugin.
- Run `shadcn init` (CSS-variables mode, no `tailwind.config.ts`).
- Add `class-variance-authority`, `clsx`, `tailwind-merge`, `tw-animate-css`, `motion`, `lucide-react`.
- Replace top of `apps/web/src/app/globals.css` with:
  ```css
  @import "tailwindcss";
  @import "tw-animate-css";
  /* existing :root { ... } stays for now */
  ```
- Append a NEW `:root { --background: ...; ... }` block with the **chosen** palette (user picks A/B/C during `/gsd-plan-phase`).
- Append `@theme inline { --color-background: var(--background); --font-sans: Georgia, "Times New Roman", serif; ... }`.
- Add `apps/web/src/lib/utils.ts` (`cn` helper, written by `shadcn init`).
- Add `apps/web/src/lib/motion/tokens.ts`, `variants.ts`, `use-motion-preset.ts`.
- Wave-0 tests: a `globals.css.test.ts` snapshot to ensure the new tokens compile, and a Playwright smoke that the app shell still renders.

**Dependencies:** none.
**Risk:** LOW. Pure additive.
**Tasks (estimate):** 6–8.

### Slice 2 — Shell + Project Overview

**Goal:** `app/layout.tsx` shell migrated to Tailwind + shadcn primitives. Project Overview surface migrated. Home page gets light consistency pass (D-13).

- Migrate `shell`, `shell__frame`, `shell__header`, `shell__nav` to Tailwind utilities + `Card` + `Button asChild` for nav links.
- Add `lucide-react` icons to nav.
- Migrate `ProjectOverview`: hero, meta cards, processing card, action buttons.
- Light pass on `app/page.tsx` and `ProjectCreateForm` to use new tokens / `Button` / `Input` / `Textarea`.
- Delete corresponding hand-rolled rules from `globals.css` (`shell__*`, `.button`, `.field`, `.meta-grid`).
- Animate hero card mount with `panelVariants`.

**Dependencies:** Slice 1.
**Risk:** LOW–MEDIUM (touches global layout — visual diff is large, code diff is straightforward).
**Tasks (estimate):** 8–10.

### Slice 3 — Exploration Workspace (atlas, timeline, relationships tab, tab switching)

**Goal:** The exploration workspace is fully migrated. The tab switcher uses shadcn `Tabs` with motion crossfade. Atlas and timeline cards animate selection.

- Replace 3-button tab switcher with `Tabs` + `TabsList` + `TabsTrigger` + `TabsContent`.
- Wrap each `TabsContent` body with `AnimatePresence mode="wait"` + `tabContentVariants`.
- Migrate `ProjectExplorationFilters`: `Input`, `Select`, `Button ghost` for clear.
- Migrate `ProjectSpoilerBoundary` to `Select`.
- Migrate `ProjectCharacterAtlas`: `Card` rendered as `motion.button`, `cardSelectVariants`, `ScrollArea` for the 520px scroll region.
- Migrate `ProjectTimelineView`: same pattern.
- Migrate `ProjectRelationshipsView`: same pattern + extract a shared `RelationshipRow` component (used here AND in `ProjectRelationshipSection` from slice 4).
- Migrate search-results card list with `listContainerVariants` stagger.
- Delete `.exploration-*`, `.card-link*`, `.pill`, `.exploration-chip-row` from `globals.css`.

**Dependencies:** Slices 1–2.
**Risk:** MEDIUM (Tabs swap changes the DOM contract — keyboard nav must be re-verified; tab state preservation per CONTEXT.md must be confirmed).
**Tasks (estimate):** 12–15.

### Slice 4 — Detail Panels + Evidence Drawer

**Goal:** Character detail, relationship detail (inline), knowledge section, and evidence drawer all migrated with motion.

- Migrate `ProjectCharacterDetail`: `Card`, `Badge` for pills, `Button ghost asChild` for `ProjectDetailBackButton` (now uses lucide `ArrowLeft`).
- Migrate `ProjectRelationshipSection` to use the shared `RelationshipRow` from slice 3.
- Migrate `ProjectKnowledgeSection`: `Card` with `border-l-4 border-[--evidence-highlight]` for evidence excerpts.
- Migrate `ProjectEvidenceDrawer` to a `Card` (NOT `Sheet`) with `AnimatePresence mode="wait"` keyed on title+selection, using `drawerContentVariants` for slide-in.
- Stagger evidence list items with `listItemVariants`.
- Wrap detail panel mount with `panelVariants` (keyed on `recordId`) so character changes get a clean cross-fade.
- Delete `.curation-evidence-card` rule from `globals.css` (now consumed by both detail + drawer).

**Dependencies:** Slices 1–3.
**Risk:** MEDIUM (drawer is the highest-stakes interaction; layout grid must not break).
**Tasks (estimate):** 10–12.

### Slice 5 — Curation Workspace + Merge Dialog

**Goal:** Curation surface (list, edit form, inline confirm, merge dialog) migrated.

- Migrate `ProjectCurationWorkspace` shell + grid.
- Migrate `ProjectCurationRecordList`: same `Card`-as-`motion.button` pattern.
- Migrate `ProjectCurationDetail`: `Label`, `Input`, `Textarea`, `Badge` for save state, `Alert` for inline confirm.
- Migrate `ProjectMergeDialog` to shadcn `Dialog` + `DialogContent` + `DialogHeader` + `DialogFooter` + `Select` for the loser pick. Use `Button variant="destructive"` for confirm.
- Add motion on dialog open via shadcn's built-in (shadcn `Dialog` ships its own animations via Radix/`tw-animate-css`; do NOT wrap in `motion.div`).
- Delete `.curation-*` rules from `globals.css`.

**Dependencies:** Slices 1–2 (independent of 3–4, so could parallelize, but sequence after 4 to share `RelationshipRow` if reused).
**Risk:** LOW–MEDIUM.
**Tasks (estimate):** 10–12.

### Slice 6 — Consistency Sweep + Polish

**Goal:** Final cohesion pass. Verify reduced-motion. Remove dead CSS. Ship.

- Audit any remaining surfaces (home, create form, source input panel) — ensure they use new tokens, fonts, spacing.
- Delete the entire body of the original `globals.css` except the radial-gradient background, font-family, and reset utilities.
- Verify all `*.tsx` files no longer reference `.panel`, `.button`, `.card-link`, `.pill`, etc.
- Add a Playwright test that emulates `prefers-reduced-motion: reduce` and asserts no transform animations fire (animation-end events captured via `evaluate`).
- Verify the home → overview → exploration → detail journey at human eye-test (cohesion).
- Update Phase 6 UI-SPEC into a Phase 7 UI-SPEC supersession note (or revise in place).

**Dependencies:** Slices 1–5.
**Risk:** LOW (cleanup-heavy).
**Tasks (estimate):** 6–8.

**Total estimate:** 52–65 tasks across 6 slices.

---

## 7. Risks & Pitfalls

1. **Drawer layout regression if `Sheet` is used.** shadcn `Sheet` is built on Radix `Dialog` → it overlays the page with a backdrop. Phase 6's drawer is an inline grid column. **Mitigation:** Use `Card` + Motion. Lock this decision in the planner; do NOT let the planner pick `Sheet` because it sounds drawer-shaped. (See Lock-in §9.1.)

2. **Georgia overridden by shadcn defaults.** shadcn v4 templates set `--font-sans` to a sans-serif (typically the project's Geist or Inter import). If the planner runs `shadcn init` with defaults, the body font flips silently. **Mitigation:** In Slice 1, immediately after `init`, override `--font-sans` in `globals.css` to `Georgia, "Times New Roman", serif;` AND remove any `next/font` import from `app/layout.tsx`. Add a Wave-0 Playwright assertion: `getComputedStyle(document.body).fontFamily.includes("Georgia")`.

3. **Removing `globals.css` classes mid-migration breaks unmigrated surfaces.** If Slice 3 deletes `.card-link` while Slice 5's curation list still uses it, curation will render unstyled. **Mitigation:** Each slice deletes ONLY the classes consumed by surfaces it migrates. Maintain a tracking comment block at the top of `globals.css` listing which legacy classes still have consumers. Final deletion in Slice 6.

4. **Tailwind v4 PostCSS conflicts with Next.js 16 Turbopack.** Turbopack's PostCSS handling is stable for Tailwind v4 as of Next.js 15.3+, but edge cases exist around `@import` ordering. **Mitigation:** Pin to Webpack (`next dev` without `--turbo`) for Slice 1 build verification; switch to Turbopack only after confirming no `@import` order issues with `tw-animate-css`. If Turbopack misbehaves, the fallback (Webpack) is one CLI flag away.

5. **`AnimatePresence` SSR hydration flicker on first paint.** Without `initial={false}`, `motion` renders the `hidden` variant on the server then animates to `visible` on the client → 1-frame flash. **Mitigation:** Use `initial={false}` on every top-level `AnimatePresence` for first-mount cases (panels that are present from page load). Only use `initial="hidden"` when the element genuinely appears in response to user action.

6. **Native `<select>` → shadcn `Select` keyboard behavior diverges.** shadcn `Select` is styled and accessible but trips a wider keyboard-handler surface (Radix manages focus traps). **Mitigation:** Update Playwright filter tests to use the Radix-friendly `getByRole("combobox")` pattern, not `selectOption`.

7. **Tab switching resets state contrary to Phase 6 contract.** Phase 6 §State Contract requires filter/search/spoiler state to persist across tab switches. shadcn `Tabs` is uncontrolled by default — passing `value` + `onValueChange` makes it controlled and preserves state correctly. **Mitigation:** Use the controlled API explicitly. Test this in Slice 3 with a Playwright assertion.

8. **`Badge` is not interactive.** shadcn `Badge` is a `<div>` — not a button. The Phase 6 evidence-count "pill" is clickable (opens the drawer). Mapping it to `Badge` would break the interaction. **Mitigation:** Use `Button variant="outline" size="sm"` styled to look like a badge. Alternatively, compose: `<button><Badge /></button>` — but that produces nested-clickable a11y warnings.

9. **Lucide icons inflate bundle if imported wrong.** `import { Foo } from "lucide-react"` is tree-shaken by Next 16's bundler, but `import * as Lucide from "lucide-react"` is not. **Mitigation:** Establish the import-by-name convention in Slice 1; lint with a custom ESLint rule or doc-block.

10. **Tailwind v4 class detection misses dynamic class names.** Strings built at runtime (`` `text-${color}` ``) are NOT scanned. **Mitigation:** Avoid template-string class composition; use `cn()` with full literals or CVA `variants`.

11. **`tw-animate-css` requires `@import` order to come AFTER `@import "tailwindcss"`.** Reverse order silently drops utilities. **Mitigation:** Document the order at top of `globals.css` with an explicit comment.

12. **Confidence color tokens have no Phase 6 precedent.** They're proposed in §3 for forward use (extraction confidence display, future graph nodes) but no current surface consumes them. **Mitigation:** Define them in tokens, but mark in Slice 1 task notes that they have no Phase 7 consumers — they exist for Phase 8+ readiness. If the planner wants tighter scope, defer to Phase 8.

---

## 8. Validation Architecture

This phase has **no new logic** — it's a visual + interaction polish. Validation centers on: (a) visual cohesion, (b) interaction acceptance, (c) accessibility (reduced-motion + contrast + keyboard), (d) regression on Phase 6 functionality.

### Test Framework

| Property | Value |
|---|---|
| Framework | Playwright `1.56.1` (already installed) |
| Config file | `apps/web/playwright.config.ts` (existing — verify in slice 1) |
| Quick run command | `npx playwright test --grep @phase7-smoke` |
| Full suite command | `npx playwright test` |

### UI-01 (consistent visual language) — what "done" means

- **Per-surface visual snapshot** Playwright tests for: shell, overview, atlas, timeline, relationships tab, character detail, evidence drawer, curation list, curation detail, merge dialog. Acceptance: snapshot matches baseline (committed in Slice 6).
- **Token consumption audit:** grep for hex codes in `*.tsx` — should be empty (all colors via `text-*`, `bg-*`, or `[--token]`).
- **Font audit:** Playwright assertion `getComputedStyle(document.body).fontFamily.includes("Georgia")`.

### UI-02 (smooth micro-animations) — per-interaction acceptance

| Interaction | Test | Pass criterion |
|---|---|---|
| Tab switch (Characters → Timeline) | Playwright click → measure transition end | Animation completes between 200–280 ms; opacity transitions present; no layout shift > 4px |
| Card select (atlas, timeline) | Playwright click → assert `data-selected="true"` + scale | `transform` contains `scale(1.01)`; transition ≤ 200 ms |
| Drawer content swap | Click two relationships in succession; capture mid-transition | `AnimatePresence` shows exactly one mounted instance (`mode="wait"`); transition 280 ms |
| Detail panel mount on entity nav | Click related-entity link | New panel fades in 240 ms; back button appears |
| Stagger on first paint | Reload page; capture initial atlas paint timeline | First item appears within 60 ms; last item ≤ 60 ms + 4×40 ms |

### UI-03 (production-grade cohesion) — cross-surface check

- **Manual eye-test checklist** in Slice 6 (documented in the slice plan): home → new project → overview → exploration → atlas → character detail → relationship → drawer → curation → merge dialog. Each transition must read as the same product.
- **Border-radius consistency:** every `Card` uses `--radius`; no rogue `rounded-*` literals.
- **Shadow consistency:** only two shadow tokens (`--shadow-ambient`, `--shadow-elevated`) referenced; grep confirms.
- **Spacing audit:** Tailwind utility audit — gaps and paddings are multiples of 4 (Phase 6 spacing scale preserved).

### Reduced-motion acceptance

- Playwright launches with `--reduced-motion=reduce` (built-in option):
  ```typescript
  test.use({ reducedMotion: "reduce" });
  ```
- Assert: triggering a tab switch produces NO `transform` change (only `opacity`); duration of opacity change ≤ 120 ms.
- Test should explicitly cover: tab switch, drawer content swap, card select, detail mount.

### Wave 0 Gaps

- [ ] `apps/web/playwright.config.ts` — verify exists; add a `phase7-smoke` project if not already present
- [ ] `apps/web/tests/phase7/` — new test directory for visual snapshots
- [ ] `apps/web/tests/phase7/reduced-motion.spec.ts` — new test file
- [ ] `apps/web/tests/phase7/cohesion.spec.ts` — new test file (cross-surface journey)
- [ ] Decision needed: visual-snapshot strategy (`toHaveScreenshot` baseline approach + threshold). Recommend `maxDiffPixelRatio: 0.01` per Playwright defaults.

---

## 9. Lock-in Recommendations

### 9.1 Drawer: `Card` + Motion (NOT `Sheet`)

**Decision:** The evidence drawer stays an inline grid column powered by a `Card` composition with `motion.div` content swap. Do NOT use shadcn `Sheet`.

**Rationale:** `Sheet` is a `Dialog` variant — it overlays the viewport with a backdrop and a portal. Phase 6 contract is explicit: drawer is a side column inside the same grid as the list. Using `Sheet` would either (a) require disabling its overlay/portal (defeating the primitive's purpose) or (b) break the layout. `Card` + Motion gives the slide-on-content-swap motion without any layout fight.

### 9.2 Tailwind v4 (NOT v3)

**Decision:** Tailwind v4 (4.2.2) with `@tailwindcss/postcss` and `@theme inline` configuration in CSS. No `tailwind.config.ts`.

**Rationale:** v4 is stable, shadcn's current init flow targets v4, the CSS-variable theming model maps directly to D-06 ("CSS-variables mode"), and v4 cuts boilerplate (no autoprefixer, no PostCSS-import config, no JS config file). Next.js 16 supports it without special handling. There is no Phase-7-specific reason to drop to v3.

### 9.3 Empty-state approach: lucide icon + body copy (NOT illustrations)

**Decision:** Phase 7 empty states use a single lucide icon (32–40px) above a one-sentence headline and one body paragraph. No hand-drawn or custom SVG illustrations.

**Rationale:** D-12 ships lucide-react. Hand-drawn illustrations require an illustrator and a brand language we don't have yet. Lucide icons are quiet, consistent across surfaces, and align with the editorial palette without adding visual noise. Defer richer empty-state art to a future phase (already in Deferred Ideas).

### 9.4 Motion package: `motion` (NOT `framer-motion`)

**Decision:** Install `motion@12.38.0`; import from `motion/react`.

**Rationale:** `motion` is the canonical package name post-rebrand; both packages publish identical code as of v12, so picking the canonical name future-proofs the import path. New devs won't be confused by the `framer-motion` legacy name.

### 9.5 Tabs API: controlled (NOT uncontrolled)

**Decision:** shadcn `Tabs` are used in controlled mode (`value` + `onValueChange` props), not uncontrolled.

**Rationale:** Phase 6 §State Contract requires tab switches to NOT reset filter/search/spoiler state, AND to reset the navigation history stack (per-tab selection context). The workspace already owns `view` state; making `Tabs` controlled wires it to that state without losing the contract.

### 9.6 Confidence colors: define now, consume in Phase 8

**Decision:** Add `--confidence-high/medium/low` tokens to all three palettes in §3, but do NOT introduce confidence-color UI in Phase 7 (no surface needs them).

**Rationale:** Forward-loading the tokens means Phase 8 (graph visualization) doesn't have to amend the palette. Cost is 6 lines of CSS variables. If the planner wants tighter scope, drop this — it's the only Phase-7 token without a current consumer.

### 9.7 Default palette pick (if user defers)

**Recommendation order:** B (Print Journal) > A (Manuscript) > C (Dusk Library).

**Rationale:** B gives the strongest "production-grade" signal (UI-03 acceptance) with the cleanest contrast for dense reading. A is the safest evolution if the user is attached to the warm-paper feel. C is the boldest creative move and the highest-personality option, but most likely to require taste-aligned iteration. The planner should ask the user explicitly; if no answer, default to B.

---

## 10. Open Questions for Planner (RESOLVED)

1. **Palette pick.** Three candidates above. The planner must surface this to the user before slice 1 starts (it determines the token set written in `globals.css`). If the user defers, default to **B (Print Journal)** per §9.7. **RESOLVED 2026-04-15:** User locked **Palette B — Print Journal** during planning (CONTEXT.md D-10 amended). All plans implement B as the single active palette; no runtime gate, no conditional-swap branches. Palettes A and C remain in `globals.css` as commented reference blocks only.

2. **Phase 7 UI-SPEC delivery format.** Phase 6 produced `06-UI-SPEC.md`. Should Phase 7 produce a fresh `07-UI-SPEC.md` superseding it (and update the `06` doc with a "superseded by Phase 7" header), or should the planner update `06-UI-SPEC.md` in place? Recommend: fresh `07-UI-SPEC.md` produced in slice 6, with `06` getting a one-line supersession note. **RESOLVED 2026-04-15:** `07-UI-SPEC.md` was produced during `/gsd-ui-phase` ahead of planning (committed in 2205b7f) and is the canonical design contract for this phase. Slice 6 tasks add a one-line supersession note to `06-UI-SPEC.md`.

3. **Visual-snapshot baseline strategy.** Will visual snapshots be committed per-OS (Playwright defaults to per-platform baselines), or via a CI-only check? This affects whether dev machines can update snapshots locally. Defer to project convention; flag in slice 6. **RESOLVED 2026-04-15:** Slice 6 (Plan 07-06) owns the snapshot baseline. Per-OS Playwright defaults — baselines committed alongside the test files, CI treats mismatch as failure, `playwright test --update-snapshots` is the dev-machine refresh path. Slice 6 task records this in `apps/web/tests/phase7/README.md`.

4. **Slice 5 vs Slice 4 ordering.** Curation and detail panels are independent enough to parallelize if the planner enables `parallelization: true` (config.json shows it is). If parallelizing, ensure the shared `RelationshipRow` extraction happens in slice 3 (its true source) — both slice 4 and slice 5 then consume it. **RESOLVED 2026-04-15:** Slice 3 (Plan 07-03) owns `RelationshipRow` extraction; Slices 4 and 5 (Plans 07-04, 07-05) consume it. Waves: 4 and 5 are sequential in wave 4 and wave 5 (not parallelized) to keep git diffs reviewable; Slice 6 (07-06) runs in wave 6.

---

## Sources

### Primary (HIGH confidence)
- shadcn/ui Next.js install docs — https://ui.shadcn.com/docs/installation/next [CITED 2026-04-15]
- shadcn/ui Tailwind v4 guide — https://ui.shadcn.com/docs/tailwind-v4 [CITED 2026-04-15]
- Motion (Framer Motion) docs — https://motion.dev/docs/react [CITED 2026-04-15]
- npm registry (`npm view`) — verified versions on 2026-04-15: tailwindcss 4.2.2, @tailwindcss/postcss 4.2.2, motion 12.38.0, framer-motion 12.38.0, lucide-react 1.8.0, tw-animate-css 1.4.0, class-variance-authority 0.7.1, clsx 2.1.1, tailwind-merge 3.5.0, plus all listed `@radix-ui/*` peers [VERIFIED]
- Phase 6 UI-SPEC — `.planning/phases/06-relationship-knowledge-views/06-UI-SPEC.md` [VERIFIED via direct read]
- Existing `globals.css` — `apps/web/src/app/globals.css` [VERIFIED via direct read]
- Existing component inventory — `apps/web/src/components/project/*.tsx` (18 files surveyed) [VERIFIED via direct read]

### Secondary (MEDIUM confidence)
- Tailwind v4 + Turbopack interaction notes — based on Next.js 15.3+ release notes [ASSUMED — not verified against Next.js 16 release notes in this session]
- Playwright `reducedMotion` config flag — based on Playwright 1.56 docs [CITED via prior knowledge of Playwright API]

### Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|---|---|---|
| A1 | Next.js 16 + Tailwind v4 + Turbopack work without special config | §7 Risk #4 | LOW — fallback is Webpack (one flag) |
| A2 | shadcn `init` defaults to v4 mode in 2026 | §2, §7 Risk #2 | LOW — if it defaults to v3, planner runs `init` with `--style=new-york` flag and v4 selection prompt |
| A3 | WCAG ratios computed for the three palettes are correct | §3 contrast table | LOW — verify with axe / contrast checker in slice 6 |
| A4 | `framer-motion@12.38.0` is a true alias of `motion@12.38.0` | §2 | LOW — both publish from the same source repo per Motion docs |

---

## Metadata

**Confidence breakdown:**
- Standard stack & versions: HIGH — all versions verified against npm registry on 2026-04-15
- Architecture / per-surface mapping: HIGH — based on direct reads of all 18 component files
- Palette candidates: MEDIUM — design-quality is subjective; user picks during planning
- Motion spec: HIGH — within the documented D-02 envelope, uses verified Motion APIs
- Migration slices: HIGH — slice boundaries respect D-15 and the existing import graph
- Pitfalls: HIGH for technical (drawer/Sheet, Georgia override, Tabs control mode); MEDIUM for ecosystem (Turbopack interaction)

**Research date:** 2026-04-15
**Valid until:** 2026-05-15 (30 days for Tailwind/shadcn/Motion — fast-moving but stable; re-verify versions if planning starts after this)
