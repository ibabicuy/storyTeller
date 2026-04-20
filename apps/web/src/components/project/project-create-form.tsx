"use client";

import { startTransition, useState } from "react";
import { useRouter } from "next/navigation";

import {
  createProjectFromText,
  createProjectFromUpload,
  normalizeProjectRoute,
} from "../../lib/api/projects";
import { SourceInputPanel } from "./source-input-panel";

export function ProjectCreateForm() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [storyText, setStoryText] = useState("");
  const [storyFile, setStoryFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    const trimmedTitle = title.trim();
    const trimmedDescription = description.trim();
    const trimmedStoryText = storyText.trim();

    if (!trimmedTitle || !trimmedDescription) {
      setError("Project title and short description are required.");
      return;
    }

    if (!storyFile && !trimmedStoryText) {
      setError("Provide either story text or a single story file.");
      return;
    }

    setIsSubmitting(true);

    try {
      const project = storyFile
        ? await createProjectFromUpload({
            title: trimmedTitle,
            description: trimmedDescription,
            sourceKind: "uploaded_file",
            storyFile,
          })
        : await createProjectFromText({
            title: trimmedTitle,
            description: trimmedDescription,
            sourceKind: "pasted_text",
            storyText: trimmedStoryText,
          });

      startTransition(() => {
        router.push(normalizeProjectRoute(project.overviewRoute));
      });
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Project creation failed.");
      setIsSubmitting(false);
      return;
    }

    setIsSubmitting(false);
  }

  return (
    <form className="stack" onSubmit={handleSubmit}>
      <section className="panel stack">
        <span className="pill">Step 1</span>
        <h1>Create a canonical story project</h1>
        <p>
          Start by naming the story and describing what this project represents. Source material
          comes second.
        </p>

        <div className="grid grid--two">
          <div className="field">
            <label htmlFor="project-title">Project title</label>
            <input
              id="project-title"
              name="title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="The Left Hand of Darkness"
            />
          </div>

          <div className="field">
            <label htmlFor="project-description">Short description</label>
            <textarea
              id="project-description"
              name="description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              placeholder="What makes this story worth tracking?"
            />
          </div>
        </div>
      </section>

      <SourceInputPanel
        storyText={storyText}
        onStoryTextChange={setStoryText}
        onStoryFileChange={setStoryFile}
        selectedFileName={storyFile?.name ?? null}
      />

      <div className="button-row">
        <button className="button" type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Creating project..." : "Create project"}
        </button>
      </div>

      {error ? <p className="error">{error}</p> : null}
    </form>
  );
}
