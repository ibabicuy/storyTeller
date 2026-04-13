"use client";

import type { ExplorationFilterOptionResponse } from "../../lib/api/contracts";

type ProjectSpoilerBoundaryProps = {
  value: string;
  options: ExplorationFilterOptionResponse[];
  onChange: (value: string) => void;
};

export function ProjectSpoilerBoundary({
  value,
  options,
  onChange,
}: ProjectSpoilerBoundaryProps) {
  return (
    <div className="field">
      <label htmlFor="exploration-spoiler-boundary">Spoiler boundary</label>
      <select
        id="exploration-spoiler-boundary"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      >
        <option value="">Show all discovered sections</option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            Through {option.label}
          </option>
        ))}
      </select>
    </div>
  );
}
