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
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Label } from "@/components/ui/label";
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
  return (
    <Dialog open={isOpen && winner !== null} onOpenChange={(open) => { if (!open) onClose(); }}>
      <DialogContent className="sm:max-w-lg" data-merge-dialog>
        <DialogHeader>
          <DialogTitle>Merge records?</DialogTitle>
          <DialogDescription>
            This collapses the selected record into the chosen winner. Evidence is preserved;
            the loser record is removed. This action cannot be undone.
          </DialogDescription>
        </DialogHeader>
        <div className="flex flex-col gap-3 py-2">
          <div className="flex flex-col gap-2">
            <Label htmlFor="merge-winner">Winner</Label>
            <div
              id="merge-winner"
              aria-readonly="true"
              className="rounded-[var(--radius)] border bg-muted px-3 py-2 text-[16px]"
            >
              {winner?.canonicalName ?? "\u2014"}
            </div>
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="merge-loser">Merge into winner (loser)</Label>
            <Select value={selectedLoserId} onValueChange={(v) => onSelectLoser(v ?? "")}>
              <SelectTrigger id="merge-loser">
                <SelectValue placeholder="Choose a record to merge" />
              </SelectTrigger>
              <SelectContent>
                {candidates.map((c) => (
                  <SelectItem key={c.recordId} value={c.recordId}>
                    {c.canonicalName}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={onClose} disabled={isSubmitting}>
            Cancel
          </Button>
          <Button
            variant="destructive"
            onClick={() => void onConfirm()}
            disabled={!selectedLoserId || isSubmitting}
          >
            Confirm merge
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
