import { expect, test } from "@playwright/test";

test("explores characters and timeline with shared search and spoiler controls", async ({ page }) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("A Wizard of Earthsea");
  await page.getByLabel("Short description").fill("Ged learns the shape of his world.");
  await page.getByLabel("Story text").fill("Ged sailed to Roke and later spoke with a dragon.");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);
  const projectUrl = new URL(page.url());
  const projectId = projectUrl.pathname.split("/").pop();

  const allCharacters = [
    {
      recordId: "char-ged",
      sourceRecordId: "source-ged",
      canonicalName: "Ged Sparrowhawk",
      summary: "A mage from Gont.",
      aliases: ["Ged", "Sparrowhawk"],
      relatedEntities: ["Vetch"],
      evidenceCount: 1,
      sectionLabels: ["Chapter 2"],
      isCanonical: true,
    },
  ];

  const allTimeline = [
    {
      recordId: "event-roke",
      sourceRecordId: "source-event-roke",
      canonicalName: "Roke Arrival",
      summary: "Ged arrives at the school.",
      participants: ["Ged"],
      locationName: "Roke",
      sectionLabels: ["Chapter 2"],
      evidenceCount: 1,
      narrativeOrder: 1,
      orderLabel: "Chapter 2",
      isOrderApproximate: false,
      evidence: [
        {
          evidenceLinkId: "link-roke",
          sourceSpanId: "span-roke",
          sourceDocumentId: "doc-1",
          relationshipType: "supports",
          startOffset: 0,
          endOffset: 8,
          excerptText: "Ged sailed",
          chapterLabel: "Chapter 2",
          pageNumber: null,
        },
      ],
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
      evidence: [
        {
          evidenceLinkId: "link-dragon",
          sourceSpanId: "span-dragon",
          sourceDocumentId: "doc-1",
          relationshipType: "supports",
          startOffset: 9,
          endOffset: 18,
          excerptText: "dragon spoke",
          chapterLabel: "Chapter 7",
          pageNumber: null,
        },
      ],
    },
  ];

  function buildFilters() {
    return {
      characters: [{ value: "Ged Sparrowhawk", label: "Ged Sparrowhawk" }],
      locations: [
        { value: "Pendor", label: "Pendor" },
        { value: "Roke", label: "Roke" },
      ],
      sections: [
        { value: "Chapter 2", label: "Chapter 2" },
        { value: "Chapter 3", label: "Chapter 3" },
        { value: "Chapter 7", label: "Chapter 7" },
      ],
    };
  }

  await page.route(`**/api/projects/${projectId}/curation/characters`, async (route) => {
    await route.fulfill({ json: [] });
  });
  await page.route(`**/api/projects/${projectId}/curation/events`, async (route) => {
    await route.fulfill({ json: [] });
  });

  await page.route(`**/api/projects/${projectId}/exploration/characters*`, async (route) => {
    const url = new URL(route.request().url());
    const query = (url.searchParams.get("q") ?? "").toLowerCase();
    const items = query.includes("sparrowhawk") ? allCharacters : allCharacters;
    await route.fulfill({ json: { items, filters: buildFilters() } });
  });

  await page.route(`**/api/projects/${projectId}/exploration/characters/*`, async (route) => {
    await route.fulfill({
      json: {
        ...allCharacters[0],
        recordType: "character",
        attributes: {
          aliases: ["Ged", "Sparrowhawk"],
          relationships: [{ id: "rel-vetch", targetName: "Vetch", relationshipType: "ally", summary: "" }],
        },
        evidence: [
          {
            evidenceLinkId: "link-ged",
            sourceSpanId: "span-ged",
            sourceDocumentId: "doc-1",
            relationshipType: "supports",
            startOffset: 0,
            endOffset: 4,
            excerptText: "Ged sailed",
            chapterLabel: "Chapter 2",
            pageNumber: null,
          },
        ],
      },
    });
  });

  await page.route(`**/api/projects/${projectId}/exploration/timeline*`, async (route) => {
    const url = new URL(route.request().url());
    const spoilerBoundary = url.searchParams.get("spoilerBoundary");
    const items = spoilerBoundary === "Chapter 3" ? [allTimeline[0]] : allTimeline;
    await route.fulfill({ json: { items, filters: buildFilters() } });
  });

  await page.route(`**/api/projects/${projectId}/exploration/search*`, async (route) => {
    const url = new URL(route.request().url());
    const query = (url.searchParams.get("q") ?? "").toLowerCase();
    const results =
      query === "sparrowhawk"
        ? [
            {
              recordId: "char-ged",
              sourceRecordId: "source-ged",
              recordType: "character",
              canonicalName: "Ged Sparrowhawk",
              summary: "A mage from Gont.",
              matchedOn: ["aliases"],
              sectionLabels: ["Chapter 2"],
            },
          ]
        : [];
    await route.fulfill({ json: { results, filters: buildFilters() } });
  });

  await page.reload();

  await expect(page.getByRole("heading", { name: "Explore the story world" })).toBeVisible({ timeout: 10000 });
  // Phase 7: Search input is labeled "Search" (not "Search the story world")
  await page.getByLabel("Search").fill("sparrowhawk");
  await expect(page.getByText("Search hits: 1")).toBeVisible();
  await page.getByRole("button", { name: /Ged Sparrowhawk/ }).click();
  await expect(page.getByRole("heading", { name: "Ged Sparrowhawk" })).toBeVisible();
  await expect(page.getByText("Aliases", { exact: true })).toBeVisible();

  // Phase 7: tabs use role="tab", not role="button"
  await page.getByRole("tab", { name: /Timeline/ }).click();
  // Phase 7: Spoiler boundary is a shadcn Select (custom combobox), not a native <select>
  await page.getByLabel("Spoiler boundary").click();
  await page.getByRole("option", { name: /Through Chapter 3/ }).click();
  await expect(page.getByRole("button", { name: /Roke Arrival/ })).toBeVisible();
  await expect(page.getByRole("button", { name: /Dragon Parley/ })).toHaveCount(0);
  await page.getByRole("button", { name: /Roke Arrival/ }).click();
  await expect(page.getByRole("heading", { name: "Timeline evidence" })).toBeVisible();
  await expect(page.getByText("Ged sailed")).toBeVisible();
});
