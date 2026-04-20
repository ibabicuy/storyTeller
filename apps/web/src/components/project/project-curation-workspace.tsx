"use client";

import { useEffect, useMemo, useRef, useState } from "react";

import { Search } from "lucide-react";

import type {
  CuratedRecordDetailResponse,
  CuratedRecordListItemResponse,
  CuratedRelationshipItem,
} from "../../lib/api/contracts";
import {
  deleteProjectCurationCharacterRelationship,
  getProjectCurationCharacterDetail,
  getProjectCurationCharacters,
  getProjectCurationEventDetail,
  getProjectCurationEvents,
  mergeProjectCurationCharacters,
  updateProjectCurationCharacter,
  updateProjectCurationCharacterRelationship,
  updateProjectCurationEvent,
} from "../../lib/api/projects";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert";
import { AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { ProjectCurationDetail } from "./project-curation-detail";
import { ProjectMergeDialog } from "./project-merge-dialog";

// Lightweight searchable combobox — no Command dependency needed.
function RecordCombobox({
  records,
  selectedId,
  placeholder,
  onSelect,
}: {
  records: CuratedRecordListItemResponse[];
  selectedId: string | null;
  placeholder: string;
  onSelect: (recordId: string) => void;
}) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const selected = records.find((r) => r.recordId === selectedId) ?? null;
  const filtered = query.trim()
    ? records.filter((r) => r.canonicalName.toLowerCase().includes(query.toLowerCase()))
    : records;

  // Close on outside click
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
        setQuery("");
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  function openSearch() {
    setOpen(true);
    setQuery("");
    setTimeout(() => inputRef.current?.focus(), 0);
  }

  return (
    <div ref={containerRef} className="relative">
      {/* Selected state: show a styled chip with name + Change button */}
      {selected && !open ? (
        <div className="flex items-center justify-between rounded-[var(--radius)] border border-primary bg-primary/5 px-3 py-2.5">
          <span className="text-sm font-semibold text-foreground">{selected.canonicalName}</span>
          <button
            type="button"
            onClick={openSearch}
            className="ml-3 text-xs font-medium text-primary hover:text-primary/80 underline underline-offset-2 shrink-0"
          >
            Change
          </button>
        </div>
      ) : (
        /* Search input — shown when nothing is selected or user clicked Change */
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground pointer-events-none" />
          <Input
            ref={inputRef}
            role="combobox"
            className="pl-9"
            placeholder={placeholder}
            value={query}
            onFocus={() => setOpen(true)}
            onChange={(e) => setQuery(e.target.value)}
            aria-expanded={open}
            aria-haspopup="listbox"
            autoComplete="off"
          />
        </div>
      )}

      {open && filtered.length > 0 && (
        <ul
          role="listbox"
          className="absolute z-50 mt-1 w-full max-h-56 overflow-y-auto rounded-md border border-border bg-background shadow-md"
        >
          {filtered.map((record) => (
            <li
              key={record.recordId}
              role="option"
              aria-selected={record.recordId === selectedId}
              className={
                "cursor-pointer px-3 py-2 text-sm hover:bg-accent hover:text-accent-foreground " +
                (record.recordId === selectedId ? "font-semibold bg-muted" : "")
              }
              onMouseDown={(e) => {
                e.preventDefault();
                onSelect(record.recordId);
                setOpen(false);
                setQuery("");
              }}
            >
              {record.canonicalName}
            </li>
          ))}
        </ul>
      )}
      {open && filtered.length === 0 && (
        <div className="absolute z-50 mt-1 w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-muted-foreground shadow-md">
          No matches found.
        </div>
      )}
    </div>
  );
}

type ProjectCurationWorkspaceProps = {
  projectId: string;
  onMutation?: () => void;
};

type SelectedRecord =
  | { recordId: string; recordType: "character" | "event" }
  | null;

export function ProjectCurationWorkspace({ projectId, onMutation }: ProjectCurationWorkspaceProps) {
  const [characterRecords, setCharacterRecords] = useState<CuratedRecordListItemResponse[]>([]);
  const [eventRecords, setEventRecords] = useState<CuratedRecordListItemResponse[]>([]);
  const [selectedRecord, setSelectedRecord] = useState<SelectedRecord>(null);
  const [detail, setDetail] = useState<CuratedRecordDetailResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoadingLists, setIsLoadingLists] = useState(true);
  const [isLoadingDetail, setIsLoadingDetail] = useState(false);
  const [isMergeOpen, setIsMergeOpen] = useState(false);
  const [mergeTargetId, setMergeTargetId] = useState("");
  const [isMerging, setIsMerging] = useState(false);
  const activeRecordType = selectedRecord?.recordType ?? (characterRecords[0] ? "character" : "event");

  async function loadLists() {
    setIsLoadingLists(true);
    setError(null);
    try {
      const [characters, events] = await Promise.all([
        getProjectCurationCharacters(projectId),
        getProjectCurationEvents(projectId),
      ]);
      setCharacterRecords(characters);
      setEventRecords(events);
      setSelectedRecord((current) => {
        if (current) {
          return current;
        }
        if (characters[0]) {
          return { recordId: characters[0].recordId, recordType: "character" };
        }
        if (events[0]) {
          return { recordId: events[0].recordId, recordType: "event" };
        }
        return null;
      });
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Curation load failed.");
    } finally {
      setIsLoadingLists(false);
    }
  }

  useEffect(() => {
    void loadLists();
  }, [projectId]);

  useEffect(() => {
    if (!selectedRecord) {
      setDetail(null);
      return;
    }

    setIsLoadingDetail(true);
    setError(null);
    const loader =
      selectedRecord.recordType === "character"
        ? getProjectCurationCharacterDetail(projectId, selectedRecord.recordId)
        : getProjectCurationEventDetail(projectId, selectedRecord.recordId);

    void loader
      .then((nextDetail) => {
        setDetail(nextDetail);
      })
      .catch((loadError) => {
        setError(loadError instanceof Error ? loadError.message : "Record detail load failed.");
      })
      .finally(() => {
        setIsLoadingDetail(false);
      });
  }, [projectId, selectedRecord]);

  const mergeCandidates = useMemo(() => {
    if (!detail || detail.recordType !== "character") {
      return [];
    }
    return characterRecords.filter((record) => record.recordId !== detail.recordId);
  }, [characterRecords, detail]);

  const selectableRecords = activeRecordType === "character" ? characterRecords : eventRecords;
  const selectedListRecord =
    selectableRecords.find((record) => record.recordId === selectedRecord?.recordId) ?? null;

  useEffect(() => {
    if (mergeCandidates[0]) {
      setMergeTargetId(mergeCandidates[0].recordId);
    } else {
      setMergeTargetId("");
    }
  }, [mergeCandidates]);

  async function refreshAfterMutation(nextDetail: CuratedRecordDetailResponse) {
    await loadLists();
    setSelectedRecord({ recordId: nextDetail.recordId, recordType: nextDetail.recordType as "character" | "event" });
    setDetail(nextDetail);
  }

  async function handleSave(payload: {
    canonicalName: string;
    summary: string;
    attributes: Record<string, unknown>;
  }) {
    if (!detail) {
      return;
    }

    const nextDetail =
      detail.recordType === "character"
        ? await updateProjectCurationCharacter(projectId, detail.recordId, payload)
        : await updateProjectCurationEvent(projectId, detail.recordId, payload);
    await refreshAfterMutation(nextDetail);
  }

  async function handleRelationshipSave(relationshipId: string, payload: CuratedRelationshipItem) {
    if (!detail || detail.recordType !== "character") {
      return;
    }

    const nextDetail = await updateProjectCurationCharacterRelationship(
      projectId,
      detail.recordId,
      relationshipId,
      payload,
    );
    await refreshAfterMutation(nextDetail);
  }

  async function handleRelationshipRemove(relationshipId: string) {
    if (!detail || detail.recordType !== "character") {
      return;
    }

    const nextDetail = await deleteProjectCurationCharacterRelationship(
      projectId,
      detail.recordId,
      relationshipId,
    );
    await refreshAfterMutation(nextDetail);
  }

  async function handleMergeConfirm() {
    if (!detail || detail.recordType !== "character" || !mergeTargetId) {
      return;
    }

    setIsMerging(true);
    try {
      const nextDetail = await mergeProjectCurationCharacters(projectId, {
        winnerRecordId: mergeTargetId,
        loserRecordId: detail.recordId,
      });
      setIsMergeOpen(false);
      await refreshAfterMutation(nextDetail);
      onMutation?.();
    } catch (mergeError) {
      setError(mergeError instanceof Error ? mergeError.message : "Merge failed.");
    } finally {
      setIsMerging(false);
    }
  }

  return (
    <section className="flex flex-col gap-6" aria-label="Project curation workspace">
      <div className="flex items-center gap-3">
        <h2 className="text-[18px] font-semibold leading-[1.3]">Review and correct extracted story records</h2>
        <Badge variant="outline">Manual curation</Badge>
      </div>
      <p className="text-[15px] text-muted-foreground leading-[1.4]">
        Character and event curation stays evidence-backed: low-risk edits autosave, destructive changes require confirmation.
      </p>

      {error ? (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertTitle>Something went wrong</AlertTitle>
          <AlertDescription>{error}. Retry, or refresh the page if the problem continues.</AlertDescription>
        </Alert>
      ) : null}

      <div className="grid gap-6">
        <Card className="p-5 lg:p-6 overflow-visible">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
            <div className="flex flex-col gap-3">
              <span className="text-[15px] font-medium text-foreground">Record selector</span>
              <div className="flex flex-wrap gap-2">
                <Button
                  variant={activeRecordType === "character" ? "default" : "outline"}
                  onClick={() => {
                    const first = characterRecords[0];
                    if (first) {
                      setSelectedRecord({ recordId: first.recordId, recordType: "character" });
                    }
                  }}
                  disabled={characterRecords.length === 0}
                >
                  Characters
                </Button>
                <Button
                  variant={activeRecordType === "event" ? "default" : "outline"}
                  onClick={() => {
                    const first = eventRecords[0];
                    if (first) {
                      setSelectedRecord({ recordId: first.recordId, recordType: "event" });
                    }
                  }}
                  disabled={eventRecords.length === 0}
                >
                  Events
                </Button>
              </div>
            </div>

            <div className="grid gap-2 lg:min-w-[340px] lg:max-w-[460px] lg:flex-1">
              <span className="text-[15px] font-medium text-foreground">
                {activeRecordType === "character" ? "Choose character" : "Choose event"}
              </span>
              <RecordCombobox
                records={selectableRecords}
                selectedId={selectedListRecord?.recordId ?? null}
                placeholder="Choose a record to edit"
                onSelect={(recordId) => {
                  setSelectedRecord({ recordId, recordType: activeRecordType });
                }}
              />
              <p className="text-[15px] text-muted-foreground leading-[1.4]">
                {selectedListRecord?.summary ?? "Pick a record to preview its summary before editing."}
              </p>
            </div>
          </div>
        </Card>

        <ProjectCurationDetail
          detail={detail}
          characterRecords={characterRecords}
          isLoading={isLoadingDetail || isLoadingLists}
          onSave={handleSave}
          onRelationshipSave={handleRelationshipSave}
          onRelationshipRemove={handleRelationshipRemove}
          onOpenMerge={() => setIsMergeOpen(true)}
        />
      </div>

      <ProjectMergeDialog
        isOpen={isMergeOpen}
        currentRecord={detail?.recordType === "character" ? detail : null}
        candidates={mergeCandidates}
        selectedTargetId={mergeTargetId}
        isSubmitting={isMerging}
        onClose={() => setIsMergeOpen(false)}
        onSelectTarget={setMergeTargetId}
        onConfirm={() => void handleMergeConfirm()}
      />
    </section>
  );
}
