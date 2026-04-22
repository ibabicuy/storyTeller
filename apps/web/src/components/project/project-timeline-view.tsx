"use client";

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
};

export function ProjectTimelineView({
  items,
  selectedRecordId,
  onSelect,
}: ProjectTimelineViewProps) {
  const cardVariants = useMotionPreset(cardSelectVariants);
  const containerVariants = useMotionPreset(listContainerVariants);
  const itemVariants = useMotionPreset(listItemVariants);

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
    <ScrollArea className="h-[calc(100vh-240px)]" aria-label="Timeline explorer">
      <motion.ul
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="flex flex-col gap-3 p-1"
      >
        {items.map((item) => {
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
                  <Badge variant="outline">
                    {item.isOrderApproximate ? "Order uncertain" : `Order ${item.narrativeOrder}`}
                  </Badge>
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
              </motion.button>
            </motion.li>
          );
        })}
      </motion.ul>
    </ScrollArea>
  );
}
