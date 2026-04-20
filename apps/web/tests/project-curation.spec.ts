import { expect, test } from "@playwright/test";

test("edits a character and confirms a destructive merge flow from the curation workspace", async ({
  page,
}) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("The Tombs of Atuan");
  await page.getByLabel("Short description").fill("Tenar's enclosed world begins to crack open.");
  await page.getByLabel("Story text").fill("There was no light in the world but the yellow light of the lamp.");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);
  const projectUrl = new URL(page.url());
  const projectId = projectUrl.pathname.split("/").pop();

  let characterDetail: {
    recordId: string;
    sourceRecordId: string;
    recordType: string;
    canonicalName: string;
    summary: string;
    attributes: Record<string, unknown>;
    evidenceCount: number;
    isCanonical: boolean;
    status: string;
    mergedIntoId: string | null;
    evidence: Array<{
      evidenceLinkId: string;
      sourceSpanId: string;
      sourceDocumentId: string;
      relationshipType: string;
      startOffset: number;
      endOffset: number;
      excerptText: string;
      chapterLabel: string | null;
      pageNumber: number | null;
    }>;
  } = {
    recordId: "curated-tenar",
    sourceRecordId: "source-tenar",
    recordType: "character",
    canonicalName: "Tenar",
    summary: "Priestess of the Tombs.",
    attributes: {
      aliases: ["Arha"],
      relationships: [
        {
          id: "rel-ged",
          targetName: "Ged",
          relationshipType: "ally",
          summary: "Trusted companion",
        },
        {
          id: "rel-kossil",
          targetName: "Kossil",
          relationshipType: "rival",
          summary: "Temple rival",
        },
      ],
    },
    evidenceCount: 1,
    isCanonical: true,
    status: "active",
    mergedIntoId: null,
    evidence: [
      {
        evidenceLinkId: "link-1",
        sourceSpanId: "span-1",
        sourceDocumentId: "doc-1",
        relationshipType: "supports",
        startOffset: 0,
        endOffset: 12,
        excerptText: "Tenar waited",
        chapterLabel: null,
        pageNumber: null,
      },
    ],
  };

  const characterList = () => [
    {
      recordId: "curated-tenar",
      sourceRecordId: "source-tenar",
      recordType: "character",
      canonicalName: characterDetail.canonicalName,
      summary: characterDetail.summary,
      attributes: characterDetail.attributes,
      evidenceCount: 1,
      isCanonical: true,
      status: "active",
      mergedIntoId: null,
    },
    {
      recordId: "curated-arha",
      sourceRecordId: "source-arha",
      recordType: "character",
      canonicalName: "Arha",
      summary: "The name given inside the Tombs.",
      attributes: {
        aliases: ["Tenar"],
        relationships: [],
      },
      evidenceCount: 0,
      isCanonical: true,
      status: "active",
      mergedIntoId: null,
    },
  ];

  await page.route(`http://127.0.0.1:8001/api/projects/${projectId}/curation/characters`, async (route) => {
    await route.fulfill({
      json: characterList(),
    });
  });

  await page.route(`http://127.0.0.1:8001/api/projects/${projectId}/curation/events`, async (route) => {
    await route.fulfill({
      json: [
        {
          recordId: "event-1",
          sourceRecordId: "source-event-1",
          recordType: "event",
          canonicalName: "Ged Arrives",
          summary: "Ged reaches the Tombs.",
          attributes: { participants: ["Ged", "Tenar"] },
          evidenceCount: 1,
          isCanonical: false,
          status: "active",
          mergedIntoId: null,
        },
      ],
    });
  });

  await page.route(`http://127.0.0.1:8001/api/projects/${projectId}/curation/characters/*`, async (route) => {
    const request = route.request();
    if (request.method() === "GET") {
      await route.fulfill({ json: characterDetail });
      return;
    }

    if (request.method() === "PATCH") {
      const payload = request.postDataJSON() as {
        canonicalName?: string;
        summary?: string;
        attributes?: Record<string, unknown>;
      };
      characterDetail = {
        ...characterDetail,
        canonicalName: payload.canonicalName ?? characterDetail.canonicalName,
        summary: payload.summary ?? characterDetail.summary,
        attributes: payload.attributes ?? characterDetail.attributes,
      };
      await route.fulfill({ json: characterDetail });
      return;
    }

    await route.continue();
  });

  await page.route(
    `http://127.0.0.1:8001/api/projects/${projectId}/curation/characters/merge`,
    async (route) => {
      characterDetail = {
        ...characterDetail,
        attributes: {
          ...characterDetail.attributes,
          aliases: ["Arha", "Tenar"],
        },
      };
      await route.fulfill({ json: characterDetail });
    },
  );

  await page.route(
    `http://127.0.0.1:8001/api/projects/${projectId}/curation/characters/*/relationships/*`,
    async (route) => {
      await route.fulfill({ json: characterDetail });
    },
  );

  await page.reload();

  await expect(page.getByRole("heading", { name: "Review and correct extracted story records" })).toBeVisible();
  // Phase 7: RecordCombobox auto-selects characters[0] (Tenar) — no button click needed.
  // Wait for the detail panel (data-curation-detail) and the Canonical name field to populate.
  await expect(page.locator("[data-curation-detail]")).toBeVisible({ timeout: 5000 });
  await expect(page.getByLabel("Canonical name")).toHaveValue("Tenar");

  await page.getByLabel("Canonical name").fill("Tenar of Atuan");
  // Phase 7: autosave debounces 700ms then shows a "Saved" badge (not "save state: saved")
  await expect(page.getByText("Saved", { exact: true })).toBeVisible({ timeout: 5000 });

  // Phase 7: Merge trigger button is labeled "Merge" (not "Merge duplicate").
  await page.getByRole("button", { name: /^Merge/ }).click();
  // Phase 7: Merge dialog is identified by data-merge-dialog attribute.
  const mergeDialog = page.locator("[data-merge-dialog]");
  await expect(mergeDialog).toBeVisible();
  // Phase 7: Targets are rendered as button[role="option"] in a listbox (not a native <select>).
  await mergeDialog.locator('button[role="option"]').filter({ hasText: "Arha" }).click();
  // Confirm button text is "Merge into Arha" (dynamic based on selected target).
  await mergeDialog.getByRole("button", { name: /^Merge/ }).last().click();

  // After merge the dialog closes; canonical name preserved from the PATCH.
  await expect(mergeDialog).toBeHidden({ timeout: 5000 });
  await expect(page.getByLabel("Canonical name")).toHaveValue("Tenar of Atuan");
});
