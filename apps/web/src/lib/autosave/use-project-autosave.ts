"use client";

import { useCallback, useEffect, useState } from "react";

import type { ProjectOverviewResponse } from "../api/contracts";
import { autosaveProject } from "../api/projects";

type AutosaveStatus = "idle" | "dirty" | "saving" | "saved" | "error";

type UseProjectAutosaveOptions = {
  project: ProjectOverviewResponse | null;
  initialStoryText?: string;
};

// NOTE: hook name retained for import stability, but behaviour is now
// explicit-save (no debounced autosave). The parent calls `save()` from
// a Save button; local state diverges from `savedProject` while dirty
// and snaps back on Cancel.
export function useProjectAutosave({ project, initialStoryText = "" }: UseProjectAutosaveOptions) {
  const [description, setDescription] = useState(project?.description ?? "");
  const [storyText, setStoryText] = useState(initialStoryText);
  const [status, setStatus] = useState<AutosaveStatus>("idle");
  const [savedProject, setSavedProject] = useState<ProjectOverviewResponse | null>(project);
  const projectId = project?.projectId ?? null;

  // Reset on project switch only.
  useEffect(() => {
    setSavedProject(project);
    setDescription(project?.description ?? "");
    setStoryText(initialStoryText);
    setStatus("idle");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId]);

  // Sync refreshed project reference (e.g. status polling) without wiping edits.
  useEffect(() => {
    if (project && project.projectId === savedProject?.projectId) {
      setSavedProject(project);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [project]);

  // Mark dirty when local diverges from saved; drop back to idle when equal.
  useEffect(() => {
    if (!project) return;
    if (status === "saving") return;
    const baseline = savedProject?.description ?? project.description;
    const descriptionChanged = description !== baseline;
    const storyChanged =
      project.sourceKind === "pasted_text" && storyText !== initialStoryText;
    const dirty = descriptionChanged || storyChanged;
    if (dirty && status !== "dirty") {
      setStatus("dirty");
    } else if (!dirty && status === "dirty") {
      setStatus("idle");
    }
  }, [description, initialStoryText, project, savedProject, status, storyText]);

  // Auto-collapse "saved" → "idle" after 1.8s so the confirmation is readable.
  useEffect(() => {
    if (status !== "saved") return;
    const t = window.setTimeout(() => setStatus("idle"), 1800);
    return () => window.clearTimeout(t);
  }, [status]);

  const save = useCallback(async () => {
    if (!project) return;
    setStatus("saving");
    try {
      const updated = await autosaveProject(project.projectId, {
        description,
        storyText: project.sourceKind === "pasted_text" ? storyText : undefined,
      });
      setSavedProject(updated);
      setStatus("saved");
    } catch {
      setStatus("error");
    }
  }, [description, project, storyText]);

  const reset = useCallback(() => {
    setDescription(savedProject?.description ?? project?.description ?? "");
    setStoryText(initialStoryText);
    setStatus("idle");
  }, [initialStoryText, project, savedProject]);

  return {
    description,
    setDescription,
    storyText,
    setStoryText,
    status,
    savedProject,
    save,
    reset,
  };
}
