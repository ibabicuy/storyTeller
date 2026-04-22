"use client";

import { Search, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import type {
  ExplorationFilterMetadataResponse,
  ExplorationQueryParams,
  ExplorationSearchResponse,
} from "../../lib/api/contracts";
import { ProjectSpoilerBoundary } from "./project-spoiler-boundary";

type ProjectExplorationFiltersProps = {
  filters: ExplorationQueryParams;
  metadata: ExplorationFilterMetadataResponse | null;
  searchResults: ExplorationSearchResponse | null;
  onChange: (next: ExplorationQueryParams) => void;
};

export function ProjectExplorationFilters({
  filters,
  metadata,
  searchResults,
  onChange,
}: ProjectExplorationFiltersProps) {
  return (
    <Card className="p-4 flex flex-col gap-4">
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-[18px] font-semibold leading-[1.3]">Search, filter, and scope spoilers</h3>
        <Button variant="ghost" onClick={() => onChange({})}>
          <X className="mr-1 h-4 w-4" />
          Clear filters
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="flex flex-col gap-2">
          <Label htmlFor="exploration-search">Search</Label>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              id="exploration-search"
              className="pl-9"
              value={filters.q ?? ""}
              onChange={(event) =>
                onChange({ ...filters, q: (event.target as HTMLInputElement).value || undefined })
              }
              placeholder="Search characters, aliases, events, places..."
            />
          </div>
        </div>

        <ProjectSpoilerBoundary
          value={filters.spoilerBoundary ?? ""}
          options={metadata?.sections ?? []}
          onChange={(value) => onChange({ ...filters, spoilerBoundary: value || undefined })}
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="flex flex-col gap-2">
          <Label htmlFor="filter-character">Character filter</Label>
          <Select
            value={filters.character ?? ""}
            onValueChange={(v) => onChange({ ...filters, character: v ?? undefined })}
          >
            <SelectTrigger id="filter-character">
              <SelectValue placeholder="All characters" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="">All characters</SelectItem>
              {(metadata?.characters ?? []).map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="flex flex-col gap-2">
          <Label htmlFor="filter-location">Location filter</Label>
          <Select
            value={filters.location ?? ""}
            onValueChange={(v) => onChange({ ...filters, location: v ?? undefined })}
          >
            <SelectTrigger id="filter-location">
              <SelectValue placeholder="All locations" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="">All locations</SelectItem>
              {(metadata?.locations ?? []).map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="flex flex-col gap-2">
          <Label htmlFor="filter-section">Section filter</Label>
          <Select
            value={filters.section ?? ""}
            onValueChange={(v) => onChange({ ...filters, section: v ?? undefined })}
          >
            <SelectTrigger id="filter-section">
              <SelectValue placeholder="All sections" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="">All sections</SelectItem>
              {(metadata?.sections ?? []).map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      {filters.q ? (
        <div className="text-[15px] text-muted-foreground leading-[1.4]">
          Search hits: {searchResults?.results.length ?? 0}
        </div>
      ) : null}
    </Card>
  );
}
