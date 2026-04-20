"use client";

import type { ExplorationCharacterDetailResponse } from "../../lib/api/contracts";

type ProjectCharacterDetailProps = {
  detail: ExplorationCharacterDetailResponse | null;
};

export function ProjectCharacterDetail({ detail }: ProjectCharacterDetailProps) {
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

      {detail.relatedEntities.length > 0 ? (
        <div>
          <strong>Related entities</strong>
          <p>{detail.relatedEntities.join(", ")}</p>
        </div>
      ) : null}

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
