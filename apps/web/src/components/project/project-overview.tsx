"use client";

import { useEffect, useState } from "react";

import type { ProjectOverviewResponse } from "../../lib/api/contracts";
import { cacheRecentProject, getProject } from "../../lib/api/projects";
import { useProjectAutosave } from "../../lib/autosave/use-project-autosave";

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
  const [error, setError] = useState<string | null>(null);
  const [isEditingDescription, setIsEditingDescription] = useState(false);

  useEffect(() => {
    let active = true;

    void getProject(projectId)
      .then((loadedProject) => {
        if (!active) {
          return;
        }
        setProject(loadedProject);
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
    if (!autosave.savedProject) {
      return;
    }
    setProject(autosave.savedProject);
    cacheRecentProject(autosave.savedProject);
  }, [autosave.savedProject]);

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
            <div>Latest revision: {activeProject.latestRevision}</div>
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
      </section>
    </div>
  );
}
