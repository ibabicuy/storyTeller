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

  test("merge dialog opens with UI-SPEC copy and confirms @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}/curation`);
    // Select a record that surfaces a Merge action (test relies on the seeded demo having at least one mergeable record)
    const rows = page.locator('[data-selected]');
    await rows.first().click();
    // Open the merge dialog via its CTA; the button copy follows the UI-SPEC pattern "Merge" (single-verb) on the record detail.
    await page.getByRole('button', { name: /^Merge/ }).click();
    const dialog = page.locator('[data-merge-dialog]');
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole('heading', { name: 'Merge records?' })).toBeVisible();
    await expect(dialog.getByRole('button', { name: 'Confirm merge' })).toBeVisible();
    // Pick a loser from the Select
    await dialog.getByRole('combobox').click();
    await page.getByRole('option').first().click();
    // Confirm fires the merge mutation; dialog closes on success
    const initialRowCount = await rows.count();
    await dialog.getByRole('button', { name: 'Confirm merge' }).click();
    await expect(dialog).toBeHidden({ timeout: 5000 });
    // Record list should have one fewer row (loser removed)
    await expect(rows).toHaveCount(initialRowCount - 1, { timeout: 5000 });
  });
});
