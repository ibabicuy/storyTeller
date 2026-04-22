"use client";

import { BookOpen, X } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

import type { CuratedEvidenceItemResponse } from "../../lib/api/contracts";

// Minimal opacity-only crossfade keyed on the selected evidence so switching
// records inside the same drawer feels responsive but doesn't "blink" when the
// parent tab already fades in. No translate, no per-item stagger.
const DRAWER_FADE = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { duration: 0.16, ease: [0.22, 1, 0.36, 1] as const } },
  exit: { opacity: 0, transition: { duration: 0.1, ease: [0.22, 1, 0.36, 1] as const } },
};

type ProjectEvidenceDrawerProps = {
  title: string;
  selectedRecordId?: string | null;
  evidence: CuratedEvidenceItemResponse[];
  emptyMessage?: string;
  onClose?: () => void;
};

export function ProjectEvidenceDrawer({
  title,
  selectedRecordId,
  evidence,
  emptyMessage,
  onClose,
}: ProjectEvidenceDrawerProps) {
  const isEmpty = evidence.length === 0;
  const contentKey = `${title ?? "none"}:${selectedRecordId ?? "none"}`;

  return (
    <Card
      className="border-l-4 border-[var(--evidence-highlight)] rounded-[var(--radius)] shadow-[var(--shadow-ambient)] h-full flex flex-col"
      aria-label="Evidence drawer"
    >
      <header className="flex items-center justify-between gap-3 p-4 border-b">
        <h3 className="text-[18px] font-semibold leading-[1.3]">{title ?? "Evidence"}</h3>
        {onClose ? (
          <Button variant="ghost" size="icon" aria-label="Close drawer" onClick={onClose}>
            <X className="h-4 w-4" />
          </Button>
        ) : null}
      </header>

      <AnimatePresence mode="wait" initial={false}>
        <motion.div
          key={contentKey}
          data-drawer-content
          variants={DRAWER_FADE}
          initial="hidden"
          animate="visible"
          exit="exit"
          className="flex-1 overflow-y-auto p-4"
        >
          {isEmpty ? (
            <div className="flex flex-col items-center gap-3 py-16 text-center">
              <BookOpen className="h-9 w-9 text-muted-foreground" />
              <h4 className="text-[18px] font-semibold leading-[1.3]">No evidence attached.</h4>
              <p className="text-[16px] leading-[1.5] max-w-md text-muted-foreground">
                {emptyMessage ?? "Select a character, relationship, or event to see the evidence excerpts that support it."}
              </p>
            </div>
          ) : (
            <ul className="flex flex-col gap-3 list-none p-0">
              {evidence.map((ev) => (
                <li key={ev.evidenceLinkId}>
                  <Card className="p-4">
                    <p className="text-[15px] text-muted-foreground leading-[1.4] mb-2">
                      {ev.chapterLabel ?? "Story excerpt"}
                    </p>
                    <p className="text-[16px] leading-[1.5]">{ev.excerptText}</p>
                  </Card>
                </li>
              ))}
            </ul>
          )}
        </motion.div>
      </AnimatePresence>
    </Card>
  );
}
