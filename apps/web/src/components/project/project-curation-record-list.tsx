"use client";

import type { CuratedRecordListItemResponse } from "../../lib/api/contracts";

type ProjectCurationRecordListProps = {
  title: string;
  records: CuratedRecordListItemResponse[];
  selectedRecordId: string | null;
  emptyMessage: string;
  onSelect: (recordId: string) => void;
};

export function ProjectCurationRecordList({
  title,
  records,
  selectedRecordId,
  emptyMessage,
  onSelect,
}: ProjectCurationRecordListProps) {
  return (
    <section className="panel stack">
      <div className="button-row">
        <h3>{title}</h3>
        <span className="pill">{records.length}</span>
      </div>

      {records.length === 0 ? (
        <p className="muted">{emptyMessage}</p>
      ) : (
        <div className="card-list">
          {records.map((record) => (
            <button
              key={record.recordId}
              className={`card-link card-link--button${selectedRecordId === record.recordId ? " card-link--selected" : ""}`}
              type="button"
              onClick={() => onSelect(record.recordId)}
            >
              <strong>{record.canonicalName}</strong>
              <div>{record.summary ?? "No summary yet."}</div>
              <div className="muted">
                {record.isCanonical ? "Canonical" : "Extracted baseline"} · {record.evidenceCount} evidence
              </div>
            </button>
          ))}
        </div>
      )}
    </section>
  );
}
