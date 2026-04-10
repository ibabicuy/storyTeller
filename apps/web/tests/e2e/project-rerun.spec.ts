import { expect, test } from "@playwright/test";

test("reruns processing on the same project without changing the route", async ({ page }) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("The Tombs of Atuan");
  await page.getByLabel("Short description").fill("Tenar's enclosed world begins to crack open.");
  await page.getByLabel("Story text").fill("There was no light in the world but the yellow light of the lamp.");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);
  const projectUrl = page.url();

  await page.getByRole("button", { name: "Rerun processing" }).click();

  await expect(page).toHaveURL(projectUrl);
  await expect(page.getByText(/Run kind: rerun/)).toBeVisible();
});
