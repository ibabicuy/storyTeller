"use client";

import { AnimatePresence, motion } from "motion/react";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import { panelVariants } from "@/lib/motion/variants";

import type { CuratedEvidenceItemResponse, ExplorationCharacterDetailResponse } from "../../lib/api/contracts";
import { ProjectDetailBackButton } from "./project-detail-back-button";
import { ProjectKnowledgeSection } from "./project-knowledge-section";
import { ProjectRelationshipSection } from "./project-relationship-section";

type ProjectCharacterDetailProps = {
  detail: ExplorationCharacterDetailResponse | null;
  navigationHistoryDepth: number;
  onBack: () => void;
  onEntityClick: (recordId: string, recordType: string) => void;
  onRelationshipEvidenceClick: (relationshipId: string, evidence: CuratedEvidenceItemResponse[]) => void;
};

export function ProjectCharacterDetail({ detail, navigationHistoryDepth, onBack, onEntityClick, onRelationshipEvidenceClick }: ProjectCharacterDetailProps) {
  const variants = useMotionPreset(panelVariants);

  if (!detail) {
    return (
      <Card className="p-6 lg:p-8 shadow-[var(--shadow-ambient)] rounded-[var(--radius)]">
        <h3 className="text-[18px] font-semibold leading-[1.3]">Character detail</h3>
        <p className="text-[16px] leading-[1.5] text-muted-foreground mt-2">
          Choose a character to inspect aliases, relationships, and evidence.
        </p>
      </Card>
    );
  }

  return (
    <AnimatePresence mode="wait" initial={false}>
      <motion.div
        key={detail.recordId}
        data-detail-panel
        variants={variants}
        initial="hidden"
        animate="visible"
        exit="exit"
      >
        <Card className="p-6 lg:p-8 shadow-[var(--shadow-ambient)] rounded-[var(--radius)]">
          {navigationHistoryDepth > 0 ? (
            <ProjectDetailBackButton onClick={onBack} />
          ) : null}

          <div className="flex items-center justify-between gap-3 mt-2">
            <div>
              <Badge variant="outline">Read-first detail</Badge>
              <h3 className="text-[20px] font-bold leading-[1.2] mt-1">{detail.canonicalName}</h3>
            </div>
            <Badge variant="secondary">{detail.evidenceCount} evidence</Badge>
          </div>

          {detail.summary ? (
            <p className="text-[16px] leading-[1.5] mt-3">{detail.summary}</p>
          ) : null}

          {detail.aliases.length > 0 ? (
            <div className="mt-4">
              <strong className="text-[18px] font-semibold leading-[1.3]">Aliases</strong>
              <p className="text-[16px] leading-[1.5] mt-1">{detail.aliases.join(", ")}</p>
            </div>
          ) : null}

          <div className="mt-4">
            <ProjectRelationshipSection
              relationships={detail.relationships}
              onEntityClick={onEntityClick}
              onEvidenceClick={(relationshipId) => {
                const relationship = detail.relationships.find((item) => item.relationshipId === relationshipId);
                onRelationshipEvidenceClick(relationshipId, relationship?.evidence ?? []);
              }}
            />
          </div>

          <div className="mt-4">
            <ProjectKnowledgeSection knowledgeFacts={detail.knowledgeFacts} />
          </div>

          {detail.sectionLabels.length > 0 ? (
            <div className="flex gap-2 flex-wrap mt-4">
              {detail.sectionLabels.map((label) => (
                <Badge key={label} variant="secondary">{label}</Badge>
              ))}
            </div>
          ) : null}

          <p className="text-[15px] text-muted-foreground leading-[1.4] mt-4">
            Need to correct this record? Use the curation workspace below the exploration surface.
          </p>
        </Card>
      </motion.div>
    </AnimatePresence>
  );
}
