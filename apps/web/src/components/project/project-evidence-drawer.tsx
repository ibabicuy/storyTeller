"use client";

import type { CuratedEvidenceItemResponse } from "../../lib/api/contracts";

type ProjectEvidenceDrawerProps = {
  title: string;
  evidence: CuratedEvidenceItemResponse[];
  emptyMessage: string;
};

export function ProjectEvidenceDrawer({
  title,
  evidence,
  emptyMessage,
}: ProjectEvidenceDrawerProps) {
  return (
    <section className="panel stack" aria-label={title}>
      <div>
        <span className="pill">Evidence</span>
        <h3>{title}</h3>
      </div>

      {evidence.length === 0 ? (
        <p className="muted">{emptyMessage}</p>
      ) : (
        evidence.map((item) => (
          <article key={item.evidenceLinkId} className="curation-evidence-card">
            <strong>{item.chapterLabel ?? "Story excerpt"}</strong>
            <p>{item.excerptText}</p>
          </article>
        ))
      )}
    </section>
  );
}
