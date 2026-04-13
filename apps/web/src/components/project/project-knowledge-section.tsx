"use client";

import type { ExplorationKnowledgeFact } from "../../lib/api/contracts";

type ProjectKnowledgeSectionProps = {
  knowledgeFacts: ExplorationKnowledgeFact[];
};

export function ProjectKnowledgeSection({ knowledgeFacts }: ProjectKnowledgeSectionProps) {
  return (
    <section>
      <strong>Knowledge</strong>

      {knowledgeFacts.length === 0 ? (
        <div>
          <p className="muted">
            No knowledge-state facts have been extracted for this character yet. Knowledge facts
            appear when the extraction process identifies character-specific information.
          </p>
        </div>
      ) : (
        <div style={{ marginTop: 12, display: "grid", gap: 14 }}>
          {knowledgeFacts.map((fact) => (
            <article key={fact.factId} className="curation-evidence-card">
              <h4 style={{ margin: 0 }}>{fact.sectionLabel ?? "General"}</h4>
              <p style={{ fontSize: 16, margin: 0 }}>{fact.description}</p>
              {fact.evidence.length > 0
                ? fact.evidence.map((item) => (
                    <div
                      key={item.evidenceLinkId}
                      style={{
                        borderLeft: "4px solid var(--accent-soft)",
                        paddingLeft: 12,
                        color: "var(--muted)",
                        fontSize: "0.95rem",
                      }}
                    >
                      {item.excerptText}
                    </div>
                  ))
                : null}
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
