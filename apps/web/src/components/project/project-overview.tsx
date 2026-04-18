"use client";

import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "motion/react";

import type { ProcessingStatusResponse, ProjectOverviewResponse } from "../../lib/api/contracts";
import {
  cacheRecentProject,
  getProcessingStatus,
  getProject,
  reprocessProject,
} from "../../lib/api/projects";
import { useProjectAutosave } from "../../lib/autosave/use-project-autosave";
import type { Variants } from "motion/react";
import { useMotionPreset } from "../../lib/motion/use-motion-preset";

// Skeleton → real content crossfade. Shared duration keeps both sides of
// the swap in step. Temporarily bumped to 1200ms so the transition is
// visually diagnosable; drop to ~440ms once tuned. See UAT Test 3.
const CROSSFADE_DURATION = 0.44;
const EASE = [0.22, 1, 0.36, 1] as const;
const heroVariants: Variants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { duration: CROSSFADE_DURATION, ease: EASE } },
  exit: { opacity: 0, transition: { duration: CROSSFADE_DURATION, ease: EASE } },
};
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { ProjectCurationWorkspace } from "./project-curation-workspace";
import { ProjectExplorationWorkspace } from "./project-exploration-workspace";

type ProjectOverviewProps = {
  projectId: string;
};

function formatByteSize(bytes: number | null | undefined) {
  if (bytes == null) {
    return null;
  }
  return `${bytes} bytes`;
}

function autosaveStatusLabel(status: string) {
  switch (status) {
    case "saving":
      return "Saving...";
    case "saved":
      return "Saved";
    case "dirty":
      return "Unsaved changes";
    case "error":
      return "Save failed";
    default:
      return null;
  }
}

export function ProjectOverview({ projectId }: ProjectOverviewProps) {
  const [project, setProject] = useState<ProjectOverviewResponse | null>(null);
  const [processingStatus, setProcessingStatus] = useState<ProcessingStatusResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isEditingDescription, setIsEditingDescription] = useState(false);
  const [isRerunning, setIsRerunning] = useState(false);
  const [explorationRefreshKey, setExplorationRefreshKey] = useState(0);
  const variants = useMotionPreset(heroVariants);

  useEffect(() => {
    let active = true;

    void getProject(projectId)
      .then((loadedProject) => {
        if (!active) {
          return;
        }
        setProject(loadedProject);
        setProcessingStatus(loadedProject.processingStatus ?? null);
        cacheRecentProject(loadedProject);
      })
      .catch((loadError) => {
        if (!active) {
          return;
        }
        setError(loadError instanceof Error ? loadError.message : "Project load failed.");
      });

    return () => {
      active = false;
    };
  }, [projectId]);

  const autosave = useProjectAutosave({ project });

  useEffect(() => {
    if (autosave.status !== "saved" || !autosave.savedProject) {
      return;
    }
    setProject(autosave.savedProject);
    setProcessingStatus((current) => autosave.savedProject?.processingStatus ?? current);
    cacheRecentProject(autosave.savedProject);
  }, [autosave.status, autosave.savedProject]);

  const isPolling = processingStatus?.currentRun != null
    && processingStatus.currentRun.stage !== "completed"
    && processingStatus.currentRun.stage !== "failed";

  useEffect(() => {
    if (!isPolling) {
      return;
    }

    const intervalId = window.setInterval(() => {
      void getProcessingStatus(projectId)
        .then((nextStatus) => {
          setProcessingStatus(nextStatus);
          setProject((current) =>
            current
              ? {
                  ...current,
                  latestRevision: nextStatus.activeRevision,
                  processingStatus: nextStatus,
                }
              : current,
          );
        })
        .catch((loadError) => {
          setError(loadError instanceof Error ? loadError.message : "Processing status load failed.");
        });
    }, 1000);

    return () => {
      window.clearInterval(intervalId);
    };
  }, [isPolling, projectId]);

  if (error) {
    return (
      <div className="flex flex-col gap-6">
        <Alert variant="destructive">
          <AlertTitle>Something went wrong</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      </div>
    );
  }

  if (!project) {
    return (
      <AnimatePresence mode="wait">
        <motion.div
          key="skeleton"
          variants={heroVariants}
          initial="hidden"
          animate="visible"
          exit="exit"
          className="flex flex-col gap-6"
          aria-busy="true"
          aria-live="polite"
        >
          <Card>
            <CardHeader>
              <div className="h-5 w-24 rounded-md bg-muted" />
              <div className="h-8 w-2/3 rounded-md bg-muted" />
            </CardHeader>
            <CardContent className="flex flex-col gap-6">
              <div className="flex flex-col gap-2">
                <div className="h-4 w-full rounded bg-muted" />
                <div className="h-4 w-5/6 rounded bg-muted" />
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {[0, 1, 2].map((i) => (
                  <Card key={i} className="p-4 gap-2">
                    <div className="h-4 w-1/2 rounded bg-muted" />
                    <div className="h-4 w-3/4 rounded bg-muted" />
                  </Card>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </AnimatePresence>
    );
  }

  const activeProject = autosave.savedProject ?? project;
  const activeStatus = processingStatus ?? activeProject.processingStatus ?? null;
  const currentRun = activeStatus?.currentRun ?? null;
  const statusLabel = autosaveStatusLabel(autosave.status);

  async function handleRerun() {
    setIsRerunning(true);
    setError(null);
    try {
      const nextStatus = await reprocessProject(projectId);
      setProcessingStatus(nextStatus);
      setProject((current) =>
        current
          ? {
              ...current,
              latestRevision: nextStatus.activeRevision,
              processingStatus: nextStatus,
            }
          : current,
      );
    } catch (rerunError) {
      setError(rerunError instanceof Error ? rerunError.message : "Rerun failed.");
    } finally {
      setIsRerunning(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <motion.div variants={variants} initial="hidden" animate="visible">
        <Card>
          <CardHeader>
            <Badge variant="outline" className="w-fit">
              Default overview
            </Badge>
            <CardTitle className="text-2xl">{activeProject.title}</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-6">
            <p className="text-[--muted-foreground]">{activeProject.description}</p>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Card className="p-4 gap-1">
                <strong>Source status</strong>
                <p className="text-[--muted-foreground]">
                  Source status: {activeProject.sourceStatus}
                </p>
              </Card>
              <Card className="p-4 gap-1">
                <strong>Latest revision</strong>
                <p className="text-[--muted-foreground]">
                  Latest revision: {activeStatus?.activeRevision ?? activeProject.latestRevision}
                </p>
              </Card>
              <Card className="p-4 gap-1">
                <strong>Overview route</strong>
                <p className="text-[--muted-foreground]">{activeProject.overviewRoute}</p>
              </Card>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      <motion.div
        variants={variants}
        initial="hidden"
        animate="visible"
        className="grid grid-cols-1 md:grid-cols-2 gap-6"
      >
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-4">
            <CardTitle>Project notes</CardTitle>
            <span
              aria-live="polite"
              className={
                statusLabel
                  ? autosave.status === "error"
                    ? "text-[--destructive] font-semibold text-sm"
                    : "text-[--confidence-high] font-semibold text-sm"
                  : "text-[--muted-foreground] text-sm"
              }
            >
              {statusLabel ?? "\u00A0"}
            </span>
          </CardHeader>
          <CardContent className="flex flex-col gap-3">
            <Label htmlFor="project-description-edit">Short description</Label>
            <Textarea
              id="project-description-edit"
              value={autosave.description}
              onChange={(event) => autosave.setDescription(event.target.value)}
              readOnly={!isEditingDescription}
              aria-readonly={!isEditingDescription}
              className={
                isEditingDescription
                  ? undefined
                  : "cursor-pointer bg-muted/40"
              }
              onClick={() => {
                if (!isEditingDescription) setIsEditingDescription(true);
              }}
            />
            <div className="flex flex-wrap gap-2 pt-1 min-h-9">
              {isEditingDescription ? (
                <>
                  <Button
                    type="button"
                    disabled={autosave.status === "saving"}
                    onClick={async () => {
                      await autosave.save();
                      setIsEditingDescription(false);
                    }}
                  >
                    Save description
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => {
                      autosave.reset();
                      setIsEditingDescription(false);
                    }}
                  >
                    Cancel
                  </Button>
                </>
              ) : (
                <Button
                  variant="outline"
                  type="button"
                  className="w-fit"
                  onClick={() => setIsEditingDescription(true)}
                >
                  Edit description
                </Button>
              )}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Source details</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-2">
            <div>Kind: {activeProject.sourceKind}</div>
            {activeProject.storyFileName ? <div>{activeProject.storyFileName}</div> : null}
            {activeProject.storyMimeType ? <div>{activeProject.storyMimeType}</div> : null}
            {activeProject.storyByteSize ? <div>{formatByteSize(activeProject.storyByteSize)}</div> : null}
            <div>Source document: {activeProject.sourceDocumentId}</div>
          </CardContent>
        </Card>
      </motion.div>

      <motion.div variants={variants} initial="hidden" animate="visible">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between gap-4">
          <CardTitle>Processing</CardTitle>
          <Button
            variant="outline"
            type="button"
            disabled={isRerunning}
            onClick={() => void handleRerun()}
          >
            {isRerunning ? "Starting rerun..." : "Rerun processing"}
          </Button>
        </CardHeader>
        <CardContent className="flex flex-col gap-2">
          {currentRun ? (
            <>
              <div>Current stage: {currentRun.stage}</div>
              <div>Run kind: {currentRun.runKind}</div>
              <div>Last update: {currentRun.updatedAt ?? "pending"}</div>
              {currentRun.errorSummary ? (
                <span className="text-[--destructive] font-semibold">
                  Failure: {currentRun.errorSummary}
                </span>
              ) : null}
            </>
          ) : (
            <div>No processing run available.</div>
          )}
          <div>
            Last successful run: {activeStatus?.lastSuccessfulRun ? activeStatus.lastSuccessfulRun.runKind : "none yet"}
          </div>
        </CardContent>
      </Card>
      </motion.div>

      <motion.div variants={variants} initial="hidden" animate="visible">
        <ProjectCurationWorkspace projectId={projectId} onMutation={() => setExplorationRefreshKey((k) => k + 1)} />
      </motion.div>
      <motion.div variants={variants} initial="hidden" animate="visible">
        <ProjectExplorationWorkspace projectId={projectId} refreshKey={explorationRefreshKey} />
      </motion.div>
    </div>
  );
}
