# Phase 8: Graph Visualization — Research

**Researched:** 2026-04-18
**Domain:** react-force-graph, Next.js App Router dynamic import, canvas responsiveness, data transform
**Confidence:** HIGH

## Summary

Phase 8 adds a new "Graph" tab to the existing `ProjectExplorationWorkspace` component, rendering character relationships and event timeline data as an interactive force-directed graph using the `react-force-graph` library. All decisions are locked in CONTEXT.md; research focuses on the exact API surface, SSR guard pattern, canvas responsiveness, data transform, and edge-label rendering.

The library (`react-force-graph` v1.48.2, published 2026-02-04) provides `ForceGraph2D` (HTML5 Canvas) and `ForceGraph3D` (three.js / WebGL) with identical `graphData`, event-handler, and accessor prop interfaces, making the 2D/3D toggle a conditional component swap with no data-layer changes. Its 3D mode bundles three.js r179+ internally via the `3d-force-graph` dependency — no separate three.js install needed, but the extra WebGL bundle (~1-2 MB) is loaded only when the `ForceGraph3D` variant is mounted.

The critical integration constraint is SSR: both components access `window`, `canvas`, and WebGL APIs that do not exist on the server. In Next.js App Router the correct guard is `dynamic(() => import('./ProjectGraphCanvas'), { ssr: false })` called at the **top level** of the client file. This must be declared inside a `'use client'` file — Next.js 16 docs explicitly state that `ssr: false` is not allowed in Server Components.

**Primary recommendation:** Create a thin `ProjectGraphCanvas` client component that owns the `ForceGraph2D`/`ForceGraph3D` render and the `ResizeObserver` measurement loop; import it into `ProjectGraphView` with `dynamic(..., { ssr: false })`. The parent `ProjectGraphView` owns the 2D/3D toggle, subject sub-toggle (character vs. event), selected-node state, and data-transform logic, and inserts into the workspace's `TabsContent value="graph"` slot.

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** A new 4th tab "Graph" is added: Characters / Timeline / Relationships / **Graph**
- **D-02:** Existing Characters, Timeline, and Relationships tabs remain exactly as-is
- **D-03:** The Graph tab contains both character relationship graph and event timeline graph, with a sub-toggle to switch between them
- **D-04:** The Graph tab header has a 2D ↔ 3D toggle button (default: 2D)
- **D-05:** The same 2D/3D state applies to whichever graph subject is active
- **D-06:** Toggle persists within the tab session; does not reset on subject switch
- **D-07:** Clicking a node opens the entity detail panel beside the canvas — canvas shrinks to ~60% width, detail panel occupies ~40% on the right
- **D-08:** Detail panel re-uses `ProjectCharacterDetail` for character nodes; a lightweight event summary card for event nodes (no full detail component exists yet for events)
- **D-09:** Closing the detail panel (via X or clicking empty canvas) returns to full-width graph
- **D-10:** Event nodes connected by chronological order — directed edge from event N to event N+1 based on timeline position
- **D-11:** No cross-event edges for shared characters in timeline graph
- **D-12:** Edge direction indicated by arrow on target side; left-to-right or top-to-bottom flow preferred
- **D-13:** Each node is a colored circle with canonical name as text label below/beside it
- **D-14:** Node size is proportional to evidence count (min size so labels remain readable)
- **D-15:** Character nodes: primary color. Event nodes: secondary color. Consistent with existing badge colors.
- **D-16:** Edge labels show `relationshipType` — always visible (not just on hover) at smaller font size
- **D-17:** Use `react-force-graph` npm package — provides both `ForceGraph2D` and `ForceGraph3D` with identical data format
- **D-18:** No other graph/canvas library needed
- **D-19:** Character graph data from existing `/exploration/relationships` API response
- **D-20:** Event graph data from existing `/exploration/timeline` API response
- **D-21:** No new API endpoints required
- **D-22:** Spoiler boundary and search/filter state is already applied server-side — graph renders whatever is in existing state
- **D-23:** Canvas supports pan and zoom natively (react-force-graph provides this)
- **D-24:** Canvas has a fixed minimum height of 600px; expands to fill available vertical space
- **D-25:** A "fit to view" button resets zoom/pan to show all nodes

### Claude's Discretion
- Force simulation parameters (link strength, charge, collision radius)
- Exact color hex values (must match existing Tailwind token palette)
- Animation duration for detail panel slide-in
- Empty state when no relationships exist
- Loading skeleton for graph initialization

### Deferred Ideas (OUT OF SCOPE)
- Cross-event edges based on shared characters
- Full-screen / maximized graph mode
- Node search / highlight within the graph canvas
- Graph export (PNG/SVG)
- Cluster grouping by character role or event type
</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| GRAPH-01 | User can view character relationships as an interactive 2D force-directed graph within the project exploration workspace | ForceGraph2D component with `graphData` built from `ExplorationRelationshipListResponse` |
| GRAPH-02 | User can switch between 2D and 3D graph modes for both graphs | ForceGraph2D / ForceGraph3D swap on toggle; identical `graphData` prop format — no data change needed |
| GRAPH-03 | Clicking a node opens the entity detail panel without leaving the graph view | `onNodeClick` callback → sets `selectedNode` state → renders side panel in a CSS grid beside canvas |
| GRAPH-04 | The graph respects shared search, filter, and spoiler-boundary state | State already applied by server; graph reads from `relationshipList` / `timeline` state passed into workspace — no extra work needed |
</phase_requirements>

---

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| react-force-graph | 1.48.2 | ForceGraph2D and ForceGraph3D components | Single package, identical API for both modes; D-17 locked decision |
| next/dynamic | (built-in, Next.js 16.1.0) | Client-only import guard (ssr: false) | Required for canvas/WebGL in App Router SSR |

### Supporting (already installed)
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| motion/react | ^12.38.0 | Panel slide-in animation, tab crossfade | All animated transitions in the graph tab |
| lucide-react | ^1.8.0 | Graph icon for 4th tab trigger | Tab trigger icon |
| shadcn Tabs | (shadcn ^4.2.0) | Tab shell (controlled mode) | Extending existing 3-tab to 4-tab |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| react-force-graph | @react-sigma/core + graphology | More flexible/declarative, but locked-out by D-17 |
| react-force-graph | vis-network / cytoscape | Larger bundles, not decided — locked-out |
| ResizeObserver (raw) | react-resize-detector | Extra dep; raw ResizeObserver has full browser support |

**Installation:**
```bash
npm install react-force-graph
```

**Version verification:** [VERIFIED: npm registry] `react-force-graph` latest is `1.48.2`, published 2026-02-04. Three.js dependency is handled transitively via `3d-force-graph@1.80.0` which declares `three >=0.179 <1`; current three.js on npm is `0.184.0` (published 2026-04-16). No separate `three` install required.

---

## Architecture Patterns

### Recommended Component Structure
```
src/components/project/
├── project-exploration-workspace.tsx   # MODIFIED: add "graph" to ExplorationView union + 4th TabsTrigger/TabsContent
├── project-graph-view.tsx              # NEW: owns toggle state, subject, selectedNode, layout grid
└── project-graph-canvas.tsx            # NEW: imported with dynamic({ ssr: false }); owns ForceGraph2D/3D + ResizeObserver
```

### Pattern 1: SSR Guard via next/dynamic inside a "use client" file
**What:** react-force-graph uses `window`/`canvas`/`WebGL` on module load. Must not execute on the server.
**When to use:** Any component that imports ForceGraph2D or ForceGraph3D.
**Example:**
```typescript
// project-graph-view.tsx — "use client" file
// Source: https://nextjs.org/docs/app/guides/lazy-loading [VERIFIED: Next.js 16 official docs]
import dynamic from 'next/dynamic';

const ProjectGraphCanvas = dynamic(
  () => import('./project-graph-canvas').then((m) => m.ProjectGraphCanvas),
  {
    ssr: false,
    loading: () => <div className="min-h-[600px] animate-pulse bg-muted rounded-[var(--radius)]" />,
  }
);
```

**Critical notes from official docs:**
- `ssr: false` is only valid inside `'use client'` files. Next.js 16 docs: "You will see an error if you try to use it in Server Components." [VERIFIED: Next.js 16 lazy-loading docs]
- `dynamic()` must be called at **top level of the module**, not inside a render function. [VERIFIED: Next.js 16 lazy-loading docs]
- Named exports need `.then((m) => m.ExportName)` chaining on the import Promise. [VERIFIED: Next.js 16 lazy-loading docs]

### Pattern 2: Canvas Responsiveness via ResizeObserver + useRef
**What:** ForceGraph2D/3D accept explicit pixel `width` and `height` props (default: `window.innerWidth`/`window.innerHeight`). Must measure the container and feed pixel dimensions.
**When to use:** Every render of ProjectGraphCanvas.

```typescript
// project-graph-canvas.tsx
// Source: Pattern from vasturiano/react-force-graph issue #233 + standard ResizeObserver [MEDIUM confidence]
import { useEffect, useRef, useState } from 'react';

export function ProjectGraphCanvas({ ... }) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [dims, setDims] = useState({ width: 800, height: 600 });

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const ro = new ResizeObserver(([entry]) => {
      const { width, height } = entry.contentRect;
      setDims({ width, height });
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  return (
    <div ref={containerRef} style={{ width: '100%', minHeight: 600, height: '100%' }}>
      <ForceGraph2D width={dims.width} height={dims.height} ... />
    </div>
  );
}
```

**Note:** ResizeObserver is available in all modern browsers and does not require a polyfill for this project's target. [ASSUMED — no explicit browser support table in project]

### Pattern 3: 2D/3D Toggle via Conditional Component
**What:** Both components share an identical prop interface. Toggle is a simple conditional.
**When to use:** When `graphMode` state changes between "2d" and "3d".

```typescript
// Source: react-force-graph README [VERIFIED: github.com/vasturiano/react-force-graph]
const Graph = graphMode === '3d' ? ForceGraph3D : ForceGraph2D;

return (
  <Graph
    graphData={graphData}
    width={dims.width}
    height={dims.height}
    nodeId="id"
    nodeVal="val"
    nodeLabel="name"
    nodeColor="color"
    nodeCanvasObject={graphMode === '2d' ? nodeCanvasObject : undefined}
    linkLabel="label"
    linkColor="linkColor"
    linkDirectionalArrowLength={6}
    linkDirectionalArrowRelPos={1}
    onNodeClick={handleNodeClick}
    onBackgroundClick={handleBackgroundClick}
    ref={graphRef}
  />
);
```

### Pattern 4: Custom Node Rendering (2D) — Circle + Label
**What:** `nodeCanvasObject` callback overrides default circle rendering; used for circle + text label below.
**When to use:** ForceGraph2D only. ForceGraph3D uses `nodeThreeObject` for 3D meshes (or defaults are acceptable).

```typescript
// Source: react-force-graph example/text-nodes/index-2d.html [VERIFIED: github.com/vasturiano/react-force-graph]
const nodeCanvasObject = (node: GraphNode, ctx: CanvasRenderingContext2D, globalScale: number) => {
  const radius = Math.max(4, Math.sqrt(node.val ?? 1) * 3);
  // Draw circle
  ctx.beginPath();
  ctx.arc(node.x!, node.y!, radius, 0, 2 * Math.PI, false);
  ctx.fillStyle = node.color ?? '#9C5238';
  ctx.fill();

  // Draw label below circle
  const fontSize = Math.max(8, 12 / globalScale);
  ctx.font = `${fontSize}px Sans-Serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  ctx.fillStyle = 'var(--foreground)'; // Note: CSS vars don't work in canvas ctx — resolve to hex at build time
  ctx.fillText(node.name ?? node.id, node.x!, node.y! + radius + 2);
};
```

**Pitfall:** Canvas `CanvasRenderingContext2D.fillStyle` does NOT resolve CSS custom properties (`var(--primary)`). Colors must be passed as resolved hex/rgb strings computed from `getComputedStyle(document.documentElement)` or hardcoded from the design token values. [VERIFIED: Canvas API specification — CSS vars are not resolved by canvas context]

### Pattern 5: Fit-to-View Imperative Method
**What:** react-force-graph components expose an imperative `zoomToFit` method via ref.
**When to use:** The "fit to view" button (D-25) and on initial data load.

```typescript
// Source: react-force-graph README [VERIFIED: github.com/vasturiano/react-force-graph]
import type { ForceGraphMethods } from 'react-force-graph';
import { useRef } from 'react';

const graphRef = useRef<ForceGraphMethods>();

// On button click:
graphRef.current?.zoomToFit(400); // 400ms transition
```

**Note on ref + dynamic import:** When using `dynamic({ ssr: false })`, refs forwarded through the dynamic wrapper require `React.forwardRef` on the inner component, or the graph ref is held inside the canvas component with a callback prop for imperative calls. Simpler approach: keep `graphRef` inside `ProjectGraphCanvas` and expose a `onFitView` prop that the parent calls via an exposed event bus or a wrapper ref pattern. [MEDIUM confidence — pattern inferred from Next.js dynamic + forwardRef behavior]

### Pattern 6: Edge Labels (linkLabel)
**What:** `linkLabel` prop sets the label shown on hover in 2D; for always-visible labels in 2D, `linkCanvasObjectMode` and a custom `linkCanvasObject` callback are needed. In 3D, `linkLabel` shows on hover by default.
**When to use:** D-16 requires always-visible edge labels in 2D at small font size.

```typescript
// Always-visible 2D edge labels require linkCanvasObject
// Source: react-force-graph README + force-graph README [MEDIUM confidence — inferred from canvas API]
linkCanvasObjectMode={() => 'after'}
linkCanvasObject={(link, ctx, globalScale) => {
  if (!link.source || !link.target) return;
  const src = link.source as GraphNode;
  const tgt = link.target as GraphNode;
  const midX = (src.x! + tgt.x!) / 2;
  const midY = (src.y! + tgt.y!) / 2;
  const fontSize = Math.max(6, 9 / globalScale);
  ctx.font = `${fontSize}px Sans-Serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#888'; // muted hex — resolve from CSS var
  ctx.fillText(link.label ?? '', midX, midY);
}}
```

**3D note:** In ForceGraph3D, `linkLabel` (hover-only) is the native API. Always-visible 3D edge labels require `linkThreeObjectExtend` + a THREE.Sprite with a canvas texture. This is significantly more complex. Consider whether always-visible labels are required in 3D mode or if hover is acceptable — D-16 says "always visible" but does not explicitly scope to 2D. [ASSUMED — planner should confirm whether always-visible labels are required in 3D mode]

### Anti-Patterns to Avoid
- **Importing react-force-graph at module top-level in a Server Component:** Causes `window is not defined` build errors. Always import inside `dynamic()`.
- **Passing CSS custom properties to canvas context fillStyle:** Canvas API does not resolve `var(--primary)`. Read resolved color values at runtime using `getComputedStyle`.
- **Setting `width="100%"` on ForceGraph:** The prop expects a number (pixels), not a string percentage. Use `ResizeObserver` to measure the container.
- **Calling `zoomToFit` before the simulation has settled:** Call it after a `setTimeout` (e.g., 500ms) on first load, or in the `onEngineStop` callback. [MEDIUM confidence — common pattern in react-force-graph examples]
- **Mounting ForceGraph3D and ForceGraph2D simultaneously:** Only mount one at a time; both create canvas/WebGL contexts and compete for GPU resources.

---

## Data Transform

### Character Relationship Graph — ExplorationRelationshipListResponse → GraphData

```typescript
// Source: ExplorationRelationshipItem shape from apps/web/src/lib/api/contracts.ts [VERIFIED: codebase]
// react-force-graph node/link format [VERIFIED: react-force-graph README]

interface GraphNode {
  id: string;
  name: string;
  val: number;       // maps to evidenceCount → drives node size
  color: string;     // hex string resolved from CSS token
  recordType: 'character' | 'event';
}

interface GraphLink {
  source: string;   // node id
  target: string;   // node id
  label: string;    // relationshipType
  linkColor?: string;
}

function buildCharacterGraphData(
  items: ExplorationRelationshipItem[],
  characterNodeColor: string,  // resolved hex for --primary
): { nodes: GraphNode[]; links: GraphLink[] } {
  const nodeMap = new Map<string, GraphNode>();

  for (const rel of items) {
    if (!nodeMap.has(rel.sourceRecordId)) {
      nodeMap.set(rel.sourceRecordId, {
        id: rel.sourceRecordId,
        name: rel.sourceCanonicalName,
        val: rel.evidenceCount,
        color: characterNodeColor,
        recordType: rel.sourceRecordType,
      });
    }
    if (!nodeMap.has(rel.targetRecordId)) {
      nodeMap.set(rel.targetRecordId, {
        id: rel.targetRecordId,
        name: rel.targetCanonicalName,
        val: rel.evidenceCount,
        color: characterNodeColor,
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
```

**Key fields from contract:** `sourceRecordId`, `sourceCanonicalName`, `targetRecordId`, `targetCanonicalName`, `relationshipType`, `evidenceCount`. [VERIFIED: contracts.ts]

### Event Timeline Graph — ExplorationTimelineResponse → GraphData

```typescript
// Source: ExplorationTimelineItemResponse shape from contracts.ts [VERIFIED: codebase]
// D-10: chronological directed edge from event N to event N+1 (sort by narrativeOrder)

function buildTimelineGraphData(
  items: ExplorationTimelineItemResponse[],
  eventNodeColor: string,  // resolved hex for --secondary or amber
): { nodes: GraphNode[]; links: GraphLink[] } {
  const sorted = [...items].sort((a, b) => (a.narrativeOrder ?? 0) - (b.narrativeOrder ?? 0));

  const nodes: GraphNode[] = sorted.map((item) => ({
    id: item.recordId,
    name: item.canonicalName,
    val: item.evidenceCount,
    color: eventNodeColor,
    recordType: 'event',
  }));

  const links: GraphLink[] = sorted.slice(0, -1).map((item, i) => ({
    source: item.recordId,
    target: sorted[i + 1].recordId,
    label: item.orderLabel ?? '',
  }));

  return { nodes, links };
}
```

**Note on `narrativeOrder`:** Field is `number | null`. Items with `null` order should sort last (or be grouped). [VERIFIED: contracts.ts]

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Force-directed layout | Custom D3 force simulation wiring | react-force-graph (wraps d3-force-3d) | Physics, collision, tick loop already handled |
| Pan/zoom | Custom pointer event handlers on canvas | react-force-graph native pan/zoom | Multi-touch, momentum, bounds already handled |
| 3D WebGL rendering | THREE.js scene setup from scratch | ForceGraph3D (wraps 3d-force-graph) | Camera, renderer, lighting, object pool already managed |
| SSR exclusion | Custom window-check guards | `next/dynamic({ ssr: false })` | Idiomatic Next.js pattern, handles HMR correctly |
| Canvas resize | Manual `window.resize` listener | `ResizeObserver` + ref | ResizeObserver tracks element size changes without window coupling |

**Key insight:** The hardest parts of graph visualization (force physics, zoom/pan, WebGL context lifecycle) are all owned by react-force-graph. The implementation work is data transform, color resolution, and layout wiring.

---

## Common Pitfalls

### Pitfall 1: CSS Custom Property Colors in Canvas
**What goes wrong:** Node color set to `var(--primary)` renders as black or transparent in the canvas.
**Why it happens:** `CanvasRenderingContext2D.fillStyle` does not trigger CSS variable resolution — it only accepts concrete color strings (hex, rgb, named colors).
**How to avoid:** Read resolved values once at component mount using `getComputedStyle(document.documentElement).getPropertyValue('--primary').trim()` and pass as hex string props.
**Warning signs:** Nodes render black or invisible.

### Pitfall 2: react-force-graph SSR Build Failure
**What goes wrong:** `ReferenceError: window is not defined` or `document is not defined` at Next.js build time.
**Why it happens:** react-force-graph accesses browser globals on module import, not just on mount.
**How to avoid:** Import ONLY inside a `dynamic(() => import(...), { ssr: false })` call at the top level of a `'use client'` file. Never statically import from a page or layout file.
**Warning signs:** Build output shows ReferenceError; component works in dev but fails in `next build`.

### Pitfall 3: Stale graphData Reference Causing Infinite Simulation Restarts
**What goes wrong:** The force simulation restarts on every render because `graphData` is a new object reference each time.
**Why it happens:** `{ nodes: [...], links: [...] }` created inline in JSX is a new object reference on every render, triggering react-force-graph's effect that re-initializes the simulation.
**How to avoid:** Memoize the graphData with `useMemo` keyed on the upstream list data. The transform function (`buildCharacterGraphData`) should only recompute when `relationshipList.items` changes.
**Warning signs:** Graph flickers or resets layout on every keystroke (because filter state change re-renders the workspace).

### Pitfall 4: zoomToFit Called Before Simulation Settles
**What goes wrong:** `zoomToFit` called immediately after data load shows a collapsed or partial graph.
**Why it happens:** The force simulation takes several hundred milliseconds to spread nodes.
**How to avoid:** Call `zoomToFit` inside the `onEngineStop` callback (fires when simulation velocity drops below threshold) or after a fixed delay (e.g., 600ms).
**Warning signs:** "Fit to view" button shows nodes clustered at center.

### Pitfall 5: forwardRef Required for Imperative graphRef Through dynamic()
**What goes wrong:** `graphRef.current` is null even though the graph is visibly rendered.
**Why it happens:** `next/dynamic` wraps the component and does not automatically forward refs.
**How to avoid:** Either (a) use `React.forwardRef` on `ProjectGraphCanvas` and pass the ref through the dynamic wrapper, or (b) keep `graphRef` inside `ProjectGraphCanvas` and expose a `fitView()` callback via a parent-provided `onRegisterFitView` prop.
**Warning signs:** `graphRef.current?.zoomToFit()` silently does nothing.

### Pitfall 6: Performance with Large Graphs (100+ nodes)
**What goes wrong:** Animation frame rate drops significantly.
**Why it happens:** `nodeCanvasObject` is called per node per frame. Complex drawing logic or label measurement (`ctx.measureText`) on every frame is expensive.
**How to avoid:** Cache label measurements in a `Map` keyed by node ID outside the callback. Disable particle link animations (`linkDirectionalParticles={0}`) unless explicitly needed.
**Warning signs:** Frame rate visibly drops when moving the graph.

---

## Code Examples

### Full Component Skeleton: ProjectGraphCanvas
```typescript
// Source: react-force-graph README + official Next.js lazy-loading docs [VERIFIED]
'use client';

import { useEffect, useRef, useState } from 'react';
import { ForceGraph2D, ForceGraph3D } from 'react-force-graph';

interface ProjectGraphCanvasProps {
  graphData: { nodes: GraphNode[]; links: GraphLink[] };
  graphMode: '2d' | '3d';
  onNodeClick: (node: GraphNode) => void;
  onBackgroundClick: () => void;
  onRegisterFitView?: (fn: () => void) => void;
}

export function ProjectGraphCanvas({
  graphData,
  graphMode,
  onNodeClick,
  onBackgroundClick,
  onRegisterFitView,
}: ProjectGraphCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const graphRef = useRef<any>(null);
  const [dims, setDims] = useState({ width: 800, height: 600 });

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const ro = new ResizeObserver(([entry]) => {
      setDims({ width: entry.contentRect.width, height: entry.contentRect.height });
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  useEffect(() => {
    onRegisterFitView?.(() => graphRef.current?.zoomToFit(400));
  }, [onRegisterFitView]);

  const GraphComponent = graphMode === '3d' ? ForceGraph3D : ForceGraph2D;

  return (
    <div ref={containerRef} style={{ width: '100%', minHeight: 600, height: '100%' }}>
      <GraphComponent
        ref={graphRef}
        graphData={graphData}
        width={dims.width}
        height={dims.height}
        nodeId="id"
        nodeVal="val"
        nodeLabel="name"
        nodeColor="color"
        linkLabel="label"
        linkDirectionalArrowLength={6}
        linkDirectionalArrowRelPos={1}
        onNodeClick={(node) => onNodeClick(node as GraphNode)}
        onBackgroundClick={onBackgroundClick}
        onEngineStop={() => graphRef.current?.zoomToFit(400)}
      />
    </div>
  );
}
```

### Workspace Integration — Extending ExplorationView
```typescript
// project-exploration-workspace.tsx — modified sections [VERIFIED: existing codebase]

// 1. Extend the union type
type ExplorationView = "characters" | "timeline" | "relationships" | "graph";

// 2. Add to TabsList (grid-cols-3 → grid-cols-4)
<TabsList className="grid grid-cols-4 w-full h-12 p-1 shadow-[var(--shadow-ambient)]">
  {/* ... existing triggers ... */}
  <TabsTrigger value="graph">
    <Share2 className="mr-2 h-4 w-4" />
    Graph
  </TabsTrigger>
</TabsList>

// 3. Add TabsContent
<TabsContent value="graph">
  <ProjectGraphView
    relationshipList={relationshipList}
    timeline={timeline}
  />
</TabsContent>

// 4. handleViewChange: reset drawer on navigating to graph
if (nextView === "graph") {
  setDrawerEvidence([]);
  setDrawerTitle("Graph");
  setDrawerEmptyMessage("");
}
```

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| vis.js / sigma.js | react-force-graph (vasturiano) | ~2019+ | Declarative React API, identical 2D/3D interface |
| Three.js r0-r128 manual | three >=0.179 (r179+) | r179 (2024) | No polyfills needed; react-force-graph pins the version range |
| `window.resize` listener | `ResizeObserver` | Chrome 64 / FF 69 (2018) | Element-level resize, no global event flooding |
| Pages Router `getServerSideProps` + dynamic | App Router `'use client'` + `dynamic({ ssr: false })` | Next.js 13+ | `ssr: false` constraint moved to Client Components only |

**Deprecated/outdated:**
- `react-graph-vis`: Last meaningful update 2021; not maintained — do not use.
- `d3-force` raw: Lower-level; react-force-graph already wraps it — no reason to use directly for this use case.

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | ResizeObserver does not require a polyfill for this project's target browsers | Architecture Patterns — Pattern 2 | If IE11 or very old Safari must be supported, need polyfill; low risk for a modern SaaS |
| A2 | Always-visible 3D edge labels require THREE.Sprite — significantly more complex than 2D | Architecture Patterns — Pattern 6 | If 3D edge labels are in scope, plan must add a spike task for THREE.Sprite canvas texture approach |
| A3 | `onEngineStop` fires reliably after initial layout and can be used for auto-zoomToFit | Common Pitfalls — Pitfall 4 | If simulation never settles (continuous reheat), auto-fit never triggers; fallback: setTimeout(600) |
| A4 | CSS custom property hex values (--primary: #9C5238) remain stable across themes during the graph tab session | Code Examples | If user switches theme mid-session, resolved node colors become stale; low risk for v1 |

---

## Open Questions

1. **Always-visible 3D edge labels (D-16 in 3D mode)**
   - What we know: D-16 says edge labels "always visible (not just on hover)"; D-02 says 3D mode is in scope.
   - What's unclear: In ForceGraph3D, always-visible labels require `linkThreeObjectExtend` with THREE.Sprite — significant extra work vs. the 2D `linkCanvasObject` approach.
   - Recommendation: Planner should create a sub-task to verify whether hover-only labels are acceptable in 3D mode, or scope always-visible to 2D only.

2. **Event detail card for graph node click (D-08)**
   - What we know: `ProjectCharacterDetail` is reused for character nodes. No equivalent component exists for event nodes in graph context.
   - What's unclear: Scope and design of the event summary card — what fields to show, whether it should match the Timeline tab's event card.
   - Recommendation: Plan a lightweight `ProjectGraphEventCard` component: `canonicalName`, `summary`, `participants[]`, `locationName`, `orderLabel`, `evidenceCount`. Simple read-only card, no drawer integration needed in Phase 8.

3. **`narrativeOrder: null` handling in timeline graph**
   - What we know: `ExplorationTimelineItemResponse.narrativeOrder` can be `null`.
   - What's unclear: Should null-order events be excluded from the timeline graph or appended at the end?
   - Recommendation: Sort null-order events after numbered events (treat `null` as `Infinity`); include them in the graph.

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| react-force-graph | GRAPH-01, GRAPH-02 | ✗ (not yet installed) | — | Install: `npm install react-force-graph` |
| ResizeObserver (browser API) | Canvas responsiveness | ✓ (Chromium via Playwright) | Built-in | — |
| Node.js / npm | Package install | ✓ | (runtime) | — |

**Missing dependencies with no fallback:**
- `react-force-graph` — not in `apps/web/package.json`. Must be installed before implementation.

**Missing dependencies with fallback:**
- None.

---

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | Playwright 1.56.1 |
| Config file | `apps/web/playwright.config.ts` |
| Quick run command | `npx playwright test tests/project-graph.spec.ts --project=chromium` |
| Full suite command | `npx playwright test --project=chromium` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| GRAPH-01 | Graph tab renders; character nodes appear in canvas area | e2e (smoke) | `npx playwright test tests/project-graph.spec.ts -k "renders character graph"` | ❌ Wave 0 |
| GRAPH-02 | 2D/3D toggle button switches graph mode | e2e | `npx playwright test tests/project-graph.spec.ts -k "2D 3D toggle"` | ❌ Wave 0 |
| GRAPH-03 | Clicking a node opens detail panel beside canvas | e2e | `npx playwright test tests/project-graph.spec.ts -k "node click opens panel"` | ❌ Wave 0 |
| GRAPH-04 | Graph tab inherits spoiler boundary from workspace filter | e2e | `npx playwright test tests/project-graph.spec.ts -k "spoiler boundary"` | ❌ Wave 0 |

**Note on canvas testing with Playwright:** ForceGraph2D renders into an HTML5 `<canvas>` element. Playwright cannot inspect canvas pixel content directly. Tests must verify that:
- The canvas DOM element is present and has non-zero dimensions.
- The detail panel appears in the DOM after a simulated node click (via `page.evaluate` to trigger a programmatic node click or by testing the panel's visibility after a mock API response places one node under the cursor).
- Alternatively, tests can be limited to structural assertions (tab exists, panel shows on view change) and rely on visual snapshot tests for graph appearance.

### Sampling Rate
- **Per task commit:** `npx playwright test tests/project-graph.spec.ts --project=chromium`
- **Per wave merge:** `npx playwright test --project=chromium`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `apps/web/tests/project-graph.spec.ts` — covers GRAPH-01, GRAPH-02, GRAPH-03, GRAPH-04
- [ ] Test helper: mock API responses for exploration relationships + timeline (reuse pattern from `project-exploration.spec.ts`)

---

## Security Domain

This phase is a pure client-side rendering feature: no new API endpoints, no user data writes, no authentication changes. The applicable ASVS categories are minimal:

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | — |
| V3 Session Management | no | — |
| V4 Access Control | no | — |
| V5 Input Validation | partial | Graph data comes from trusted existing API state already validated by the backend; no user-supplied graph input |
| V6 Cryptography | no | — |

No novel security surface is introduced in this phase.

---

## Sources

### Primary (HIGH confidence)
- `github.com/vasturiano/react-force-graph` README — component API, graphData format, nodeCanvasObject, onNodeClick, zoomToFit, linkDirectionalArrowLength [VERIFIED: WebFetch]
- `github.com/vasturiano/react-force-graph/blob/master/example/text-nodes/index-2d.html` — nodeCanvasObject circle+label pattern [VERIFIED: WebFetch]
- `nextjs.org/docs/app/guides/lazy-loading` (version 16.2.4, updated 2026-04-15) — `dynamic({ ssr: false })` pattern, Client Component constraint, top-level requirement [VERIFIED: WebFetch]
- `apps/web/src/lib/api/contracts.ts` — ExplorationRelationshipItem and ExplorationTimelineItemResponse field names [VERIFIED: codebase Read]
- `apps/web/src/components/project/project-exploration-workspace.tsx` — existing tab pattern, ExplorationView union, state management [VERIFIED: codebase Read]
- npm registry — react-force-graph 1.48.2 (published 2026-02-04), three 0.184.0 (published 2026-04-16) [VERIFIED: npm view]

### Secondary (MEDIUM confidence)
- ResizeObserver + useRef responsive canvas pattern — GitHub issue #233 vasturiano/react-force-graph + standard web API [MEDIUM: issue confirms need, pattern from standard API docs]
- 3D always-visible edge labels requiring THREE.Sprite — inferred from ForceGraph3D `linkThreeObjectExtend` API and THREE.js Sprite pattern [MEDIUM: not directly confirmed in a code example]
- `onEngineStop` for auto-zoomToFit — common community pattern [MEDIUM: not in official README but widely used]

### Tertiary (LOW confidence)
- None.

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — npm registry verified, official docs confirmed
- Architecture: HIGH for SSR guard and data transform; MEDIUM for 3D label complexity
- Pitfalls: HIGH for CSS vars in canvas and SSR (verified); MEDIUM for simulation/ref patterns (community patterns)

**Research date:** 2026-04-18
**Valid until:** 2026-05-18 (react-force-graph is stable; Next.js App Router dynamic API is stable)
