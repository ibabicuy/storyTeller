"use client";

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
  if (!detail) {
    return (
      <section className="panel stack">
        <h3>Character detail</h3>
        <p className="muted">Choose a character to inspect aliases, relationships, and evidence.</p>
      </section>
    );
  }

  return (
    <section className="panel stack" aria-label="Character detail">
      {navigationHistoryDepth > 0 ? (
        <ProjectDetailBackButton onClick={onBack} />
      ) : null}

      <div className="button-row">
        <div>
          <span className="pill">Read-first detail</span>
          <h3>{detail.canonicalName}</h3>
        </div>
        <span className="pill">{detail.evidenceCount} evidence</span>
      </div>

      {detail.summary ? <p>{detail.summary}</p> : null}

      {detail.aliases.length > 0 ? (
        <div>
          <strong>Aliases</strong>
          <p>{detail.aliases.join(", ")}</p>
        </div>
      ) : null}

      <ProjectRelationshipSection
        relationships={detail.relationships}
        onEntityClick={onEntityClick}
        onEvidenceClick={(relationshipId) => {
          onRelationshipEvidenceClick(relationshipId, detail.evidence);
        }}
      />

      <ProjectKnowledgeSection knowledgeFacts={detail.knowledgeFacts} />

      {detail.sectionLabels.length > 0 ? (
        <div className="exploration-chip-row">
          {detail.sectionLabels.map((label) => (
            <span key={label} className="pill">
              {label}
            </span>
          ))}
        </div>
      ) : null}

      <p className="muted">
        Need to correct this record? Use the curation workspace below the exploration surface.
      </p>
    </section>
  );
}
