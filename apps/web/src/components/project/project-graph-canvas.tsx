'use client';

import { useEffect, useRef, useState } from 'react';

export interface GraphNode {
  id: string;
  name: string;
  val: number;
  color: string;
  recordType: 'character' | 'event' | 'location' | 'organization';
  // react-force-graph mutates these during simulation:
  x?: number;
  y?: number;
  z?: number;
}

export interface GraphLink {
  source: string;
  target: string;
  label: string;
}

interface ProjectGraphCanvasProps {
  graphData: { nodes: GraphNode[]; links: GraphLink[] };
  graphMode: '2d' | '3d';
  onNodeClick: (node: GraphNode) => void;
  onBackgroundClick: () => void;
  onRegisterFitView: (fn: () => void) => void;
}

/**
 * ProjectGraphCanvas — pure-imperative ForceGraph mount.
 *
 * Instead of importing from react-force-graph (which bundles 3d-force-graph-ar /
 * 3d-force-graph-vr whose legacy UMD deps reference THREE and AFRAME as globals),
 * we dynamically import `force-graph` (2D, d3-only, no globals) and `3d-force-graph`
 * (3D, proper three.js ESM) directly and drive them imperatively via useEffect.
 *
 * This avoids the "THREE is not defined" / "AFRAME is not defined" runtime errors
 * that the umbrella react-force-graph package causes in Turbopack.
 */
export function ProjectGraphCanvas({
  graphData,
  graphMode,
  onNodeClick,
  onBackgroundClick,
  onRegisterFitView,
}: ProjectGraphCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const graphInstanceRef = useRef<any>(null);
  const [dims, setDims] = useState({ width: 800, height: 600 });

  // Resolve CSS custom property colors at mount — canvas ctx cannot resolve CSS vars
  // ResizeObserver for responsive canvas
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const ro = new ResizeObserver(([entry]) => {
      const { width, height } = entry.contentRect;
      setDims({ width: Math.floor(width), height: Math.floor(height) });
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  // Keep stable refs to callbacks so useEffect doesn't re-run on every render
  const onNodeClickRef = useRef(onNodeClick);
  const onBackgroundClickRef = useRef(onBackgroundClick);
  const onRegisterFitViewRef = useRef(onRegisterFitView);
  onNodeClickRef.current = onNodeClick;
  onBackgroundClickRef.current = onBackgroundClick;
  onRegisterFitViewRef.current = onRegisterFitView;

  // (Re)mount the graph engine whenever graphMode changes
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    // Destroy previous instance
    if (graphInstanceRef.current?._destructor) {
      graphInstanceRef.current._destructor();
    }
    el.innerHTML = '';
    graphInstanceRef.current = null;

    let cancelled = false;

    const mount = async () => {
      if (graphMode === '2d') {
        const { default: ForceGraph2D } = await import('force-graph');
        if (cancelled || !containerRef.current) return;

        const fg = (ForceGraph2D as unknown as () => unknown)();
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        const g = (fg as any)(containerRef.current)
          .width(dims.width || 800)
          .height(Math.max(dims.height, 600))
          .graphData(graphData)
          .nodeId('id')
          .nodeVal('val')
          .nodeLabel('name')
          .nodeColor('color')
          .linkLabel('label')
          .linkDirectionalArrowLength(6)
          .linkDirectionalArrowRelPos(1)
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          .onNodeClick((node: any) => onNodeClickRef.current(node as GraphNode))
          .onBackgroundClick(() => onBackgroundClickRef.current())
          .onEngineStop(() => {
            if (!cancelled) g.zoomToFit(400);
          });

        graphInstanceRef.current = g;
        onRegisterFitViewRef.current(() => g.zoomToFit(400));
      } else {
        const { default: ForceGraph3D } = await import('3d-force-graph');
        if (cancelled || !containerRef.current) return;

        const fg = (ForceGraph3D as unknown as () => unknown)();
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        const g = (fg as any)(containerRef.current)
          .width(dims.width || 800)
          .height(Math.max(dims.height, 600))
          .graphData(graphData)
          .nodeId('id')
          .nodeVal('val')
          .nodeLabel('name')
          .nodeColor('color')
          .linkLabel('label')
          .linkDirectionalArrowLength(6)
          .linkDirectionalArrowRelPos(1)
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          .onNodeClick((node: any) => onNodeClickRef.current(node as GraphNode))
          .onBackgroundClick(() => onBackgroundClickRef.current())
          .onEngineStop(() => {
            if (!cancelled) g.zoomToFit(400);
          });

        graphInstanceRef.current = g;
        onRegisterFitViewRef.current(() => g.zoomToFit(400));
      }
    };

    void mount();

    return () => {
      cancelled = true;
      if (graphInstanceRef.current?._destructor) {
        graphInstanceRef.current._destructor();
      }
      if (containerRef.current) containerRef.current.innerHTML = '';
      graphInstanceRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [graphMode]);

  // Update graphData on the live instance without remounting
  useEffect(() => {
    if (graphInstanceRef.current) {
      graphInstanceRef.current.graphData(graphData);
    }
  }, [graphData]);

  // Update canvas dimensions on resize without remounting
  useEffect(() => {
    if (graphInstanceRef.current) {
      graphInstanceRef.current
        .width(dims.width || 800)
        .height(Math.max(dims.height, 600));
    }
  }, [dims]);

  return (
    <div
      ref={containerRef}
      style={{ width: '100%', minHeight: 600, height: '100%' }}
      aria-label="Force graph canvas"
    />
  );
}
