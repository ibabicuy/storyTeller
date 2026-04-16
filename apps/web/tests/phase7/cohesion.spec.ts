import { test, expect } from "@playwright/test";

import { resolveSeedProjectId } from "./setup";

test.describe("@phase7-smoke cohesion", () => {
  test("home route renders without runtime error", async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (err) => errors.push(err.message));
    await page.goto("/");
    await page.waitForLoadState("networkidle");
    expect(errors, `runtime errors on /: ${errors.join(", ")}`).toEqual([]);
  });

  test("/dev/palettes renders three palette cards", async ({ page }) => {
    await page.goto("/dev/palettes");
    const sections = page.locator("section[data-palette]");
    await expect(sections).toHaveCount(3);
    await expect(sections.nth(0)).toHaveAttribute("data-palette", "A");
    await expect(sections.nth(1)).toHaveAttribute("data-palette", "B");
    await expect(sections.nth(2)).toHaveAttribute("data-palette", "C");
  });

  test("atlas to detail to drawer cohesion smoke @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}`);
    // Atlas must render at least one character card
    const atlasCards = page.locator("[data-selected]");
    await expect(atlasCards.first()).toBeVisible({ timeout: 5000 });
    // Click first card — detail panel appears
    await atlasCards.first().click();
    await expect(page.locator("[data-detail-panel]")).toBeVisible();
    // Click evidence count — drawer content populates
    const evidenceBtn = atlasCards.first().locator("button", { hasText: /evidence/ }).first();
    if (await evidenceBtn.isVisible()) {
      await evidenceBtn.click();
      await expect(page.locator("[data-drawer-content]")).toBeVisible();
      // At least one evidence row OR the empty-state heading
      const hasEvidence = (await page.locator("[data-drawer-content] li").count()) > 0;
      const hasEmpty = (await page.getByRole("heading", { name: /No evidence attached/i }).count()) > 0;
      expect(hasEvidence || hasEmpty).toBe(true);
    }
  });

  test("cross-surface journey stub", async ({ page }) => {
    await page.goto("/");
    test.fixme(
      true,
      "awaiting Slice 6 — full cohesion journey with visual snapshots (Plan 07-06)",
    );
  });
});
