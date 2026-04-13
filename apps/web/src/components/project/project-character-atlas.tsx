"use client";

import type { ExplorationCharacterCardResponse } from "../../lib/api/contracts";

type ProjectCharacterAtlasProps = {
  items: ExplorationCharacterCardResponse[];
  selectedRecordId: string | null;
  onSelect: (recordId: string) => void;
};

export function ProjectCharacterAtlas({
  items,
  selectedRecordId,
  onSelect,
}: ProjectCharacterAtlasProps) {
  return (
    <section className="panel stack" aria-label="Character atlas">
      <div>
        <span className="pill">Character atlas</span>
        <h3>Browse the cast</h3>
      </div>

      {items.length === 0 ? (
        <p className="muted">No characters match the current exploration scope.</p>
      ) : (
        <div className="card-list exploration-atlas">
          {items.map((item) => (
            <button
              key={item.recordId}
              type="button"
              className={`card-link card-link--button ${selectedRecordId === item.recordId ? "card-link--selected" : ""}`}
              onClick={() => onSelect(item.recordId)}
            >
              <strong>{item.canonicalName}</strong>
              {item.aliases.length > 0 ? <div className="muted">Aliases: {item.aliases.join(", ")}</div> : null}
              {item.summary ? <p>{item.summary}</p> : null}
              <div className="exploration-chip-row">
                <span className="pill">{item.evidenceCount} evidence</span>
                {item.sectionLabels[0] ? <span className="pill">{item.sectionLabels[0]}</span> : null}
              </div>
            </button>
          ))}
        </div>
      )}
    </section>
  );
}
