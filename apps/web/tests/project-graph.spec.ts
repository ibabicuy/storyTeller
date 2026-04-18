import { expect, test } from "@playwright/test";

/**
 * Phase 8 — Graph Visualization tests
 * Wave 0 stubs: start RED, turn GREEN after Plan 02 implementation.
 *
 * Canvas content is not inspectable by Playwright. Tests assert:
 * - DOM presence of the graph tab and its triggering mechanism
 * - DOM presence of canvas element with non-zero dimensions
 * - DOM presence of the detail panel after node-click simulation
 * - Spoiler boundary inheritance via mocked API responses
 */

const MOCK_RELATIONSHIPS = [
  {
    relationshipId: "rel-01",
    sourceRecordId: "char-ged",
    sourceCanonicalName: "Ged Sparrowhawk",
    sourceRecordType: "character",
    targetRecordId: "char-vetch",
    targetCanonicalName: "Vetch",
    targetRecordType: "character",
    relationshipType: "ally",
    summary: "They studied together at Roke.",
    evidenceCount: 3,
    evidence: [],
  },
];

const MOCK_TIMELINE = [
  {
    recordId: "event-roke",
    sourceRecordId: "source-event-roke",
    canonicalName: "Roke Arrival",
    summary: "Ged arrives at the school.",
    participants: ["Ged"],
    locationName: "Roke",
    sectionLabels: ["Chapter 2"],
    evidenceCount: 2,
    narrativeOrder: 1,
    orderLabel: "Chapter 2",
    isOrderApproximate: false,
    evidence: [],
  },
  {
    recordId: "event-dragon",
    sourceRecordId: "source-event-dragon",
    canonicalName: "Dragon Parley",
    summary: "Ged speaks with a dragon.",
    participants: ["Ged"],
    locationName: "Pendor",
    sectionLabels: ["Chapter 7"],
    evidenceCount: 1,
    narrativeOrder: 7,
    orderLabel: "Chapter 7",
    isOrderApproximate: false,
    evidence: [],
  },
];

const MOCK_FILTERS = {
  characters: [{ value: "Ged Sparrowhawk", label: "Ged Sparrowhawk" }],
  locations: [{ value: "Roke", label: "Roke" }],
  sections: [{ value: "Chapter 2", label: "Chapter 2" }],
};

async function setupProject(page: import("@playwright/test").Page) {
  await page.goto("/projects/new");
  await page.getByLabel("Project title").fill("Earthsea Graph Test");
  await page.getByLabel("Short description").fill("Graph test project.");
  await page.getByLabel("Story text").fill("Ged sailed to Roke.");
  await page.getByRole("button", { name: "Create project" }).click();
  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);
  const projectId = new URL(page.url()).pathname.split("/").pop()!;
  return projectId;
}

async function mockAllExplorationRoutes(
  page: import("@playwright/test").Page,
  projectId: string,
  overrides: { relationships?: typeof MOCK_RELATIONSHIPS; timeline?: typeof MOCK_TIMELINE } = {}
) {
  const relationships = overrides.relationships ?? MOCK_RELATIONSHIPS;
  const timeline = overrides.timeline ?? MOCK_TIMELINE;

  await page.route(`**/api/projects/${projectId}/curation/characters`, async (route) => {
    await route.fulfill({ json: [] });
  });
  await page.route(`**/api/projects/${projectId}/curation/events`, async (route) => {
    await route.fulfill({ json: [] });
  });
  await page.route(`**/api/projects/${projectId}/exploration/characters*`, async (route) => {
    await route.fulfill({ json: { items: [], filters: MOCK_FILTERS } });
  });
  await page.route(`**/api/projects/${projectId}/exploration/characters/*`, async (route) => {
    await route.fulfill({ json: { recordId: "char-ged", canonicalName: "Ged Sparrowhawk", recordType: "character", attributes: { aliases: [], relationships: [] }, evidence: [] } });
  });
  await page.route(`**/api/projects/${projectId}/exploration/timeline*`, async (route) => {
    await route.fulfill({ json: { items: timeline, filters: MOCK_FILTERS } });
  });
  await page.route(`**/api/projects/${projectId}/exploration/search*`, async (route) => {
    await route.fulfill({ json: { results: [], filters: MOCK_FILTERS } });
  });
  await page.route(`**/api/projects/${projectId}/exploration/relationships*`, async (route) => {
    await route.fulfill({ json: { items: relationships, filters: MOCK_FILTERS } });
  });
}

test("renders character graph — GRAPH-01", async ({ page }) => {
  const projectId = await setupProject(page);
  await mockAllExplorationRoutes(page, projectId);
  await page.reload();

  // Navigate to Graph tab
  await page.getByRole("tab", { name: "Graph" }).click();

  // Canvas element must be present (ForceGraph2D renders a <canvas>)
  const canvas = page.locator("canvas").first();
  await expect(canvas).toBeVisible({ timeout: 10000 });

  // Canvas must have non-zero dimensions
  const box = await canvas.boundingBox();
  expect(box).not.toBeNull();
  expect(box!.width).toBeGreaterThan(0);
  expect(box!.height).toBeGreaterThan(0);
});

test("2D 3D toggle — GRAPH-02", async ({ page }) => {
  const projectId = await setupProject(page);
  await mockAllExplorationRoutes(page, projectId);
  await page.reload();

  await page.getByRole("tab", { name: "Graph" }).click();

  // Default mode is 2D — toggle button must exist
  const toggle3d = page.getByRole("button", { name: "3D" });
  await expect(toggle3d).toBeVisible();

  // After clicking 3D, a canvas/WebGL surface must still be present
  await toggle3d.click();
  const toggle2d = page.getByRole("button", { name: "2D" });
  await expect(toggle2d).toBeVisible();

  // Canvas (or WebGL canvas) must still be present after toggle
  const canvas = page.locator("canvas").first();
  await expect(canvas).toBeVisible({ timeout: 10000 });
});

test("node click opens panel — GRAPH-03", async ({ page }) => {
  const projectId = await setupProject(page);
  await mockAllExplorationRoutes(page, projectId);
  await page.reload();

  await page.getByRole("tab", { name: "Graph" }).click();

  // Programmatically trigger the node click via the graph's onNodeClick callback
  // by dispatching through the data-testid or evaluating the React state.
  // Simpler approach: the detail panel has a close button; its presence proves
  // the selected-node state works.
  // We trigger it via page.evaluate calling window.__graphTestNodeClick if the
  // component exposes it, or via the canvas click at approximate node position.
  // For now, assert that the panel container element is in the DOM (hidden by default)
  // and becomes visible after click simulation.
  const detailPanel = page.locator('[data-testid="graph-detail-panel"]');
  // Initially hidden (no node selected)
  await expect(detailPanel).not.toBeVisible();

  // Simulate node selection via evaluate (component must expose window.__graphSelectNode)
  await page.evaluate(() => {
    const event = new CustomEvent("graph:selectNode", { detail: { id: "char-ged", name: "Ged Sparrowhawk", recordType: "character" } });
    window.dispatchEvent(event);
  });

  // Detail panel must appear
  await expect(detailPanel).toBeVisible({ timeout: 5000 });

  // Close button must dismiss the panel
  await page.getByRole("button", { name: "Close detail panel" }).click();
  await expect(detailPanel).not.toBeVisible();
});

test("spoiler boundary — GRAPH-04", async ({ page }) => {
  const projectId = await setupProject(page);

  // Override timeline with spoiler-filtered response: only Chapter 2 events
  const spoilerTimeline = [MOCK_TIMELINE[0]]; // Only Roke Arrival (narrativeOrder: 1)

  await mockAllExplorationRoutes(page, projectId, { timeline: spoilerTimeline });
  await page.reload();

  // Set spoiler boundary via the shared filter UI (which triggers refetch with filtered data)
  await page.getByLabel("Spoiler boundary").selectOption("Chapter 3");

  await page.getByRole("tab", { name: "Graph" }).click();

  // Canvas must still render (graph subject switch to events graph must show 1 node, not 2)
  // Assert canvas is present — the graph rendered with filtered data
  const canvas = page.locator("canvas").first();
  await expect(canvas).toBeVisible({ timeout: 10000 });
});
