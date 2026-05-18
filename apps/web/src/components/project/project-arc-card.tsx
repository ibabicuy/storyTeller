"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "motion/react";
import { ChevronDown, Loader2, Pencil, Plus, Trash2, X } from "lucide-react";

import type { ArcListItemResponse, ArcResponse } from "../../lib/api/contracts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import { listItemVariants } from "@/lib/motion/variants";

type CardMode = "viewing" | "renaming" | "confirming-delete";

type ProjectArcCardProps = {
  arc: ArcListItemResponse;
  arcDetail: ArcResponse | undefined;
  isExpanded: boolean;
  onToggleExpand: () => void;
  onExpanded: () => void;
  onRenamed: (name: string) => void;
  onDeleted: () => void;
  onEventRemoved: (eventId: string) => void;
  onAddEventsClick: () => void;
  projectId: string;
};

export function ProjectArcCard({
  arc,
  arcDetail,
  isExpanded,
  onToggleExpand,
  onExpanded,
  onRenamed,
  onDeleted,
  onEventRemoved,
  onAddEventsClick,
}: ProjectArcCardProps) {
  const [mode, setMode] = useState<CardMode>("viewing");
  const [renameValue, setRenameValue] = useState(arc.name);

  const itemVariants_ = useMotionPreset(listItemVariants);

  function handleToggle() {
    if (!isExpanded) {
      onExpanded();
    }
    onToggleExpand();
  }

  function handleRenameSubmit() {
    const trimmed = renameValue.trim();
    if (trimmed.length > 0 && trimmed !== arc.name) {
      onRenamed(trimmed);
    }
    setMode("viewing");
  }

  function handleRenameKeyDown(e: React.KeyboardEvent) {
    if (e.key === "Enter") {
      e.preventDefault();
      handleRenameSubmit();
    } else if (e.key === "Escape") {
      setRenameValue(arc.name);
      setMode("viewing");
    }
  }

  return (
    <Card className="p-0 overflow-visible">
      {/* Card header */}
      <div className="px-4 py-3">
        {mode === "confirming-delete" ? (
          <div className="flex items-center gap-3">
            <span className="text-sm font-medium">Delete this arc?</span>
            <Button
              variant="destructive"
              size="sm"
              onClick={() => {
                onDeleted();
                setMode("viewing");
              }}
            >
              Yes, delete
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setMode("viewing")}
            >
              Cancel
            </Button>
          </div>
        ) : (
          <div className="flex items-center gap-2">
            {/* Name / rename input */}
            <div className="flex-1 min-w-0">
              {mode === "renaming" ? (
                <Input
                  value={renameValue}
                  onChange={(e) => setRenameValue(e.target.value)}
                  onBlur={handleRenameSubmit}
                  onKeyDown={handleRenameKeyDown}
                  maxLength={200}
                  autoFocus
                  className="h-7 text-sm"
                />
              ) : (
                <button
                  type="button"
                  onClick={handleToggle}
                  className="text-left w-full text-sm font-medium truncate hover:text-primary transition-colors"
                >
                  {arc.name}
                </button>
              )}
            </div>

            {/* Origin badge */}
            {mode === "viewing" ? (
              <Badge variant={arc.origin === "extracted" ? "secondary" : "outline"}>
                {arc.origin === "extracted" ? "auto" : "manual"}
              </Badge>
            ) : null}

            {/* Event count */}
            {mode === "viewing" ? (
              <span className="text-xs text-muted-foreground whitespace-nowrap">
                {arc.eventCount} {arc.eventCount === 1 ? "event" : "events"}
              </span>
            ) : null}

            {/* Actions */}
            {mode === "viewing" ? (
              <div className="flex items-center gap-1">
                <button
                  type="button"
                  aria-label="Rename arc"
                  onClick={() => {
                    setRenameValue(arc.name);
                    setMode("renaming");
                  }}
                  className="p-1 rounded-md text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
                >
                  <Pencil className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  aria-label="Delete arc"
                  onClick={() => setMode("confirming-delete")}
                  className="p-1 rounded-md text-muted-foreground hover:text-destructive hover:bg-destructive/10 transition-colors"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  aria-label={isExpanded ? "Collapse arc" : "Expand arc"}
                  onClick={handleToggle}
                  className="p-1 rounded-md text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
                >
                  <ChevronDown
                    className={`h-3.5 w-3.5 transition-transform duration-200 ${
                      isExpanded ? "rotate-180" : ""
                    }`}
                  />
                </button>
              </div>
            ) : null}
          </div>
        )}
      </div>

      {/* Expanded body */}
      <AnimatePresence initial={false}>
        {isExpanded ? (
          <motion.div
            variants={itemVariants_}
            initial="hidden"
            animate="visible"
            exit="hidden"
            className="border-t border-border px-4 py-3"
          >
            {arcDetail === undefined ? (
              <div className="flex items-center gap-2 py-2">
                <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />
                <span className="text-sm text-muted-foreground">Loading events...</span>
              </div>
            ) : arcDetail.events.length === 0 ? (
              <p className="text-sm text-muted-foreground py-2">No events in this arc yet.</p>
            ) : (
              <ul className="flex flex-col gap-1">
                {arcDetail.events.map((event) => (
                  <li
                    key={event.eventId}
                    className="flex items-center justify-between py-1.5 px-2 rounded-md hover:bg-muted/50 transition-colors"
                  >
                    <span className="text-sm truncate">{event.canonicalName}</span>
                    <button
                      type="button"
                      aria-label="Remove event"
                      onClick={() => onEventRemoved(event.eventId)}
                      className="p-0.5 rounded text-muted-foreground hover:text-destructive hover:bg-destructive/10 transition-colors shrink-0 ml-2"
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  </li>
                ))}
              </ul>
            )}

            <div className="mt-2">
              <Button
                variant="outline"
                size="sm"
                onClick={onAddEventsClick}
              >
                <Plus className="mr-1 h-3.5 w-3.5" />
                Add events
              </Button>
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </Card>
  );
}
