import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { resolveSeedProjectId } from "./setup";

/* @phase7-smoke — 10 surfaces x 2 tests (visual snapshot + accessibility audit) = 20 tests */
const SURFACES = [
  { name: "shell-home", path: (_: string) => `/` }, // @phase7-smoke
  { name: "overview", path: (id: string) => `/projects/${id}` }, // @phase7-smoke
  { name: "exploration-atlas", path: (id: string) => `/projects/${id}` }, // @phase7-smoke
  { name: "exploration-timeline", path: (id: string) => `/projects/${id}` }, // @phase7-smoke
  { name: "exploration-relationships", path: (id: string) => `/projects/${id}` }, // @phase7-smoke
  { name: "character-detail", path: (id: string) => `/projects/${id}` }, // @phase7-smoke
  { name: "evidence-drawer-populated", path: (id: string) => `/projects/${id}` }, // @phase7-smoke
  { name: "curation-list", path: (id: string) => `/projects/${id}/curation` }, // @phase7-smoke
  { name: "curation-detail", path: (id: string) => `/projects/${id}/curation` }, // @phase7-smoke
  { name: "merge-dialog-open", path: (id: string) => `/projects/${id}/curation` }, // @phase7-smoke
];

/**
 * Bring the target surface into view via click-through interactions.
 * Shared by both visual-snapshot and accessibility-audit loops.
 */
async function setupSurface(
  page: import("@playwright/test").Page,
  surfaceName: string,
) {
  if (surfaceName === "exploration-timeline") {
    // Let the initial data fetch complete before switching tab so the snapshot
    // captures loaded content rather than the "No events extracted" empty state.
    await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
    await page.getByRole("tab", { name: "Timeline" }).click();
  } else if (surfaceName === "exploration-relationships") {
    await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
    await page.getByRole("tab", { name: "Relationships" }).click();
  } else if (surfaceName === "character-detail") {
    const cards = page.locator("[data-selected]");
    await cards.first().click();
    await expect(page.locator("[data-detail-panel]")).toBeVisible();
  } else if (surfaceName === "evidence-drawer-populated") {
    const firstCard = page.locator("[data-selected]").first();
    await firstCard.click();
    const btn = firstCard
      .locator("button", { hasText: /evidence/ })
      .first();
    if (await btn.isVisible()) {
      await btn.click();
      await expect(page.locator("[data-drawer-content]")).toBeVisible();
    }
  } else if (surfaceName === "curation-detail") {
    const rows = page.locator("[data-selected]");
    if (
      await rows
        .first()
        .isVisible({ timeout: 5000 })
        .catch(() => false)
    ) {
      await rows.first().click();
      await expect(page.locator("[data-curation-detail]")).toBeVisible();
    }
  } else if (surfaceName === "merge-dialog-open") {
    const rows = page.locator("[data-selected]");
    if (
      await rows
        .first()
        .isVisible({ timeout: 5000 })
        .catch(() => false)
    ) {
      await rows.first().click();
      const mergeBtn = page.getByRole("button", { name: /Merge/i });
      if (await mergeBtn.isVisible().catch(() => false)) {
        await mergeBtn.click();
        await expect(page.locator("[data-merge-dialog]")).toBeVisible();
      }
    }
  }
}

test.describe("eye-test @phase7-smoke", () => {
  for (const surface of SURFACES) {
    test(`${surface.name} visual snapshot @phase7-smoke`, async ({ page }) => {
      const projectId = await resolveSeedProjectId();
      await page.goto(surface.path(projectId));
      await setupSurface(page, surface.name);
      // Let motion settle
      await page.waitForTimeout(350);
      await expect(page).toHaveScreenshot(`${surface.name}.png`, {
        maxDiffPixelRatio: 0.01,
      });
    });

    test(`${surface.name} accessibility audit @phase7-smoke`, async ({
      page,
    }) => {
      const projectId = await resolveSeedProjectId();
      await page.goto(surface.path(projectId));
      await setupSurface(page, surface.name);
      // Mirror the visual-snapshot wait so the audit runs on fully-settled content
      // (not on skeleton/loading states that appear transiently during hydration).
      await page.waitForTimeout(350);
      const { violations } = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze();
      const serious = violations.filter(
        (v) => v.impact === "critical" || v.impact === "serious",
      );
      expect(serious, JSON.stringify(serious, null, 2)).toEqual([]);
    });
  }
});
