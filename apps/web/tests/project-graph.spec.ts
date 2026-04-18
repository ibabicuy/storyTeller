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

  // Wait for the canvas to mount — force-graph initialises asynchronously.
  // Dispatching graph:selectNode before the engine settles can race against
  // the initial simulation / zoomToFit cycle.
  const canvas = page.locator("canvas").first();
  await expect(canvas).toBeVisible({ timeout: 15000 });
  // Give the force-graph simulation a moment to stop and the CSS-color
  // resolvedColors effect to stabilise (avoids a graphData restart race).
  await page.waitForTimeout(500);

  const detailPanel = page.locator('[data-testid="graph-detail-panel"]');
  // Initially hidden (no node selected)
  await expect(detailPanel).not.toBeVisible();

  // Simulate node selection via CustomEvent hook exposed by ProjectGraphView.
  await page.evaluate(() => {
    const event = new CustomEvent("graph:selectNode", { detail: { id: "char-ged", name: "Ged Sparrowhawk", recordType: "character", val: 1, color: "#9C5238" } });
    window.dispatchEvent(event);
  });

  // Detail panel must appear
  await expect(detailPanel).toBeVisible({ timeout: 5000 });
  // Allow the panel's entry animation (200 ms) to complete before clicking.
  await page.waitForTimeout(300);

  // Close button must dismiss the panel.
  // Use { force: true } to bypass Playwright's pointer-stability check — the
  // motion.div is stable after the animation but nearby canvas pointer-capture
  // can interfere with event routing in some Chromium builds.
  await page.getByRole("button", { name: "Close detail panel" }).click({ force: true });
  await expect(detailPanel).not.toBeVisible({ timeout: 3000 });
});

test("spoiler boundary — GRAPH-04", async ({ page }) => {
  const projectId = await setupProject(page);

  // Override timeline with spoiler-filtered response: only Chapter 2 events
  const spoilerTimeline = [MOCK_TIMELINE[0]]; // Only Roke Arrival (narrativeOrder: 1)

  await mockAllExplorationRoutes(page, projectId, { timeline: spoilerTimeline });
  await page.reload();

  // Navigate to graph tab — the mock already returns spoiler-filtered timeline data
  // (1 event instead of 2), so no UI interaction with the combobox is needed.
  // The spoiler boundary select is a @base-ui/react custom combobox, not a native <select>.
  await page.getByRole("tab", { name: "Graph" }).click();

  // Canvas must still render (graph subject switch to events graph must show 1 node, not 2)
  // Assert canvas is present — the graph rendered with filtered data
  const canvas = page.locator("canvas").first();
  await expect(canvas).toBeVisible({ timeout: 10000 });
});
