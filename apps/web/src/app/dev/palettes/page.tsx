"use client";

import type { CSSProperties } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

/**
 * Palette reference page. Per CONTEXT.md D-10 (2026-04-15) Palette B is the
 * LOCKED active palette at the app root. This route exists as a side-by-side
 * comparison/reference tool only — it is NOT a gate, there is no runtime palette
 * swap, and no nav link points here. Typing the URL is the only entrypoint.
 *
 * Each <PaletteCard> scopes its own CSS variables via inline style so the shadcn
 * primitives (Card/Button/Badge) inherit palette-specific bg/fg/border tokens
 * without conflicting with the :root Palette B tokens above this component.
 */

const PALETTE_A_VARS = {
  "--background": "#F5F0E6",
  "--foreground": "#1F1A16",
  "--card": "#FBF7EE",
  "--card-foreground": "#1F1A16",
  "--primary": "#9C5238",
  "--primary-foreground": "#FBF7EE",
  "--secondary": "#EFE6D6",
  "--secondary-foreground": "#3D332A",
  "--muted": "#EAE2D2",
  "--muted-foreground": "#6B6155",
  "--accent": "#F0E2D6",
  "--accent-foreground": "#1F1A16",
  "--border": "#D9D1C2",
  "--input": "#FFFFFF",
  "--ring": "#9C5238",
  "--radius": "0.875rem",
  "--evidence-highlight": "#E5C9A8",
  backgroundColor: "var(--background)",
  color: "var(--foreground)",
} as CSSProperties;

const PALETTE_B_VARS = {
  "--background": "#FAFAF7",
  "--foreground": "#13110F",
  "--card": "#FFFFFF",
  "--card-foreground": "#13110F",
  "--primary": "#A02538",
  "--primary-foreground": "#FFFFFF",
  "--secondary": "#EEEAE2",
  "--secondary-foreground": "#2A2823",
  "--muted": "#F0EDE6",
  "--muted-foreground": "#5A554D",
  "--accent": "#F4DDE1",
  "--accent-foreground": "#13110F",
  "--border": "#D8D4CC",
  "--input": "#FFFFFF",
  "--ring": "#A02538",
  "--radius": "0.5rem",
  "--evidence-highlight": "#A02538",
  backgroundColor: "var(--background)",
  color: "var(--foreground)",
} as CSSProperties;

const PALETTE_C_VARS = {
  "--background": "#F4EFE3",
  "--foreground": "#1A2238",
  "--card": "#FBF7EB",
  "--card-foreground": "#1A2238",
  "--primary": "#B57A2A",
  "--primary-foreground": "#FBF7EB",
  "--secondary": "#E8E0CC",
  "--secondary-foreground": "#2C334A",
  "--muted": "#EAE3CF",
  "--muted-foreground": "#56607A",
  "--accent": "#F0E1C2",
  "--accent-foreground": "#1A2238",
  "--border": "#CFC4AE",
  "--input": "#FFFFFF",
  "--ring": "#B57A2A",
  "--radius": "1rem",
  "--evidence-highlight": "#7A8B5C",
  backgroundColor: "var(--background)",
  color: "var(--foreground)",
} as CSSProperties;

const SAMPLE_PARAGRAPH =
  "Emma Woodhouse, handsome, clever, and rich, with a comfortable home and happy disposition, seemed to unite some of the best blessings of existence; and had lived nearly twenty-one years in the world with very little to distress or vex her.";

const SAMPLE_QUOTE =
  "It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife.";

type PaletteCardProps = {
  label: string;
  vars: CSSProperties;
};

function PaletteCard({ label, vars }: PaletteCardProps) {
  const paletteLetter = label.charAt(0);
  return (
    <section
      data-palette={paletteLetter}
      style={{
        ...vars,
        padding: "24px",
        borderRadius: "16px",
        border: "1px solid var(--border)",
      }}
    >
      <Card>
        <CardHeader>
          <CardTitle style={{ fontFamily: 'Georgia, "Times New Roman", serif' }}>
            {label}
          </CardTitle>
        </CardHeader>
        <CardContent
          style={{
            display: "flex",
            flexDirection: "column",
            gap: "16px",
            fontFamily: 'Georgia, "Times New Roman", serif',
          }}
        >
          <p style={{ margin: 0, lineHeight: 1.6 }}>{SAMPLE_PARAGRAPH}</p>

          <div style={{ display: "flex", gap: "12px", flexWrap: "wrap" }}>
            <Button>Primary action</Button>
            <Button variant="outline">Secondary action</Button>
          </div>

          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
            <Badge variant="outline">Outline badge</Badge>
            <Badge variant="secondary">Secondary badge</Badge>
          </div>

          <blockquote
            style={{
              margin: 0,
              padding: "12px 16px",
              borderLeft: "4px solid var(--evidence-highlight)",
              backgroundColor: "var(--muted)",
              color: "var(--foreground)",
              fontFamily: 'Georgia, "Times New Roman", serif',
              fontStyle: "italic",
            }}
          >
            {SAMPLE_QUOTE}
          </blockquote>
        </CardContent>
      </Card>
    </section>
  );
}

export default function PalettePreviewPage() {
  return (
    <div
      style={{
        padding: "32px",
        display: "flex",
        flexDirection: "column",
        gap: "24px",
        maxWidth: "960px",
        margin: "0 auto",
      }}
    >
      <h1 className="text-[20px] font-bold">
        Palette reference — Palette B active, A and C for comparison only
      </h1>
      <PaletteCard label="A — Manuscript" vars={PALETTE_A_VARS} />
      <PaletteCard label="B — Print Journal (active)" vars={PALETTE_B_VARS} />
      <PaletteCard label="C — Dusk Library" vars={PALETTE_C_VARS} />
    </div>
  );
}
