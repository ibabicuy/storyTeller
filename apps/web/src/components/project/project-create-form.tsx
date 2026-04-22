"use client";

import { startTransition, useState } from "react";
import { useRouter } from "next/navigation";

import {
  createProjectFromText,
  createProjectFromUpload,
  normalizeProjectRoute,
} from "../../lib/api/projects";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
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
    <form className="flex flex-col gap-6" onSubmit={handleSubmit}>
      <Card>
        <CardHeader className="gap-3">
          <Badge variant="outline" className="w-fit">
            Step 1
          </Badge>
          <CardTitle className="text-2xl">Create a canonical story project</CardTitle>
          <p className="text-[--muted-foreground]">
            Start by naming the story and describing what this project represents. Source material
            comes second.
          </p>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="project-title">Project title</Label>
              <Input
                id="project-title"
                name="title"
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                placeholder="The Left Hand of Darkness"
                autoFocus
              />
            </div>

            <div className="flex flex-col gap-2">
              <Label htmlFor="project-description">Short description</Label>
              <Textarea
                id="project-description"
                name="description"
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                placeholder="What makes this story worth tracking?"
              />
            </div>
          </div>
        </CardContent>
      </Card>

      <SourceInputPanel
        storyText={storyText}
        onStoryTextChange={setStoryText}
        onStoryFileChange={setStoryFile}
        selectedFileName={storyFile?.name ?? null}
      />

      <div className="flex flex-wrap gap-3">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Creating project..." : "Create project"}
        </Button>
      </div>

      {error ? (
        <Alert variant="destructive">
          <AlertTitle>Something went wrong</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      ) : null}
    </form>
  );
}
