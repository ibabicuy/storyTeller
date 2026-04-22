"use client";

import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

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
    <div className="flex flex-col gap-2">
      <Label htmlFor="exploration-spoiler-boundary">Spoiler boundary</Label>
      <Select value={value} onValueChange={(v) => onChange(v ?? "")}>
        <SelectTrigger id="exploration-spoiler-boundary">
          <SelectValue placeholder="Show all discovered sections" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="">Show all discovered sections</SelectItem>
          {options.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              Through {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
