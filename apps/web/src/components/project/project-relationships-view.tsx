"use client";

import type { ExplorationRelationshipItem } from "../../lib/api/contracts";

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

  return (
    <section className="panel stack" aria-label="Project relationships">
      <div>
        <span className="pill">Relationships</span>
        <h3>Browse story relationships</h3>
      </div>

      <p className="muted">
        Explore connections between characters, events, locations, and organizations extracted from
        the story.
      </p>

      {items.length === 0 ? (
        <div>
          <strong>No relationships found</strong>
          <p className="muted">
            No relationships have been extracted for this project yet. Relationships appear after
            story processing completes.
          </p>
        </div>
      ) : (
        <div className="card-list" style={{ maxHeight: 520, overflow: "auto" }}>
          {Array.from(grouped.entries()).map(([sourceName, rels]) => (
            <div key={sourceName}>
              <h4 style={{ margin: "0 0 8px 0" }}>{sourceName}</h4>
              {rels.map((rel) => (
                <button
                  key={rel.relationshipId}
                  type="button"
                  className={`card-link card-link--button ${rel.relationshipId === selectedRelationshipId ? "card-link--selected" : ""}`}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 12,
                    minHeight: 44,
                    marginBottom: 8,
                  }}
                  onClick={() => onSelect(rel.relationshipId)}
                >
                  {rel.targetRecordId ? (
                    <span
                      role="link"
                      tabIndex={0}
                      onClick={(e) => {
                        e.stopPropagation();
                        onEntityClick(rel.targetRecordId, rel.targetRecordType);
                      }}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" || e.key === " ") {
                          e.stopPropagation();
                          onEntityClick(rel.targetRecordId, rel.targetRecordType);
                        }
                      }}
                      style={{
                        color: "var(--accent)",
                        cursor: "pointer",
                        flex: "1 1 auto",
                      }}
                    >
                      {rel.targetCanonicalName}
                    </span>
                  ) : (
                    <span style={{ flex: "1 1 auto" }}>{rel.targetCanonicalName}</span>
                  )}

                  <span className="muted" style={{ fontSize: "0.95rem", flex: "0 0 auto" }}>
                    {rel.relationshipType}
                  </span>

                  <span className="pill" style={{ flex: "0 0 auto" }}>
                    {rel.evidenceCount} evidence
                  </span>
                </button>
              ))}
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
