"use client";

import { motion } from "motion/react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import {
  listContainerVariants,
  listItemVariants,
} from "@/lib/motion/variants";

import type { ExplorationKnowledgeFact } from "../../lib/api/contracts";

type ProjectKnowledgeSectionProps = {
  knowledgeFacts: ExplorationKnowledgeFact[];
};

export function ProjectKnowledgeSection({ knowledgeFacts = [] }: ProjectKnowledgeSectionProps) {
  const containerVariants = useMotionPreset(listContainerVariants);
  const itemVariants = useMotionPreset(listItemVariants);

  return (
    <section>
      <h4 className="text-[18px] font-semibold leading-[1.3]">Knowledge</h4>

      {knowledgeFacts.length === 0 ? (
        <p className="text-[16px] leading-[1.5] text-muted-foreground mt-2">
          No knowledge-state facts have been extracted for this character yet. Knowledge facts
          appear when the extraction process identifies character-specific information.
        </p>
      ) : (
        <motion.ul
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="flex flex-col gap-3 mt-3 list-none p-0"
        >
          {knowledgeFacts.map((fact) => (
            <motion.li key={fact.factId} variants={itemVariants}>
              <Card className="border-l-4 border-[var(--evidence-highlight)] p-4">
                <h4 className="text-[15px] text-muted-foreground leading-[1.4] mb-1">
                  {fact.sectionLabel ?? "General"}
                </h4>
                <p className="text-[16px] leading-[1.5]">{fact.description}</p>
                {fact.evidence.length > 0 ? (
                  <div className="mt-2 flex flex-col gap-2">
                    {fact.evidence.map((item) => (
                      <div
                        key={item.evidenceLinkId}
                        className="text-[15px] text-muted-foreground leading-[1.4] border-l-2 border-border pl-3"
                      >
                        {item.excerptText}
                      </div>
                    ))}
                  </div>
                ) : null}
                {fact.evidence.length > 0 ? (
                  <div className="mt-2">
                    <Button variant="outline" size="sm">
                      {fact.evidence.length} evidence
                    </Button>
                  </div>
                ) : null}
              </Card>
            </motion.li>
          ))}
        </motion.ul>
      )}
    </section>
  );
}
