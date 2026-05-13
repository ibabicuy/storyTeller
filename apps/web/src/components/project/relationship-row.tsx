"use client";

import { motion } from "motion/react";

import { Button } from "@/components/ui/button";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import { cardSelectVariants } from "@/lib/motion/variants";
import { cn } from "@/lib/utils";

import type { ExplorationRelationshipItem } from "../../lib/api/contracts";

/**
 * Shared relationship-row component consumed by:
 *   - `project-relationships-view.tsx` (Slice 4, standalone Relationships tab)
 *   - `project-relationship-section.tsx` (Slice 5, inline under character detail)
 *
 * Contract (from Plan 07-03 + UI-SPEC Interaction Contracts):
 *   - Evidence-count affordance MUST be an interactive `<Button>` (NOT `<Badge>`) —
 *     RESEARCH 7 Risk 8: shadcn `Badge` is not a button, clicking a badge to open
 *     the drawer breaks a11y. Use `Button variant="outline" size="sm"`.
 *   - `e.stopPropagation()` on the evidence-button click handler is REQUIRED so
 *     the outer row click (row selection) does NOT also fire.
 *   - `data-selected` is a string attribute ("true" | "false") driving Tailwind's
 *     `data-[selected=true]:` variant for the 2px left-rule selected state.
 *   - Motion: `cardSelectVariants` through `useMotionPreset` (reduced-motion
 *     collapses transform animations to opacity-only ≤120ms).
 *
 * This file is not consumed yet — Slice 4 wires it into the relationships view
 * and Slice 5 into the inline section. Shipping the component + contract here
 * means both consumer slices inherit the a11y and motion contract automatically.
 */
export interface RelationshipRowProps {
  relationship: ExplorationRelationshipItem;
  isSelected: boolean;
  onSelect: (recordId: string) => void;
  onOpenEvidence: (recordId: string) => void;
  className?: string;
}

export function RelationshipRow({
  relationship,
  isSelected,
  onSelect,
  onOpenEvidence,
  className,
}: RelationshipRowProps) {
  const variants = useMotionPreset(cardSelectVariants);
  return (
    // Plain motion.div (no interactive ARIA role) to avoid the nested-interactive
    // a11y violation (WCAG 4.1.2 / axe nested-interactive rule).
    // A div with onClick is not flagged as interactive by axe; the inner evidence
    // <Button> remains fully keyboard-accessible as the primary keyboard affordance.
    <motion.div
      variants={variants}
      initial="rest"
      animate={isSelected ? "selected" : "rest"}
      whileTap="press"
      data-relationship-row
      data-selected={isSelected ? "true" : "false"}
      onClick={() => onSelect(relationship.relationshipId)}
      className={cn(
        "w-full rounded-[var(--radius)] border bg-card text-card-foreground p-4",
        "shadow-[var(--shadow-ambient)] hover:bg-accent hover:text-accent-foreground",
        "data-[selected=true]:border-l-[2px] data-[selected=true]:border-l-primary",
        "text-left grid grid-cols-[1fr_auto] items-center gap-3 cursor-pointer",
        className,
      )}
    >
      <div>
        <div className="text-[18px] font-semibold leading-[1.3]">
          {relationship.sourceCanonicalName} — {relationship.targetCanonicalName}
        </div>
        <div className="text-[15px] text-muted-foreground">
          {relationship.summary ?? relationship.relationshipType}
        </div>
      </div>
      <Button
        variant="outline"
        size="sm"
        onClick={(e) => {
          e.stopPropagation();
          onOpenEvidence(relationship.relationshipId);
        }}
        aria-label={`View ${relationship.evidenceCount} evidence items`}
      >
        {relationship.evidenceCount} evidence
      </Button>
    </motion.div>
  );

}
