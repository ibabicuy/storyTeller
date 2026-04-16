"use client";

import { Network } from "lucide-react";
import { motion } from "motion/react";

import { Card } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import {
  listContainerVariants,
  listItemVariants,
} from "@/lib/motion/variants";

import type { ExplorationRelationshipItem } from "../../lib/api/contracts";
import { RelationshipRow } from "@/components/project/relationship-row";

type ProjectRelationshipsViewProps = {
  items: ExplorationRelationshipItem[];
  selectedRelationshipId: string | null;
  onSelect: (relationshipId: string) => void;
  onEntityClick: (recordId: string, recordType: string) => void;
};

export function ProjectRelationshipsView({
  items,
  selectedRelationshipId,
  onSelect,
  onEntityClick,
}: ProjectRelationshipsViewProps) {
  const containerVariants = useMotionPreset(listContainerVariants);
  const itemVariants = useMotionPreset(listItemVariants);

  const grouped = new Map<string, ExplorationRelationshipItem[]>();
  for (const item of items) {
    const key = item.sourceCanonicalName;
    const group = grouped.get(key);
    if (group) {
      group.push(item);
    } else {
      grouped.set(key, [item]);
    }
  }

  if (items.length === 0) {
    return (
      <div className="flex flex-col items-center gap-3 py-16 text-center">
        <Network className="h-9 w-9 text-muted-foreground" />
        <h3 className="text-[18px] font-semibold leading-[1.3]">No relationships yet.</h3>
        <p className="text-[16px] leading-[1.5] max-w-md text-muted-foreground">
          Relationships surface once at least two characters are confirmed.
        </p>
      </div>
    );
  }

  return (
    <Card>
      <ScrollArea className="h-[calc(100vh-240px)]">
        <motion.ul
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="flex flex-col"
        >
          {Array.from(grouped.entries()).map(([sourceName, rels]) => (
            <li key={sourceName} className="list-none">
              <h3 className="text-[15px] text-muted-foreground leading-[1.4] px-4 pt-4">
                {sourceName}
              </h3>
              {rels.map((rel) => (
                <motion.li key={rel.relationshipId} variants={itemVariants} className="px-4 pb-2 list-none">
                  <RelationshipRow
                    relationship={rel}
                    isSelected={selectedRelationshipId === rel.relationshipId}
                    onSelect={onSelect}
                    onOpenEvidence={(relId) => {
                      // Delegate to parent for drawer population — onEntityClick not used for evidence here
                      onSelect(relId);
                    }}
                  />
                </motion.li>
              ))}
            </li>
          ))}
        </motion.ul>
      </ScrollArea>
    </Card>
  );
}
