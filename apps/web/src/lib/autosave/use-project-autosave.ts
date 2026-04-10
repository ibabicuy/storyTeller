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

  useEffect(() => {
    setSavedProject(project);
    setDescription(project?.description ?? "");
    setStoryText(initialStoryText);
    setStatus("idle");
  }, [initialStoryText, project]);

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
