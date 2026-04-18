'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { ForceGraph2D, ForceGraph3D } from 'react-force-graph';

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

export function ProjectGraphCanvas({
  graphData,
  graphMode,
  onNodeClick,
  onBackgroundClick,
  onRegisterFitView,
}: ProjectGraphCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const graphRef = useRef<any>(null);
  const [dims, setDims] = useState({ width: 800, height: 600 });

  // Resolve CSS custom property colors at mount — canvas ctx cannot resolve CSS vars
  const [colors, setColors] = useState({
    primary: '#9C5238',
    secondary: '#d97706',
    muted: '#888888',
    foreground: '#1a1a1a',
  });

  useEffect(() => {
    const style = getComputedStyle(document.documentElement);
    setColors({
      primary: style.getPropertyValue('--primary').trim() || '#9C5238',
      secondary: style.getPropertyValue('--secondary').trim() || '#d97706',
      muted: style.getPropertyValue('--muted-foreground').trim() || '#888888',
      foreground: style.getPropertyValue('--foreground').trim() || '#1a1a1a',
    });
  }, []);

  // ResizeObserver for responsive canvas (react-force-graph requires integer px width/height)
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

  // Register fitView callback for parent button (avoids forwardRef + dynamic complexity)
  useEffect(() => {
    onRegisterFitView(() => {
      // eslint-disable-next-line @typescript-eslint/no-unsafe-call, @typescript-eslint/no-unsafe-member-access
      graphRef.current?.zoomToFit(400);
    });
  }, [onRegisterFitView]);

  // Custom node renderer: circle + label below (D-13, D-14, D-15)
  const nodeCanvasObject = useCallback(
    (node: object, ctx: CanvasRenderingContext2D, globalScale: number) => {
      const n = node as GraphNode;
      const radius = Math.max(4, Math.sqrt(n.val ?? 1) * 3);
      ctx.beginPath();
      ctx.arc(n.x!, n.y!, radius, 0, 2 * Math.PI, false);
      ctx.fillStyle = n.color;
      ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.3)';
      ctx.lineWidth = 1;
      ctx.stroke();
      const fontSize = Math.max(8, 12 / globalScale);
      ctx.font = `${fontSize}px Sans-Serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.fillStyle = colors.foreground;
      ctx.fillText(n.name ?? n.id, n.x!, n.y! + radius + 2);
    },
    [colors.foreground],
  );

  // Always-visible 2D edge labels at link midpoint (D-16 scoped to 2D)
  const linkCanvasObject = useCallback(
    (link: object, ctx: CanvasRenderingContext2D, globalScale: number) => {
      const l = link as GraphLink & { source: GraphNode; target: GraphNode };
      const src = l.source;
      const tgt = l.target;
      if (src.x == null || src.y == null || tgt.x == null || tgt.y == null) return;
      const midX = (src.x + tgt.x) / 2;
      const midY = (src.y + tgt.y) / 2;
      const fontSize = Math.max(6, 9 / globalScale);
      ctx.font = `${fontSize}px Sans-Serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = colors.muted;
      ctx.fillText(l.label ?? '', midX, midY);
    },
    [colors.muted],
  );

  const sharedProps = {
    ref: graphRef,
    graphData,
    width: dims.width,
    height: Math.max(dims.height, 600),
    nodeId: 'id' as const,
    nodeVal: 'val' as const,
    nodeLabel: 'name' as const,
    nodeColor: 'color' as const,
    linkLabel: 'label' as const,
    linkDirectionalArrowLength: 6,
    linkDirectionalArrowRelPos: 1,
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    onNodeClick: (node: any) => onNodeClick(node as GraphNode),
    onBackgroundClick,
    onEngineStop: () => {
      // eslint-disable-next-line @typescript-eslint/no-unsafe-call, @typescript-eslint/no-unsafe-member-access
      graphRef.current?.zoomToFit(400);
    },
  };

  return (
    <div ref={containerRef} style={{ width: '100%', minHeight: 600, height: '100%' }}>
      {graphMode === '2d' ? (
        <ForceGraph2D
          {...sharedProps}
          nodeCanvasObject={nodeCanvasObject}
          nodeCanvasObjectMode={() => 'replace'}
          linkCanvasObject={linkCanvasObject}
          linkCanvasObjectMode={() => 'after'}
        />
      ) : (
        <ForceGraph3D
          {...sharedProps}
        />
      )}
    </div>
  );
}
