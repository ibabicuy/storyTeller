"use client";

import { ChangeEvent } from "react";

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
    <section className="panel stack" aria-labelledby="source-material-heading">
      <div className="stack">
        <span className="pill">Choose one input path</span>
        <h2 id="source-material-heading">Source material</h2>
        <p>Paste the story text directly or upload a single file. The form will use whichever source you provide.</p>
      </div>

      <div className="grid grid--two">
        <div className="field">
          <label htmlFor="story-text">Story text</label>
          <textarea
            id="story-text"
            name="storyText"
            value={storyText}
            onChange={(event) => onStoryTextChange(event.target.value)}
            placeholder="Paste the source text here."
          />
        </div>

        <div className="field">
          <label htmlFor="story-file">Story file</label>
          <input
            id="story-file"
            name="storyFile"
            type="file"
            onChange={handleFileChange}
            accept=".txt,.pdf,.docx,.epub"
          />
          <p className="muted">
            {selectedFileName
              ? `Selected file: ${selectedFileName}`
              : "Supported in Phase 1 as a single uploaded story file."}
          </p>
        </div>
      </div>
    </section>
  );
}
