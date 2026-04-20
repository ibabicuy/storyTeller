"use client";

import { useState } from "react";
import { motion } from "motion/react";

import type { CuratedEvidenceItemResponse, ExplorationRelationshipItem } from "../../lib/api/contracts";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import { listContainerVariants, listItemVariants } from "@/lib/motion/variants";
import { RelationshipRow } from "@/components/project/relationship-row";

type ProjectRelationshipSectionProps = {
  relationships: ExplorationRelationshipItem[];
  onEntityClick: (recordId: string, recordType: string) => void;
  onEvidenceClick: (relationshipId: string, evidence: CuratedEvidenceItemResponse[]) => void;
};

export function ProjectRelationshipSection({
  relationships = [],
  onEntityClick,
  onEvidenceClick,
}: ProjectRelationshipSectionProps) {
  const [selectedRel, setSelectedRel] = useState<string | null>(null);
  const containerVariants = useMotionPreset(listContainerVariants);
  const itemVariants = useMotionPreset(listItemVariants);

  return (
    <section>
      <h4 className="text-[18px] font-semibold leading-[1.3] mb-3">Relationships</h4>

      {relationships.length === 0 ? (
        <div>
          <p className="text-[15px] text-muted-foreground leading-[1.4]">
            No connections have been extracted for this character.
          </p>
        </div>
      ) : (
        <motion.ul
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="flex flex-col gap-2"
        >
          {relationships.map((rel) => (
            <motion.li variants={itemVariants} key={rel.relationshipId}>
              <RelationshipRow
                relationship={rel}
                isSelected={selectedRel === rel.relationshipId}
                onSelect={() => {
                  setSelectedRel(rel.relationshipId);
                  if (rel.targetRecordId) {
                    onEntityClick(rel.targetRecordId, rel.targetRecordType);
                  }
                }}
                onOpenEvidence={() => onEvidenceClick(rel.relationshipId, rel.evidence)}
              />
            </motion.li>
          ))}
        </motion.ul>
      )}
    </section>
  );
}
