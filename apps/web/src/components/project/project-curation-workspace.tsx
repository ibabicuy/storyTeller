"use client";

import { useEffect, useMemo, useState } from "react";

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
import { ProjectCurationDetail } from "./project-curation-detail";
import { ProjectCurationRecordList } from "./project-curation-record-list";
import { ProjectMergeDialog } from "./project-merge-dialog";

type ProjectCurationWorkspaceProps = {
  projectId: string;
};

type SelectedRecord =
  | { recordId: string; recordType: "character" | "event" }
  | null;

export function ProjectCurationWorkspace({ projectId }: ProjectCurationWorkspaceProps) {
  const [characterRecords, setCharacterRecords] = useState<CuratedRecordListItemResponse[]>([]);
  const [eventRecords, setEventRecords] = useState<CuratedRecordListItemResponse[]>([]);
  const [selectedRecord, setSelectedRecord] = useState<SelectedRecord>(null);
  const [detail, setDetail] = useState<CuratedRecordDetailResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoadingLists, setIsLoadingLists] = useState(true);
  const [isLoadingDetail, setIsLoadingDetail] = useState(false);
  const [isMergeOpen, setIsMergeOpen] = useState(false);
  const [mergeLoserId, setMergeLoserId] = useState("");
  const [isMerging, setIsMerging] = useState(false);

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

  useEffect(() => {
    if (mergeCandidates[0]) {
      setMergeLoserId(mergeCandidates[0].recordId);
    } else {
      setMergeLoserId("");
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
    if (!detail || detail.recordType !== "character" || !mergeLoserId) {
      return;
    }

    setIsMerging(true);
    try {
      const nextDetail = await mergeProjectCurationCharacters(projectId, {
        winnerRecordId: detail.recordId,
        loserRecordId: mergeLoserId,
      });
      setIsMergeOpen(false);
      await refreshAfterMutation(nextDetail);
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

      <div className="grid grid-cols-[minmax(280px,360px)_minmax(280px,360px)_1fr] gap-6 items-start">
        <ProjectCurationRecordList
          title="Characters"
          records={characterRecords}
          selectedRecordId={selectedRecord?.recordType === "character" ? selectedRecord.recordId : null}
          isLoading={isLoadingLists}
          emptyMessage="No extracted characters available yet."
          onSelect={(recordId) => setSelectedRecord({ recordId, recordType: "character" })}
        />

        <ProjectCurationRecordList
          title="Events"
          records={eventRecords}
          selectedRecordId={selectedRecord?.recordType === "event" ? selectedRecord.recordId : null}
          isLoading={isLoadingLists}
          emptyMessage="No extracted events available yet."
          onSelect={(recordId) => setSelectedRecord({ recordId, recordType: "event" })}
        />

        <ProjectCurationDetail
          detail={detail}
          characterRecords={characterRecords}
          isLoading={isLoadingDetail}
          onSave={handleSave}
          onRelationshipSave={handleRelationshipSave}
          onRelationshipRemove={handleRelationshipRemove}
          onOpenMerge={() => setIsMergeOpen(true)}
        />
      </div>

      <ProjectMergeDialog
        isOpen={isMergeOpen}
        winner={detail?.recordType === "character" ? detail : null}
        candidates={mergeCandidates}
        selectedLoserId={mergeLoserId}
        isSubmitting={isMerging}
        onClose={() => setIsMergeOpen(false)}
        onSelectLoser={setMergeLoserId}
        onConfirm={() => void handleMergeConfirm()}
      />
    </section>
  );
}
