import { test, expect } from "@playwright/test";
import { resolveSeedProjectId } from "./setup";

test.describe("curation workspace", () => {
  test("record selection switches detail editor @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}/curation`);
    const rows = page.locator('[data-selected]');
    await expect(rows.first()).toBeVisible({ timeout: 5000 });
    await rows.first().click();
    await expect(page.locator('[data-curation-detail]')).toBeVisible();
    await expect(rows.first()).toHaveAttribute('data-selected', 'true');
  });

  test("inline relationship section consumes shared RelationshipRow @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}/curation`);
    const rows = page.locator('[data-selected]');
    await expect(rows.first()).toBeVisible({ timeout: 5000 });
    // Walk rows until one has at least 1 relationship row in its detail
    const rowCount = await rows.count();
    let foundRelationshipRow = false;
    for (let i = 0; i < Math.min(rowCount, 5); i++) {
      await rows.nth(i).click();
      await page.waitForTimeout(120);
      const relRows = page.locator('[data-relationship-row]');
      if ((await relRows.count()) > 0) {
        foundRelationshipRow = true;
        break;
      }
    }
    // On the seeded demo project at least one record must have relationships.
    expect(foundRelationshipRow).toBe(true);
  });
});
