import { expect, test } from "@playwright/test";

test("reopens a saved project into the canonical overview", async ({ page }) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("The Tombs of Atuan");
  await page.getByLabel("Short description").fill("Tenar's enclosed world begins to crack open.");
  await page.getByLabel("Story text").fill("There was no light in the world but the yellow light of the lamp.");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);

  const projectUrl = page.url();
  const projectPathname = new URL(projectUrl).pathname;

  await page.goto("/projects");
  // Many projects may share the same title — locate by the specific href to avoid strict-mode violation.
  await page.locator(`a[href="${projectPathname}"]`).click();

  await expect(page).toHaveURL(projectUrl);
  // CardTitle renders as <div data-slot="card-title">, not a semantic heading.
  await expect(page.getByText("The Tombs of Atuan").first()).toBeVisible();
  await expect(page.getByText("Default overview")).toBeVisible();
  await expect(page.getByText(/Latest revision:/)).toBeVisible();
  await expect(page.getByText("Source status: saved")).toBeVisible();
});
