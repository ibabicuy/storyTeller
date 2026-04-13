"use client";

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
    <section className="panel stack">
      <div className="button-row">
        <div>
          <span className="pill">Exploration controls</span>
          <h3>Search, filter, and scope spoilers</h3>
        </div>
        <button
          className="button button--secondary"
          type="button"
          onClick={() => onChange({})}
        >
          Clear filters
        </button>
      </div>

      <div className="grid grid--two exploration-filter-grid">
        <div className="field">
          <label htmlFor="exploration-search">Search the story world</label>
          <input
            id="exploration-search"
            value={filters.q ?? ""}
            onChange={(event) => onChange({ ...filters, q: event.target.value || undefined })}
            placeholder="Search characters, aliases, events, places..."
          />
        </div>

        <ProjectSpoilerBoundary
          value={filters.spoilerBoundary ?? ""}
          options={metadata?.sections ?? []}
          onChange={(value) => onChange({ ...filters, spoilerBoundary: value || undefined })}
        />
      </div>

      <div className="grid grid--three exploration-filter-grid">
        <div className="field">
          <label htmlFor="exploration-character-filter">Character filter</label>
          <select
            id="exploration-character-filter"
            value={filters.character ?? ""}
            onChange={(event) => onChange({ ...filters, character: event.target.value || undefined })}
          >
            <option value="">All characters</option>
            {(metadata?.characters ?? []).map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="exploration-location-filter">Location filter</label>
          <select
            id="exploration-location-filter"
            value={filters.location ?? ""}
            onChange={(event) => onChange({ ...filters, location: event.target.value || undefined })}
          >
            <option value="">All locations</option>
            {(metadata?.locations ?? []).map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="exploration-section-filter">Section filter</label>
          <select
            id="exploration-section-filter"
            value={filters.section ?? ""}
            onChange={(event) => onChange({ ...filters, section: event.target.value || undefined })}
          >
            <option value="">All sections</option>
            {(metadata?.sections ?? []).map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {filters.q ? (
        <div className="exploration-search-meta">
          Search hits: {searchResults?.results.length ?? 0}
        </div>
      ) : null}
    </section>
  );
}
