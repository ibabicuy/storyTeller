"use client";

import { motion } from "motion/react";
import { FileText } from "lucide-react";

import type { CuratedRecordListItemResponse } from "../../lib/api/contracts";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import {
  cardSelectVariants,
  listContainerVariants,
  listItemVariants,
} from "@/lib/motion/variants";

type ProjectCurationRecordListProps = {
  title: string;
  records: CuratedRecordListItemResponse[];
  selectedRecordId: string | null;
  isLoading: boolean;
  emptyMessage: string;
  onSelect: (recordId: string) => void;
};

export function ProjectCurationRecordList({
  title,
  records,
  selectedRecordId,
  isLoading,
  emptyMessage,
  onSelect,
}: ProjectCurationRecordListProps) {
  const cardVariants = useMotionPreset(cardSelectVariants);
  const containerVariants = useMotionPreset(listContainerVariants);
  const itemVariants = useMotionPreset(listItemVariants);

  return (
    <Card className="flex flex-col h-full">
      <header className="flex items-center justify-between p-4 border-b">
        <h3 className="text-[18px] font-semibold leading-[1.3]">{title}</h3>
        <Badge variant="secondary">{records.length}</Badge>
      </header>
      <ScrollArea className="flex-1">
        {isLoading ? (
          <div className="flex flex-col gap-2 p-3">
            {Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="h-[72px] w-full rounded-[var(--radius)]" />
            ))}
          </div>
        ) : records.length === 0 ? (
          <div className="flex flex-col items-center justify-center gap-3 py-12 px-4 text-center">
            <FileText className="h-9 w-9 text-muted-foreground" />
            <h4 className="text-[18px] font-semibold leading-[1.3]">No pending records.</h4>
            <p className="text-[15px] text-muted-foreground leading-[1.4]">
              {emptyMessage || "All records have been reviewed. New records appear here after extraction completes."}
            </p>
          </div>
        ) : (
          <motion.ul
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className="flex flex-col gap-2 p-3"
          >
            {records.map((record) => {
              const isSelected = selectedRecordId === record.recordId;
              return (
                <motion.li key={record.recordId} variants={itemVariants}>
                  <motion.button
                    type="button"
                    variants={cardVariants}
                    initial="rest"
                    animate={isSelected ? "selected" : "rest"}
                    whileTap="press"
                    data-selected={isSelected ? "true" : "false"}
                    onClick={() => onSelect(record.recordId)}
                    className="w-full text-left rounded-[var(--radius)] border bg-card text-card-foreground p-4 shadow-[var(--shadow-ambient)] hover:bg-accent hover:text-accent-foreground data-[selected=true]:border-l-[2px] data-[selected=true]:border-l-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  >
                    <strong className="text-[18px] font-semibold leading-[1.3]">{record.canonicalName}</strong>
                    <div className="text-[15px] text-muted-foreground leading-[1.4] mt-1">
                      {record.summary ?? "No summary yet."}
                    </div>
                    <div className="flex items-center gap-2 mt-2">
                      <Badge variant="outline">{record.isCanonical ? "Canonical" : "Extracted baseline"}</Badge>
                      <span className="text-[15px] text-muted-foreground leading-[1.4]">{record.evidenceCount} evidence</span>
                    </div>
                  </motion.button>
                </motion.li>
              );
            })}
          </motion.ul>
        )}
      </ScrollArea>
    </Card>
  );
}
