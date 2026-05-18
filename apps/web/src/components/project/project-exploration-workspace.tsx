"use client";

import { useEffect, useMemo, useState } from "react";

import { Clock, Layers, Network, Share2, Users } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useMotionPreset } from "@/lib/motion/use-motion-preset";
import { tabContentVariants } from "@/lib/motion/variants";

import type {
  ArcResponse,
  CuratedEvidenceItemResponse,
  ExplorationCharacterDetailResponse,
  ExplorationCharacterListResponse,
  ExplorationQueryParams,
  ExplorationRelationshipListResponse,
  ExplorationSearchResponse,
  ExplorationTimelineResponse,
} from "../../lib/api/contracts";
import {
  getArc,
  getProjectExplorationCharacterDetail,
  getProjectExplorationCharacters,
  getProjectExplorationRelationships,
  getProjectExplorationSearch,
  getProjectExplorationTimeline,
  listArcs,
} from "../../lib/api/projects";
import { ProjectCharacterAtlas } from "./project-character-atlas";
import { ProjectCharacterDetail } from "./project-character-detail";
import { ProjectEvidenceDrawer } from "./project-evidence-drawer";
import { ProjectExplorationFilters } from "./project-exploration-filters";
import { ProjectRelationshipsView } from "./project-relationships-view";
import { ProjectTimelineView } from "./project-timeline-view";
import { ProjectArcsView } from "./project-arcs-view";
import { ProjectGraphView } from "./project-graph-view";

type ExplorationView = "characters" | "timeline" | "relationships" | "graph" | "arcs";

type ProjectExplorationWorkspaceProps = {
  projectId: string;
  refreshKey?: number;
};

/**
 * Exploration workspace — Slice 3 migration.
 *
 * Tab shell: shadcn `Tabs` in CONTROLLED mode (`value={view}` + `onValueChange`)
 * with `AnimatePresence mode="wait" initial={false}` crossfade keyed on the
 * active tab. Motion variants are `tabContentVariants` from the Slice 1
 * motion primitives, funneled through `useMotionPreset` so the
 * `prefers-reduced-motion` user preference collapses transform animations
 * to opacity-only (≤120ms). See 07-UI-SPEC Interaction Contracts, section
 * "Tabs — controlled mode", and 07-RESEARCH §7 Risk 7 for the controlled-mode
 * requirement.
 *
 * Phase 6 Interaction Contracts preserved:
 *   - filter/search/spoiler state lives OUTSIDE the Tabs wrapper (at workspace
 *     level), so switching tabs does NOT unmount the filter row.
 *   - per-tab navigation history STILL resets on tab switch (via setView +
 *     setNavigationHistory([]) wrapper in onValueChange).
 *   - keyboard arrow-key navigation between triggers is handled natively by
 *     base-ui Tabs.
 *
 * Tab labels are the exact UI-SPEC copywriting-contract strings: "Characters"
 * / "Timeline" / "Relationships", each paired with a lucide icon
 * (Users / Clock / Network).
 *
 * NOTE: All legacy CSS classes (`.panel`, `.pill`, `.card-link`,
 * `.exploration-*`) have been migrated to Tailwind utilities as of Slice 6.
 */
export function ProjectExplorationWorkspace({ projectId, refreshKey = 0 }: ProjectExplorationWorkspaceProps) {
  const [view, setView] = useState<ExplorationView>("characters");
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
  const [arcDetails, setArcDetails] = useState<Map<string, ArcResponse>>(new Map());
  const [arcsFetched, setArcsFetched] = useState(false);

  const eventArcMap = useMemo<Map<string, string[]>>(() => {
    const map = new Map<string, string[]>();
    for (const arc of arcDetails.values()) {
      for (const event of arc.events) {
        const existing = map.get(event.eventId) ?? [];
        map.set(event.eventId, [...existing, arc.name]);
      }
    }
    return map;
  }, [arcDetails]);

  const tabVariants = useMotionPreset(tabContentVariants);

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
  }, [filters, projectId, refreshKey]);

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

  useEffect(() => {
    if (view !== "arcs" || arcsFetched) return;

    let active = true;
    setArcsFetched(true);

    void listArcs(projectId)
      .then((arcList) => {
        if (!active) return;
        return Promise.all(arcList.map((a) => getArc(projectId, a.arcId)));
      })
      .then((details) => {
        if (!active || !details) return;
        setArcDetails((prev) => {
          const next = new Map(prev);
          for (const d of details) next.set(d.arcId, d);
          return next;
        });
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Arc load failed.");
      });

    return () => { active = false; };
  }, [view, arcsFetched, projectId]);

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

  const handleViewChange = (nextValue: string) => {
    const nextView = nextValue as ExplorationView;
    setView(nextView);
    // Phase 6 Interaction Contract: per-tab nav history resets on tab switch.
    setNavigationHistory([]);
    // Reset shared drawer state so switching to Relationships doesn't leak
    // the last character's evidence into the relationship evidence panel.
    if (nextView === "relationships") {
      setDrawerEvidence([]);
      setDrawerTitle("Relationship evidence");
      setDrawerEmptyMessage("Select a relationship to see its supporting evidence.");
      setSelectedRelationshipId(null);
    } else if (nextView === "characters") {
      setDrawerTitle("Character evidence");
      setDrawerEmptyMessage("No character evidence is available for the current selection.");
    } else if (nextView === "graph") {
      setDrawerEvidence([]);
      setDrawerTitle("Graph");
      setDrawerEmptyMessage("");
    } else if (nextView === "arcs") {
      setDrawerEvidence([]);
      setDrawerTitle("Arcs");
      setDrawerEmptyMessage("");
    }
  };

  return (
    <section className="grid gap-4 rounded-[var(--radius)] border border-border bg-card p-6" aria-label="Project exploration workspace">
      <div className="flex flex-wrap items-center gap-3">
        <div>
          <span className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-2 text-[0.95rem]">Exploration</span>
          <h2>Explore the story world</h2>
        </div>
      </div>

      <p className="text-muted-foreground">
        Search by alias, navigate relationships, and inspect source evidence without leaving the project.
      </p>

      {error ? <p className="font-bold text-destructive">{error}</p> : null}

      <ProjectExplorationFilters
        filters={filters}
        metadata={activeMetadata}
        searchResults={searchResults}
        onChange={setFilters}
      />

      {searchResults?.results.length ? (
        <section className="grid gap-4 rounded-[var(--radius)] border border-border bg-card p-6">
          <h3>Search results across the project</h3>
          <div className="grid gap-3.5">
            {searchResults.results.map((result) => (
              <article key={result.recordId} className="block rounded-[var(--radius)] border border-border bg-card p-4.5 no-underline">
                <strong>{result.canonicalName}</strong>
                <div className="text-muted-foreground">
                  {result.recordType} · matched on {result.matchedOn.join(", ")}
                </div>
                {result.summary ? <p>{result.summary}</p> : null}
              </article>
            ))}
          </div>
        </section>
      ) : null}

      <Tabs value={view} onValueChange={handleViewChange} className="flex-col gap-8 mt-4">
        <TabsList className="grid grid-cols-5 w-full h-12 p-1 shadow-[var(--shadow-ambient)]">
          <TabsTrigger value="characters">
            <Users className="mr-2 h-4 w-4" />
            Characters
          </TabsTrigger>
          <TabsTrigger value="timeline">
            <Clock className="mr-2 h-4 w-4" />
            Timeline
          </TabsTrigger>
          <TabsTrigger value="relationships">
            <Network className="mr-2 h-4 w-4" />
            Relationships
          </TabsTrigger>
          <TabsTrigger value="graph">
            <Share2 className="mr-2 h-4 w-4" />
            Graph
          </TabsTrigger>
          <TabsTrigger value="arcs">
            <Layers className="mr-2 h-4 w-4" />
            Arcs
          </TabsTrigger>
        </TabsList>

        <AnimatePresence mode="wait" initial={false}>
          <motion.div
            key={view}
            variants={tabVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            className="min-h-[560px]"
          >
            <TabsContent value="characters">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
                <ProjectCharacterAtlas
                  items={characterList?.items ?? []}
                  selectedRecordId={selectedCharacterId}
                  onSelect={setSelectedCharacterId}
                />
                <div className="grid gap-4">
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
            </TabsContent>

            <TabsContent value="timeline">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
                <ProjectTimelineView
                  items={timeline?.items ?? []}
                  selectedRecordId={selectedTimelineId}
                  onSelect={setSelectedTimelineId}
                  eventArcMap={eventArcMap}
                />
                <ProjectEvidenceDrawer
                  title="Timeline evidence"
                  evidence={selectedTimelineItem?.evidence ?? []}
                  emptyMessage="Choose an event to inspect its supporting evidence."
                />
              </div>
            </TabsContent>

            <TabsContent value="relationships">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
                <ProjectRelationshipsView
                  items={relationshipList?.items ?? []}
                  selectedRelationshipId={selectedRelationshipId}
                  onSelect={(relId) => {
                    setSelectedRelationshipId(relId);
                    const rel = relationshipList?.items.find((r) => r.relationshipId === relId);
                    if (rel) {
                      setDrawerEvidence(rel.evidence);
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
            </TabsContent>

            <TabsContent value="graph">
              <ProjectGraphView
                projectId={projectId}
                relationshipList={relationshipList}
                timeline={timeline}
              />
            </TabsContent>

            <TabsContent value="arcs">
              <ProjectArcsView
                projectId={projectId}
                allProjectEvents={
                  (timeline?.items ?? []).map((item) => ({
                    recordId: item.recordId,
                    canonicalName: item.canonicalName,
                  }))
                }
              />
            </TabsContent>
          </motion.div>
        </AnimatePresence>
      </Tabs>
    </section>
  );
}
