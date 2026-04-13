"use client";

import { useEffect, useState } from "react";

import type {
  CuratedEvidenceItemResponse,
  ExplorationCharacterDetailResponse,
  ExplorationCharacterListResponse,
  ExplorationQueryParams,
  ExplorationRelationshipListResponse,
  ExplorationSearchResponse,
  ExplorationTimelineResponse,
} from "../../lib/api/contracts";
import {
  getProjectExplorationCharacterDetail,
  getProjectExplorationCharacters,
  getProjectExplorationRelationships,
  getProjectExplorationSearch,
  getProjectExplorationTimeline,
} from "../../lib/api/projects";
import { ProjectCharacterAtlas } from "./project-character-atlas";
import { ProjectCharacterDetail } from "./project-character-detail";
import { ProjectEvidenceDrawer } from "./project-evidence-drawer";
import { ProjectExplorationFilters } from "./project-exploration-filters";
import { ProjectRelationshipsView } from "./project-relationships-view";
import { ProjectTimelineView } from "./project-timeline-view";

type ProjectExplorationWorkspaceProps = {
  projectId: string;
};

export function ProjectExplorationWorkspace({ projectId }: ProjectExplorationWorkspaceProps) {
  const [view, setView] = useState<"characters" | "timeline" | "relationships">("characters");
  const [filters, setFilters] = useState<ExplorationQueryParams>({});
  const [characterList, setCharacterList] = useState<ExplorationCharacterListResponse | null>(null);
  const [timeline, setTimeline] = useState<ExplorationTimelineResponse | null>(null);
  const [searchResults, setSearchResults] = useState<ExplorationSearchResponse | null>(null);
  const [selectedCharacterId, setSelectedCharacterId] = useState<string | null>(null);
  const [selectedTimelineId, setSelectedTimelineId] = useState<string | null>(null);
  const [characterDetail, setCharacterDetail] = useState<ExplorationCharacterDetailResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [navigationHistory, setNavigationHistory] = useState<Array<{entityType: string, entityId: string}>>([]);
  const [relationshipList, setRelationshipList] = useState<ExplorationRelationshipListResponse | null>(null);
  const [selectedRelationshipId, setSelectedRelationshipId] = useState<string | null>(null);
  const [drawerEvidence, setDrawerEvidence] = useState<CuratedEvidenceItemResponse[]>([]);
  const [drawerTitle, setDrawerTitle] = useState<string>("Character evidence");
  const [drawerEmptyMessage, setDrawerEmptyMessage] = useState<string>("No character evidence is available for the current selection.");

  useEffect(() => {
    let active = true;

    void Promise.all([
      getProjectExplorationCharacters(projectId, filters),
      getProjectExplorationTimeline(projectId, filters),
      getProjectExplorationSearch(projectId, filters),
      getProjectExplorationRelationships(projectId, filters),
    ])
      .then(([nextCharacters, nextTimeline, nextSearch, nextRelationships]) => {
        if (!active) {
          return;
        }
        setCharacterList(nextCharacters);
        setTimeline(nextTimeline);
        setSearchResults(nextSearch);
        setRelationshipList(nextRelationships);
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
        setDrawerEvidence(nextDetail.evidence);
        setDrawerTitle("Character evidence");
        setDrawerEmptyMessage("No character evidence is available for the current selection.");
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

  function navigateToEntity(recordId: string, _recordType: string) {
    if (selectedCharacterId) {
      setNavigationHistory((prev) => {
        const next = [...prev, { entityType: "character", entityId: selectedCharacterId }];
        return next.length > 20 ? next.slice(-20) : next;
      });
    }
    setSelectedCharacterId(recordId);
  }

  function navigateBack() {
    setNavigationHistory((prev) => {
      const next = [...prev];
      const last = next.pop();
      if (last) {
        setSelectedCharacterId(last.entityId);
      }
      return next;
    });
  }

  function handleRelationshipEvidenceClick(_relationshipId: string, evidence: CuratedEvidenceItemResponse[]) {
    setDrawerEvidence(evidence);
    setDrawerTitle("Relationship evidence");
    setDrawerEmptyMessage("No supporting evidence is available for this relationship.");
  }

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
            onClick={() => { setView("characters"); setNavigationHistory([]); }}
          >
            Characters
          </button>
          <button
            className={`button ${view === "timeline" ? "" : "button--secondary"}`}
            type="button"
            onClick={() => { setView("timeline"); setNavigationHistory([]); }}
          >
            Timeline
          </button>
          <button
            className={`button ${view === "relationships" ? "" : "button--secondary"}`}
            type="button"
            onClick={() => { setView("relationships"); setNavigationHistory([]); }}
          >
            Relationships
          </button>
        </div>
      </div>

      <p className="muted">
        Search by alias, navigate relationships, and inspect source evidence without leaving the project.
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
            <ProjectCharacterDetail
              detail={characterDetail}
              navigationHistoryDepth={navigationHistory.length}
              onBack={navigateBack}
              onEntityClick={navigateToEntity}
              onRelationshipEvidenceClick={handleRelationshipEvidenceClick}
            />
            <ProjectEvidenceDrawer
              title={drawerTitle}
              evidence={drawerEvidence}
              emptyMessage={drawerEmptyMessage}
            />
          </div>
        </div>
      ) : view === "timeline" ? (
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
      ) : view === "relationships" ? (
        <div className="grid grid--two exploration-grid">
          <ProjectRelationshipsView
            items={relationshipList?.items ?? []}
            selectedRelationshipId={selectedRelationshipId}
            onSelect={(relId) => {
              setSelectedRelationshipId(relId);
              const rel = relationshipList?.items.find((r) => r.relationshipId === relId);
              if (rel) {
                setDrawerTitle("Relationship evidence");
                setDrawerEmptyMessage("No supporting evidence is available for this relationship.");
              }
            }}
            onEntityClick={navigateToEntity}
          />
          <ProjectEvidenceDrawer
            title={drawerTitle}
            evidence={drawerEvidence}
            emptyMessage={drawerEmptyMessage}
          />
        </div>
      ) : null}
    </section>
  );
}
