"use client";

import { ChangeEvent } from "react";

import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";

type SourceInputPanelProps = {
  storyText: string;
  onStoryTextChange: (value: string) => void;
  onStoryFileChange: (file: File | null) => void;
  selectedFileName: string | null;
};

export function SourceInputPanel({
  storyText,
  onStoryTextChange,
  onStoryFileChange,
  selectedFileName,
}: SourceInputPanelProps) {
  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    onStoryFileChange(event.target.files?.[0] ?? null);
  }

  return (
    <Card aria-labelledby="source-material-heading">
      <CardHeader className="gap-3">
        <Badge variant="outline" className="w-fit">
          Choose one input path
        </Badge>
        <CardTitle id="source-material-heading" className="text-xl">
          Source material
        </CardTitle>
        <p className="text-[--muted-foreground]">
          Paste the story text directly or upload a single file. The form will use whichever source
          you provide.
        </p>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="flex flex-col gap-2">
            <Label htmlFor="story-text">Story text</Label>
            <Textarea
              id="story-text"
              name="storyText"
              value={storyText}
              onChange={(event) => onStoryTextChange(event.target.value)}
              placeholder="Paste the source text here."
            />
          </div>

          <div className="flex flex-col gap-2">
            <Label htmlFor="story-file">Story file</Label>
            <Input
              id="story-file"
              name="storyFile"
              type="file"
              onChange={handleFileChange}
              accept=".txt,.pdf,.docx,.epub"
            />
            <p className="text-[--muted-foreground] text-sm">
              {selectedFileName
                ? `Selected file: ${selectedFileName}`
                : "Supported in Phase 1 as a single uploaded story file."}
            </p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
