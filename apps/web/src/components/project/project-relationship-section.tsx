"use client";

import type { CuratedEvidenceItemResponse, ExplorationRelationshipItem } from "../../lib/api/contracts";

type ProjectRelationshipSectionProps = {
  relationships: ExplorationRelationshipItem[];
  onEntityClick: (recordId: string, recordType: string) => void;
  onEvidenceClick: (relationshipId: string, evidence: CuratedEvidenceItemResponse[]) => void;
};

export function ProjectRelationshipSection({
  relationships,
  onEntityClick,
  onEvidenceClick,
}: ProjectRelationshipSectionProps) {
  return (
    <section>
      <strong>Relationships</strong>

      {relationships.length === 0 ? (
        <div>
          <p className="muted">No connections have been extracted for this character.</p>
        </div>
      ) : (
        <div className="card-list" style={{ marginTop: 12 }}>
          {relationships.map((rel) => (
            <div
              key={rel.relationshipId}
              className="card-link card-link--button"
              style={{ display: "flex", alignItems: "center", gap: 12, minHeight: 44 }}
              aria-label={`View relationship with ${rel.targetCanonicalName}`}
            >
              {rel.targetRecordId ? (
                <button
                  type="button"
                  onClick={() => onEntityClick(rel.targetRecordId, rel.targetRecordType)}
                  style={{
                    color: "var(--accent)",
                    background: "transparent",
                    border: "none",
                    cursor: "pointer",
                    font: "inherit",
                    padding: 0,
                    flex: "1 1 auto",
                    textAlign: "left",
                  }}
                >
                  {rel.targetCanonicalName}
                </button>
              ) : (
                <span style={{ flex: "1 1 auto" }}>{rel.targetCanonicalName}</span>
              )}

              <span className="muted" style={{ fontSize: "0.95rem", flex: "0 0 auto" }}>
                {rel.relationshipType}
              </span>

              <button
                type="button"
                className="pill"
                onClick={() => onEvidenceClick(rel.relationshipId, [])}
                aria-label={`View ${rel.evidenceCount} evidence items`}
                style={{
                  cursor: "pointer",
                  flex: "0 0 auto",
                  background: "rgba(255, 255, 255, 0.72)",
                }}
              >
                {rel.evidenceCount} evidence
              </button>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
