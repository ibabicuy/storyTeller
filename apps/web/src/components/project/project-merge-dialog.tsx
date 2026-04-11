"use client";

import type { CuratedRecordListItemResponse } from "../../lib/api/contracts";

type ProjectMergeDialogProps = {
  isOpen: boolean;
  winner: CuratedRecordListItemResponse | null;
  candidates: CuratedRecordListItemResponse[];
  selectedLoserId: string;
  isSubmitting: boolean;
  onClose: () => void;
  onSelectLoser: (recordId: string) => void;
  onConfirm: () => void;
};

export function ProjectMergeDialog({
  isOpen,
  winner,
  candidates,
  selectedLoserId,
  isSubmitting,
  onClose,
  onSelectLoser,
  onConfirm,
}: ProjectMergeDialogProps) {
  if (!isOpen || winner === null) {
    return null;
  }

  return (
    <section className="panel stack curation-dialog" aria-label="Merge duplicate characters">
      <div className="button-row">
        <h3>Merge duplicate characters</h3>
        <button className="button button--secondary" type="button" onClick={onClose}>
          Cancel
        </button>
      </div>

      <p>
        <strong>{winner.canonicalName}</strong> will remain the canonical character.
      </p>

      <div className="field">
        <label htmlFor="merge-loser">Duplicate to merge into this record</label>
        <select
          id="merge-loser"
          value={selectedLoserId}
          onChange={(event) => onSelectLoser(event.target.value)}
        >
          {candidates.map((candidate) => (
            <option key={candidate.recordId} value={candidate.recordId}>
              {candidate.canonicalName}
            </option>
          ))}
        </select>
      </div>

      <p className="muted">
        This destructive action keeps lineage and combines aliases and relationship stubs onto the winner.
      </p>

      <div className="button-row">
        <button className="button" type="button" disabled={!selectedLoserId || isSubmitting} onClick={onConfirm}>
          {isSubmitting ? "Merging..." : "Confirm merge"}
        </button>
      </div>
    </section>
  );
}
