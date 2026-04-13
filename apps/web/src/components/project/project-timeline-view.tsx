"use client";

import type { ExplorationTimelineItemResponse } from "../../lib/api/contracts";

type ProjectTimelineViewProps = {
  items: ExplorationTimelineItemResponse[];
  selectedRecordId: string | null;
  onSelect: (recordId: string) => void;
};

export function ProjectTimelineView({
  items,
  selectedRecordId,
  onSelect,
}: ProjectTimelineViewProps) {
  return (
    <section className="panel stack" aria-label="Timeline explorer">
      <div>
        <span className="pill">Timeline</span>
        <h3>Browse events in story order</h3>
      </div>

      {items.length === 0 ? (
        <p className="muted">No events match the current exploration scope.</p>
      ) : (
        <div className="card-list exploration-timeline">
          {items.map((item) => (
            <button
              key={item.recordId}
              type="button"
              className={`card-link card-link--button ${selectedRecordId === item.recordId ? "card-link--selected" : ""}`}
              onClick={() => onSelect(item.recordId)}
            >
              <div className="button-row">
                <strong>{item.canonicalName}</strong>
                <span className="pill">
                  {item.isOrderApproximate ? "Order uncertain" : `Order ${item.narrativeOrder}`}
                </span>
              </div>
              {item.summary ? <p>{item.summary}</p> : null}
              <div className="muted">
                Participants: {item.participants.length > 0 ? item.participants.join(", ") : "Unknown"}
              </div>
              {item.locationName ? <div className="muted">Location: {item.locationName}</div> : null}
              <div className="exploration-chip-row">
                {item.sectionLabels.map((label) => (
                  <span key={label} className="pill">
                    {label}
                  </span>
                ))}
              </div>
            </button>
          ))}
        </div>
      )}
    </section>
  );
}
