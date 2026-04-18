"use client";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import type { CuratedRecordListItemResponse } from "../../lib/api/contracts";

type ProjectMergeDialogProps = {
  isOpen: boolean;
  currentRecord: CuratedRecordListItemResponse | null;
  candidates: CuratedRecordListItemResponse[];
  selectedTargetId: string;
  isSubmitting: boolean;
  onClose: () => void;
  onSelectTarget: (recordId: string) => void;
  onConfirm: () => void;
};

export function ProjectMergeDialog({
  isOpen,
  currentRecord,
  candidates,
  selectedTargetId,
  isSubmitting,
  onClose,
  onSelectTarget,
  onConfirm,
}: ProjectMergeDialogProps) {
  const selectedTarget = candidates.find((c) => c.recordId === selectedTargetId) ?? null;

  return (
    <Dialog open={isOpen && currentRecord !== null} onOpenChange={(open) => { if (!open) onClose(); }}>
      <DialogContent className="sm:max-w-lg" data-merge-dialog>
        <DialogHeader>
          <DialogTitle>Merge records?</DialogTitle>
          <DialogDescription>
            This merges the current character into another record. The selected target stays active,
            and the current record stops appearing as an active character.
          </DialogDescription>
        </DialogHeader>
        <div className="flex flex-col gap-3 py-2">
          <div className="flex flex-col gap-2">
            <Label>Merge away this record</Label>
            <div
              aria-readonly="true"
              className="rounded-[var(--radius)] border bg-muted px-3 py-2 text-sm"
            >
              {currentRecord?.canonicalName ?? "\u2014"}
            </div>
          </div>
          <div className="flex flex-col gap-2">
            <Label>Merge into character</Label>
            <ul className="flex flex-col gap-1" role="listbox" aria-label="Merge target">
              {candidates.map((c) => {
                const selected = c.recordId === selectedTargetId;
                return (
                  <li key={c.recordId} role="none">
                    <button
                      type="button"
                      role="option"
                      aria-selected={selected}
                      onClick={() => onSelectTarget(c.recordId)}
                      className={
                        "w-full rounded-[var(--radius)] border px-3 py-2 text-left text-sm transition-colors " +
                        (selected
                          ? "border-primary bg-primary/10 font-semibold text-primary"
                          : "border-border bg-background hover:bg-accent hover:text-accent-foreground")
                      }
                    >
                      {c.canonicalName}
                    </button>
                  </li>
                );
              })}
            </ul>
            {selectedTarget && (
              <p className="text-sm text-muted-foreground">
                After confirm, <strong>{selectedTarget.canonicalName}</strong> remains active and{" "}
                <strong>{currentRecord?.canonicalName ?? "the current record"}</strong> is merged away.
              </p>
            )}
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={onClose} disabled={isSubmitting}>
            Cancel
          </Button>
          <Button
            variant="destructive"
            onClick={() => void onConfirm()}
            disabled={!selectedTargetId || isSubmitting}
          >
            {selectedTarget ? `Merge into ${selectedTarget.canonicalName}` : "Merge"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
