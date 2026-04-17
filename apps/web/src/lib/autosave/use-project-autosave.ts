"use client";

import { useEffect, useEffectEvent, useState } from "react";

import type { ProjectOverviewResponse } from "../api/contracts";
import { autosaveProject } from "../api/projects";

type AutosaveStatus = "idle" | "dirty" | "saving" | "saved" | "error";

type UseProjectAutosaveOptions = {
  project: ProjectOverviewResponse | null;
  initialStoryText?: string;
};

export function useProjectAutosave({ project, initialStoryText = "" }: UseProjectAutosaveOptions) {
  const [description, setDescription] = useState(project?.description ?? "");
  const [storyText, setStoryText] = useState(initialStoryText);
  const [status, setStatus] = useState<AutosaveStatus>("idle");
  const [savedProject, setSavedProject] = useState<ProjectOverviewResponse | null>(project);
  const projectId = project?.projectId ?? null;

  // Only reset editing state when the user navigates to a different project.
  // Updating the `project` reference (e.g. after a successful save or during
  // processing-status polling) must NOT wipe local description/status —
  // otherwise the "Saved" label is clobbered before the user can see it.
  useEffect(() => {
    setSavedProject(project);
    setDescription(project?.description ?? "");
    setStoryText(initialStoryText);
    setStatus("idle");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId]);

  // Keep the latest saved project reference in sync when the parent supplies
  // a refreshed copy of the same project (e.g. from status polling).
  useEffect(() => {
    if (project && project.projectId === savedProject?.projectId) {
      setSavedProject(project);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [project]);

  // Auto-collapse "saved" back to "idle" after a short hold so the label
  // stays visible long enough to read but doesn't linger forever.
  useEffect(() => {
    if (status !== "saved") return;
    const t = window.setTimeout(() => setStatus("idle"), 1800);
    return () => window.clearTimeout(t);
  }, [status]);

  const persistChanges = useEffectEvent(async (nextDescription: string, nextStoryText: string) => {
    if (!project) {
      return;
    }

    setStatus("saving");

    try {
      const updated = await autosaveProject(project.projectId, {
        description: nextDescription,
        storyText: project.sourceKind === "pasted_text" ? nextStoryText : undefined,
      });
      setSavedProject(updated);
      setStatus("saved");
    } catch {
      setStatus("error");
    }
  });

  useEffect(() => {
    if (!project) {
      return;
    }

    const hasDescriptionChanged = description !== (savedProject?.description ?? project.description);
    const hasStoryChanged =
      project.sourceKind === "pasted_text" && storyText !== initialStoryText;

    if (!hasDescriptionChanged && !hasStoryChanged) {
      return;
    }

    setStatus("dirty");

    const timeoutId = window.setTimeout(() => {
      void persistChanges(description, storyText);
    }, 700);

    return () => window.clearTimeout(timeoutId);
  }, [description, initialStoryText, persistChanges, project, savedProject, storyText]);

  return {
    description,
    setDescription,
    storyText,
    setStoryText,
    status,
    savedProject,
  };
}
