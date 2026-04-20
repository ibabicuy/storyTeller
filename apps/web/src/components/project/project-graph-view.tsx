'use client';

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import dynamic from 'next/dynamic';
import { X } from 'lucide-react';
import { AnimatePresence, motion } from 'motion/react';

import type {
  ExplorationCharacterDetailResponse,
  ExplorationRelationshipListResponse,
  ExplorationTimelineResponse,
  ExplorationTimelineItemResponse,
} from '../../lib/api/contracts';
import { getProjectExplorationCharacterDetail } from '../../lib/api/projects';
import type { GraphNode, GraphLink } from './project-graph-canvas';
import { ProjectGraphEventCard } from './project-graph-event-card';
import { ProjectCharacterDetail } from './project-character-detail';

// SSR guard: force-graph / 3d-force-graph access window/canvas on module import.
// MUST be called at top level of this 'use client' file — not inside a component.
const ProjectGraphCanvas = dynamic(
  () => import('./project-graph-canvas').then((m) => ({ default: m.ProjectGraphCanvas })),
  {
    ssr: false,
    loading: () => (
      <div
        className="min-h-[600px] animate-pulse bg-muted rounded-[var(--radius)]"
        aria-label="Loading graph"
      />
    ),
  }
);

type GraphMode = '2d' | '3d';
type GraphSubject = 'character' | 'event';

interface ProjectGraphViewProps {
  projectId: string;
  relationshipList: ExplorationRelationshipListResponse | null;
  timeline: ExplorationTimelineResponse | null;
}

// Build graph data from relationship list (character relationship graph)
function buildCharacterGraphData(
  items: ExplorationRelationshipListResponse['items'],
  primaryColor: string,
  secondaryColor: string,
): { nodes: GraphNode[]; links: GraphLink[] } {
  const nodeMap = new Map<string, GraphNode>();
  for (const rel of items) {
    const colorFor = (t: string) => (t === 'character' ? primaryColor : secondaryColor);
    if (!nodeMap.has(rel.sourceRecordId)) {
      nodeMap.set(rel.sourceRecordId, {
        id: rel.sourceRecordId,
        name: rel.sourceCanonicalName,
        val: Math.max(1, rel.evidenceCount),
        color: colorFor(rel.sourceRecordType),
        recordType: rel.sourceRecordType,
      });
    }
    if (!nodeMap.has(rel.targetRecordId)) {
      nodeMap.set(rel.targetRecordId, {
        id: rel.targetRecordId,
        name: rel.targetCanonicalName,
        val: Math.max(1, rel.evidenceCount),
        color: colorFor(rel.targetRecordType),
        recordType: rel.targetRecordType,
      });
    }
  }
  const links: GraphLink[] = items.map((rel) => ({
    source: rel.sourceRecordId,
    target: rel.targetRecordId,
    label: rel.relationshipType,
  }));
  return { nodes: Array.from(nodeMap.values()), links };
}

// Build graph data from timeline (event timeline graph — chronological directed edges, D-10)
function buildTimelineGraphData(
  items: ExplorationTimelineResponse['items'],
  eventColor: string,
): { nodes: GraphNode[]; links: GraphLink[] } {
  // Sort: null narrativeOrder sorts last (treated as Infinity, D-10)
  const sorted = [...items].sort(
    (a, b) => (a.narrativeOrder ?? Infinity) - (b.narrativeOrder ?? Infinity),
  );
  const nodes: GraphNode[] = sorted.map((item) => ({
    id: item.recordId,
    name: item.canonicalName,
    val: Math.max(1, item.evidenceCount),
    color: eventColor,
    recordType: 'event' as const,
  }));
  // Directed edges: event[i] → event[i+1] (D-10, D-11: no cross-event edges)
  const links: GraphLink[] = sorted.slice(0, -1).map((item, i) => ({
    source: item.recordId,
    target: sorted[i + 1].recordId,
    label: item.orderLabel ?? '',
  }));
  return { nodes, links };
}

export function ProjectGraphView({ projectId, relationshipList, timeline }: ProjectGraphViewProps) {
  const [graphMode, setGraphMode] = useState<GraphMode>('2d');        // D-04, D-06: default 2D
  const [graphSubject, setGraphSubject] = useState<GraphSubject>('character'); // D-03
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);    // D-07
  const [selectedCharacterDetail, setSelectedCharacterDetail] = useState<ExplorationCharacterDetailResponse | null>(null);
  const fitViewRef = useRef<(() => void) | null>(null);

  // Resolve CSS colors for canvas rendering at mount (canvas ctx cannot resolve CSS vars).
  // Fallbacks are HSL strings (no hex literals — enforced by tokens.spec.ts).
  const [resolvedColors, setResolvedColors] = useState({
    primary: 'hsl(22 64% 42%)',
    secondary: 'hsl(38 92% 50%)',
  });
  useEffect(() => {
    const style = getComputedStyle(document.documentElement);
    setResolvedColors({
      primary: style.getPropertyValue('--primary').trim() || 'hsl(22 64% 42%)',
      secondary: style.getPropertyValue('--secondary').trim() || 'hsl(38 92% 50%)',
    });
  }, []);

  // Build graph data — memoized to prevent simulation restarts on unrelated re-renders (Pitfall 3)
  const characterGraphData = useMemo(
    () =>
      buildCharacterGraphData(
        relationshipList?.items ?? [],
        resolvedColors.primary,
        resolvedColors.secondary,
      ),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [relationshipList?.items, resolvedColors.primary, resolvedColors.secondary],
  );
  const timelineGraphData = useMemo(
    () => buildTimelineGraphData(timeline?.items ?? [], resolvedColors.secondary),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [timeline?.items, resolvedColors.secondary],
  );

  const activeGraphData = graphSubject === 'character' ? characterGraphData : timelineGraphData;

  const handleNodeClick = useCallback((node: GraphNode) => {
    setSelectedNode(node);
    setSelectedCharacterDetail(null); // clear stale detail while loading
    if (node.recordType !== 'event') {
      getProjectExplorationCharacterDetail(projectId, node.id)
        .then(setSelectedCharacterDetail)
        .catch(() => {}); // panel stays with name visible on error
    }
  }, [projectId]);

  const handleBackgroundClick = useCallback(() => {
    setSelectedNode(null); // D-09: clicking empty canvas closes detail panel
    setSelectedCharacterDetail(null);
  }, []);

  const handleRegisterFitView = useCallback((fn: () => void) => {
    fitViewRef.current = fn;
  }, []);

  // Test compatibility: listen for programmatic node selection via CustomEvent
  useEffect(() => {
    function onTestSelectNode(e: Event) {
      const detail = (e as CustomEvent<GraphNode>).detail;
      if (detail?.id) setSelectedNode(detail);
    }
    window.addEventListener('graph:selectNode', onTestSelectNode);
    return () => window.removeEventListener('graph:selectNode', onTestSelectNode);
  }, []);

  // Look up the full timeline item when an event node is selected
  const selectedEventItem: ExplorationTimelineItemResponse | null = useMemo(() => {
    if (!selectedNode || selectedNode.recordType !== 'event') return null;
    return timeline?.items.find((item) => item.recordId === selectedNode.id) ?? null;
  }, [selectedNode, timeline?.items]);

  const showPanel = selectedNode !== null;

  return (
    <div className="grid gap-4">
      {/* Graph tab header: subject sub-toggle + 2D/3D toggle + fit-to-view (D-03, D-04, D-25) */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        {/* Subject sub-toggle (D-03) */}
        <div
          className="inline-flex rounded-md border border-border overflow-hidden"
          role="group"
          aria-label="Graph subject"
        >
          <button
            type="button"
            className={`px-3 py-1.5 text-sm font-medium transition-colors ${
              graphSubject === 'character'
                ? 'bg-primary text-primary-foreground'
                : 'bg-card text-muted-foreground hover:bg-muted'
            }`}
            onClick={() => setGraphSubject('character')}
            aria-pressed={graphSubject === 'character'}
          >
            Characters
          </button>
          <button
            type="button"
            className={`px-3 py-1.5 text-sm font-medium border-l border-border transition-colors ${
              graphSubject === 'event'
                ? 'bg-primary text-primary-foreground'
                : 'bg-card text-muted-foreground hover:bg-muted'
            }`}
            onClick={() => setGraphSubject('event')}
            aria-pressed={graphSubject === 'event'}
          >
            Timeline
          </button>
        </div>

        <div className="flex items-center gap-2">
          {/* Fit-to-view button (D-25) */}
          <button
            type="button"
            className="rounded-md border border-border bg-card px-3 py-1.5 text-sm font-medium hover:bg-muted transition-colors"
            onClick={() => fitViewRef.current?.()}
            aria-label="Fit graph to view"
          >
            Fit view
          </button>

          {/* 2D / 3D segmented toggle (D-04, D-05, D-06) */}
          <div
            className="inline-flex rounded-md border border-border overflow-hidden"
            role="group"
            aria-label="Graph dimension"
          >
            <button
              type="button"
              className={`px-3 py-1.5 text-sm font-medium transition-colors ${
                graphMode === '2d'
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-card text-muted-foreground hover:bg-muted'
              }`}
              onClick={() => setGraphMode('2d')}
              aria-pressed={graphMode === '2d'}
            >
              2D
            </button>
            <button
              type="button"
              className={`px-3 py-1.5 text-sm font-medium border-l border-border transition-colors ${
                graphMode === '3d'
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-card text-muted-foreground hover:bg-muted'
              }`}
              onClick={() => setGraphMode('3d')}
              aria-pressed={graphMode === '3d'}
            >
              3D
            </button>
          </div>
        </div>
      </div>

      {/* Canvas + optional detail panel (D-07: 60/40 split when panel open) */}
      <div
        className={`grid gap-6 items-start ${
          showPanel ? 'grid-cols-1 lg:grid-cols-[3fr_2fr]' : 'grid-cols-1'
        }`}
      >
        {/* Graph canvas (D-23: pan/zoom native, D-24: min 600px height) */}
        <div className="min-h-[600px]">
          <ProjectGraphCanvas
            graphData={activeGraphData}
            graphMode={graphMode}
            onNodeClick={handleNodeClick}
            onBackgroundClick={handleBackgroundClick}
            onRegisterFitView={handleRegisterFitView}
          />
        </div>

        {/* Detail panel — slides in beside canvas (D-07, D-08, D-09) */}
        <AnimatePresence>
          {showPanel ? (
            <motion.div
              key="graph-detail-panel"
              data-testid="graph-detail-panel"
              initial={{ opacity: 0, x: 24 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 24 }}
              transition={{ duration: 0.2 }}
              className="grid gap-4"
            >
              {/* Close button (D-09) */}
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-medium text-muted-foreground">
                  {selectedNode?.recordType === 'event' ? 'Event details' : 'Character details'}
                </h3>
                <button
                  type="button"
                  className="rounded-md p-1.5 hover:bg-muted transition-colors"
                  onClick={() => setSelectedNode(null)}
                  aria-label="Close detail panel"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              {/* Character detail panel: reuse ProjectCharacterDetail (D-08) */}
              {selectedNode?.recordType !== 'event' ? (
                <ProjectCharacterDetail
                  detail={selectedCharacterDetail}
                  navigationHistoryDepth={0}
                  onBack={() => {}}
                  onEntityClick={() => {}}
                  onRelationshipEvidenceClick={() => {}}
                />
              ) : null}

              {/* Event detail card (D-08) */}
              {selectedNode?.recordType === 'event' ? (
                <ProjectGraphEventCard event={selectedEventItem} />
              ) : null}
            </motion.div>
          ) : null}
        </AnimatePresence>
      </div>

      {/* Empty state */}
      {activeGraphData.nodes.length === 0 ? (
        <div className="flex items-center justify-center min-h-[200px] text-muted-foreground text-sm">
          No {graphSubject === 'character' ? 'relationship' : 'timeline'} data to display.
        </div>
      ) : null}
    </div>
  );
}
