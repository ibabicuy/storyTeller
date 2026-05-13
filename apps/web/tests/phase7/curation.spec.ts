import { test, expect } from "@playwright/test";
import { resolveSeedProjectId } from "./setup";

test.describe("curation workspace", () => {
  test("record selection switches detail editor @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}`);

    // The workspace auto-selects the first character; detail panel must appear.
    const detail = page.locator('[data-curation-detail]');
    await expect(detail).toBeVisible({ timeout: 5000 });

    // Switch to a different record via the combobox "Change" button + listbox.
    await page.getByRole('button', { name: 'Change', exact: true }).click();
    const options = page.locator('ul[role="listbox"] li[role="option"]');
    await expect(options.first()).toBeVisible({ timeout: 3000 });

    // Click the second option (different from current selection if possible).
    const count = await options.count();
    await options.nth(count > 1 ? 1 : 0).click();

    // Detail panel must still be visible after switching records.
    await expect(detail).toBeVisible();
  });

  test("inline relationship section consumes shared RelationshipRow @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}`);

    // Wait for first character to be auto-loaded in the detail panel.
    await expect(page.locator('[data-curation-detail]')).toBeVisible({ timeout: 5000 });

    // On the seeded demo project, the first character has relationship rows.
    // Check immediately; iterate via combobox if needed.
    let foundRelationshipRow = (await page.locator('[data-relationship-row]').count()) > 0;

    if (!foundRelationshipRow) {
      await page.getByRole('button', { name: 'Change', exact: true }).click();
      const options = page.locator('ul[role="listbox"] li[role="option"]');
      await expect(options.first()).toBeVisible({ timeout: 3000 });
      const count = Math.min(await options.count(), 5);

      for (let i = 0; i < count; i++) {
        if (i > 0) {
          await page.getByRole('button', { name: 'Change', exact: true }).click();
          await expect(options.first()).toBeVisible({ timeout: 3000 });
        }
        await options.nth(i).click();
        await page.waitForTimeout(200);
        if ((await page.locator('[data-relationship-row]').count()) > 0) {
          foundRelationshipRow = true;
          break;
        }
      }
    }

    // At least one record in the seeded demo must have relationships.
    expect(foundRelationshipRow).toBe(true);
  });

  test("merge dialog opens with UI-SPEC copy and confirms @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();

    // IMPORTANT: Mock the merge endpoint BEFORE navigating so the real seed
    // project is never actually modified. Without this mock, the merge runs
    // against the real DB and corrupts subsequent tests that rely on the seed
    // project having a full character roster.
    await page.route(
      `**/api/projects/${projectId}/curation/characters/merge`,
      async (route) => {
        // Return the winner's detail stub — the workspace just needs a valid response.
        await route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify({
            recordId: "stub-winner",
            sourceRecordId: "stub-winner-src",
            recordType: "character",
            canonicalName: "Stub Winner",
            summary: "Merge completed (mocked).",
            attributes: { aliases: [], relationships: [] },
            evidenceCount: 0,
            isCanonical: true,
            status: "active",
            mergedIntoId: null,
            evidence: [],
          }),
        });
      },
    );

    await page.goto(`/projects/${projectId}`);

    // Wait for auto-selected character detail.
    await expect(page.locator('[data-curation-detail]')).toBeVisible({ timeout: 5000 });

    // Open the merge dialog via its CTA button.
    await page.getByRole('button', { name: /^Merge/ }).click();
    const dialog = page.locator('[data-merge-dialog]');
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole('heading', { name: 'Merge records?' })).toBeVisible();

    // The dialog renders targets as role="option" buttons in a listbox.
    // Select the first available target (may already be pre-selected).
    const targetOption = dialog.locator('button[role="option"]').first();
    await expect(targetOption).toBeVisible({ timeout: 3000 });
    await targetOption.click();

    // Confirm fires the merge mutation ("Merge" or "Merge into {name}").
    // The real API is intercepted above so the seed project stays intact.
    await dialog.getByRole('button', { name: /^Merge/ }).last().click();
    await expect(dialog).toBeHidden({ timeout: 5000 });
  });
});
