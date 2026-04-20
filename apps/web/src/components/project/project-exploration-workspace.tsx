"use client";

import { useEffect, useState } from "react";

import type {
  ExplorationCharacterDetailResponse,
  ExplorationCharacterListResponse,
  ExplorationQueryParams,
  ExplorationSearchResponse,
  ExplorationTimelineResponse,
} from "../../lib/api/contracts";
import {
  getProjectExplorationCharacterDetail,
  getProjectExplorationCharacters,
  getProjectExplorationSearch,
  getProjectExplorationTimeline,
} from "../../lib/api/projects";
import { ProjectCharacterAtlas } from "./project-character-atlas";
import { ProjectCharacterDetail } from "./project-character-detail";
import { ProjectEvidenceDrawer } from "./project-evidence-drawer";
import { ProjectExplorationFilters } from "./project-exploration-filters";
import { ProjectTimelineView } from "./project-timeline-view";

type ProjectExplorationWorkspaceProps = {
  projectId: string;
};

export function ProjectExplorationWorkspace({ projectId }: ProjectExplorationWorkspaceProps) {
  const [view, setView] = useState<"characters" | "timeline">("characters");
  const [filters, setFilters] = useState<ExplorationQueryParams>({});
  const [characterList, setCharacterList] = useState<ExplorationCharacterListResponse | null>(null);
  const [timeline, setTimeline] = useState<ExplorationTimelineResponse | null>(null);
  const [searchResults, setSearchResults] = useState<ExplorationSearchResponse | null>(null);
  const [selectedCharacterId, setSelectedCharacterId] = useState<string | null>(null);
  const [selectedTimelineId, setSelectedTimelineId] = useState<string | null>(null);
  const [characterDetail, setCharacterDetail] = useState<ExplorationCharacterDetailResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    void Promise.all([
      getProjectExplorationCharacters(projectId, filters),
      getProjectExplorationTimeline(projectId, filters),
      getProjectExplorationSearch(projectId, filters),
    ])
      .then(([nextCharacters, nextTimeline, nextSearch]) => {
        if (!active) {
          return;
        }
        setCharacterList(nextCharacters);
        setTimeline(nextTimeline);
        setSearchResults(nextSearch);
        setSelectedCharacterId((current) => current ?? nextCharacters.items[0]?.recordId ?? null);
        setSelectedTimelineId((current) => current ?? nextTimeline.items[0]?.recordId ?? null);
      })
      .catch((loadError) => {
        if (!active) {
          return;
        }
        setError(loadError instanceof Error ? loadError.message : "Exploration load failed.");
      });

    return () => {
      active = false;
    };
  }, [filters, projectId]);

  useEffect(() => {
    if (!selectedCharacterId) {
      setCharacterDetail(null);
      return;
    }

    let active = true;
    void getProjectExplorationCharacterDetail(projectId, selectedCharacterId)
      .then((nextDetail) => {
        if (!active) {
          return;
        }
        setCharacterDetail(nextDetail);
      })
      .catch((loadError) => {
        if (!active) {
          return;
        }
        setError(loadError instanceof Error ? loadError.message : "Character detail load failed.");
      });

    return () => {
      active = false;
    };
  }, [projectId, selectedCharacterId]);

  const activeMetadata = characterList?.filters ?? timeline?.filters ?? null;
  const selectedTimelineItem = timeline?.items.find((item) => item.recordId === selectedTimelineId) ?? null;

  return (
    <section className="panel stack" aria-label="Project exploration workspace">
      <div className="button-row">
        <div>
          <span className="pill">Exploration</span>
          <h2>Explore the story world</h2>
        </div>
        <div className="button-row">
          <button
            className={`button ${view === "characters" ? "" : "button--secondary"}`}
            type="button"
            onClick={() => setView("characters")}
          >
            Characters
          </button>
          <button
            className={`button ${view === "timeline" ? "" : "button--secondary"}`}
            type="button"
            onClick={() => setView("timeline")}
          >
            Timeline
          </button>
        </div>
      </div>

      <p className="muted">
        Search by alias, narrow the exploration scope, and inspect source evidence without leaving the project.
      </p>

      {error ? <p className="error">{error}</p> : null}

      <ProjectExplorationFilters
        filters={filters}
        metadata={activeMetadata}
        searchResults={searchResults}
        onChange={setFilters}
      />

      {searchResults?.results.length ? (
        <section className="panel stack">
          <h3>Search results across the project</h3>
          <div className="card-list">
            {searchResults.results.map((result) => (
              <article key={result.recordId} className="card-link">
                <strong>{result.canonicalName}</strong>
                <div className="muted">
                  {result.recordType} · matched on {result.matchedOn.join(", ")}
                </div>
                {result.summary ? <p>{result.summary}</p> : null}
              </article>
            ))}
          </div>
        </section>
      ) : null}

      {view === "characters" ? (
        <div className="grid grid--two exploration-grid">
          <ProjectCharacterAtlas
            items={characterList?.items ?? []}
            selectedRecordId={selectedCharacterId}
            onSelect={setSelectedCharacterId}
          />
          <div className="stack">
            <ProjectCharacterDetail detail={characterDetail} />
            <ProjectEvidenceDrawer
              title="Character evidence"
              evidence={characterDetail?.evidence ?? []}
              emptyMessage="No character evidence is available for the current selection."
            />
          </div>
        </div>
      ) : (
        <div className="grid grid--two exploration-grid">
          <ProjectTimelineView
            items={timeline?.items ?? []}
            selectedRecordId={selectedTimelineId}
            onSelect={setSelectedTimelineId}
          />
          <ProjectEvidenceDrawer
            title="Timeline evidence"
            evidence={selectedTimelineItem?.evidence ?? []}
            emptyMessage="Choose an event to inspect its supporting evidence."
          />
        </div>
      )}
    </section>
  );
}
