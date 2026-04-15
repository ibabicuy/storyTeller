"use client";

import { useEffect, useState } from "react";

import type { ProcessingStatusResponse, ProjectOverviewResponse } from "../../lib/api/contracts";
import {
  cacheRecentProject,
  getProcessingStatus,
  getProject,
  reprocessProject,
} from "../../lib/api/projects";
import { useProjectAutosave } from "../../lib/autosave/use-project-autosave";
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

export function ProjectOverview({ projectId }: ProjectOverviewProps) {
  const [project, setProject] = useState<ProjectOverviewResponse | null>(null);
  const [processingStatus, setProcessingStatus] = useState<ProcessingStatusResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isEditingDescription, setIsEditingDescription] = useState(false);
  const [isRerunning, setIsRerunning] = useState(false);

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
      <div className="page">
        <section className="panel">
          <h1>Project unavailable</h1>
          <p className="error">{error}</p>
        </section>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="page">
        <section className="panel">
          <p>Loading project overview...</p>
        </section>
      </div>
    );
  }

  const activeProject = autosave.savedProject ?? project;
  const activeStatus = processingStatus ?? activeProject.processingStatus ?? null;
  const currentRun = activeStatus?.currentRun ?? null;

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
    <div className="page">
      <section className="panel stack">
        <span className="pill">Default overview</span>
        <h1>{activeProject.title}</h1>
        <p>{activeProject.description}</p>

        <div className="meta-grid">
          <div className="panel">
            <strong>Source status</strong>
            <div>Source status: {activeProject.sourceStatus}</div>
          </div>
          <div className="panel">
            <strong>Latest revision</strong>
            <div>Latest revision: {activeStatus?.activeRevision ?? activeProject.latestRevision}</div>
          </div>
          <div className="panel">
            <strong>Overview route</strong>
            <div>{activeProject.overviewRoute}</div>
          </div>
        </div>

        <div className="grid grid--two">
          <section className="panel stack">
            <h2>Project notes</h2>
            {isEditingDescription ? (
              <div className="field">
                <label htmlFor="project-description-edit">Short description</label>
                <textarea
                  id="project-description-edit"
                  value={autosave.description}
                  onChange={(event) => autosave.setDescription(event.target.value)}
                />
              </div>
            ) : (
              <button
                className="button button--secondary"
                type="button"
                onClick={() => setIsEditingDescription(true)}
              >
                Edit description
              </button>
            )}
            <div className="status">Autosave status: {autosave.status}</div>
          </section>

          <section className="panel stack">
            <h2>Source details</h2>
            <div>Kind: {activeProject.sourceKind}</div>
            {activeProject.storyFileName ? <div>{activeProject.storyFileName}</div> : null}
            {activeProject.storyMimeType ? <div>{activeProject.storyMimeType}</div> : null}
            {activeProject.storyByteSize ? <div>{formatByteSize(activeProject.storyByteSize)}</div> : null}
            <div>Source document: {activeProject.sourceDocumentId}</div>
          </section>
        </div>

        <section className="panel stack">
          <div className="button-row">
            <h2>Processing</h2>
            <button
              className="button button--secondary"
              type="button"
              disabled={isRerunning}
              onClick={() => void handleRerun()}
            >
              {isRerunning ? "Starting rerun..." : "Rerun processing"}
            </button>
          </div>
          {currentRun ? (
            <>
              <div>Current stage: {currentRun.stage}</div>
              <div>Run kind: {currentRun.runKind}</div>
              <div>Last update: {currentRun.updatedAt ?? "pending"}</div>
              {currentRun.errorSummary ? <div className="error">Failure: {currentRun.errorSummary}</div> : null}
            </>
          ) : (
            <div>No processing run available.</div>
          )}
          <div>
            Last successful run: {activeStatus?.lastSuccessfulRun ? activeStatus.lastSuccessfulRun.runKind : "none yet"}
          </div>
        </section>

        <ProjectCurationWorkspace projectId={projectId} />
        <ProjectExplorationWorkspace projectId={projectId} />
      </section>
    </div>
  );
}
