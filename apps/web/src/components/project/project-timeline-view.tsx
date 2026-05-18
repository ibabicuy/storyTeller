"use client";

import { useMemo, useState } from "react";
import { Clock } from "lucide-react";
import { motion } from "motion/react";

import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import {
  cardSelectVariants,
  listContainerVariants,
  listItemVariants,
} from "@/lib/motion/variants";
import { cn } from "@/lib/utils";

import type { ExplorationTimelineItemResponse } from "../../lib/api/contracts";

type ProjectTimelineViewProps = {
  items: ExplorationTimelineItemResponse[];
  selectedRecordId: string | null;
  onSelect: (recordId: string) => void;
  eventArcMap?: Map<string, string[]>;
};

export function ProjectTimelineView({
  items,
  selectedRecordId,
  onSelect,
  eventArcMap,
}: ProjectTimelineViewProps) {
  const cardVariants = useMotionPreset(cardSelectVariants);
  const containerVariants = useMotionPreset(listContainerVariants);
  const itemVariants = useMotionPreset(listItemVariants);

  const [order, setOrder] = useState<"narrative" | "chronological">("narrative");

  const sortedItems = useMemo(() => {
    if (order === "narrative") {
      return [...items].sort((a, b) => {
        if (a.narrativeOrder == null && b.narrativeOrder == null) return 0;
        if (a.narrativeOrder == null) return 1;
        if (b.narrativeOrder == null) return -1;
        return a.narrativeOrder - b.narrativeOrder;
      });
    }
    return [...items].sort((a, b) => {
      if (a.chronologicalOrder == null && b.chronologicalOrder == null) return 0;
      if (a.chronologicalOrder == null) return 1;
      if (b.chronologicalOrder == null) return -1;
      return a.chronologicalOrder - b.chronologicalOrder;
    });
  }, [items, order]);

  if (items.length === 0) {
    return (
      <div className="flex flex-col items-center gap-3 py-16 text-center">
        <Clock className="h-9 w-9 text-muted-foreground" />
        <h3 className="text-[18px] font-semibold leading-[1.3]">No events extracted.</h3>
        <p className="text-[16px] leading-[1.5] max-w-md text-muted-foreground">
          Timeline events are created during extraction. Check the ingestion status on the project overview.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col">
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm text-muted-foreground">Event order</span>
        <div
          role="group"
          aria-label="Event order"
          className="inline-flex items-center rounded-lg bg-muted p-[3px] gap-0.5 h-8"
        >
          {(["narrative", "chronological"] as const).map((opt) => (
            <button
              key={opt}
              type="button"
              onClick={() => setOrder(opt)}
              aria-pressed={order === opt}
              className={cn(
                "relative inline-flex h-full items-center rounded-md px-3 py-0.5 text-sm font-medium transition-all",
                order === opt
                  ? "bg-background text-foreground shadow-sm"
                  : "text-muted-foreground hover:text-foreground",
              )}
            >
              {opt === "narrative" ? "Narrative" : "Chronological"}
            </button>
          ))}
        </div>
      </div>
      <ScrollArea className="h-[calc(100vh-240px)]" aria-label="Timeline explorer">
        <motion.ul
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="flex flex-col gap-3 p-1"
        >
          {sortedItems.map((item) => {
            const isSelected = selectedRecordId === item.recordId;
            return (
              <motion.li key={item.recordId} variants={itemVariants}>
                <motion.button
                  type="button"
                  variants={cardVariants}
                  initial="rest"
                  animate={isSelected ? "selected" : "rest"}
                  whileTap="press"
                  data-selected={isSelected ? "true" : "false"}
                  onClick={() => onSelect(item.recordId)}
                  className={cn(
                    "rounded-[var(--radius)] border bg-card text-card-foreground p-4 shadow-[var(--shadow-ambient)]",
                    "hover:bg-accent hover:text-accent-foreground",
                    "data-[selected=true]:border-l-[2px] data-[selected=true]:border-l-primary",
                    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                    "text-left w-full",
                  )}
                >
                  <div className="flex items-center justify-between gap-3">
                    <div className="text-[18px] font-semibold leading-[1.3]">{item.canonicalName}</div>
                    <div className="flex items-center gap-1.5">
                      <Badge variant="outline">
                        {item.isOrderApproximate ? "Order uncertain" : `Order ${item.narrativeOrder}`}
                      </Badge>
                      {order === "chronological" && item.chronologicalOrder == null && (
                        <Badge variant="outline" className="text-muted-foreground">no in-world time</Badge>
                      )}
                    </div>
                  </div>
                  {item.summary ? (
                    <p className="text-[16px] leading-[1.5] text-muted-foreground mt-1">{item.summary}</p>
                  ) : null}
                  <div className="text-[15px] text-muted-foreground leading-[1.4] mt-1">
                    Participants: {item.participants.length > 0 ? item.participants.join(", ") : "Unknown"}
                  </div>
                  {item.locationName ? (
                    <div className="text-[15px] text-muted-foreground leading-[1.4]">
                      Location: {item.locationName}
                    </div>
                  ) : null}
                  {item.sectionLabels.length > 0 ? (
                    <div className="flex gap-2 flex-wrap mt-3">
                      {item.sectionLabels.map((label) => (
                        <Badge key={label} variant="secondary">{label}</Badge>
                      ))}
                    </div>
                  ) : null}
                  {eventArcMap && (eventArcMap.get(item.recordId) ?? []).length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-1.5">
                      {(eventArcMap.get(item.recordId) ?? []).map((arcName) => (
                        <Badge
                          key={arcName}
                          variant="secondary"
                          className="text-xs font-normal"
                        >
                          {arcName}
                        </Badge>
                      ))}
                    </div>
                  )}
                </motion.button>
              </motion.li>
            );
          })}
        </motion.ul>
      </ScrollArea>
    </div>
  );
}
