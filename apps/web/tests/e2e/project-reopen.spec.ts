import { expect, test } from "@playwright/test";

test("reopens a saved project into the canonical overview", async ({ page }) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("The Tombs of Atuan");
  await page.getByLabel("Short description").fill("Tenar's enclosed world begins to crack open.");
  await page.getByLabel("Story text").fill("There was no light in the world but the yellow light of the lamp.");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);

  const projectUrl = page.url();

  await page.goto("/projects");
  await page.getByRole("link", { name: "The Tombs of Atuan" }).click();

  await expect(page).toHaveURL(projectUrl);
  await expect(page.getByRole("heading", { name: "The Tombs of Atuan" })).toBeVisible();
  await expect(page.getByText("Default overview")).toBeVisible();
  await expect(page.getByText("Latest revision: 1")).toBeVisible();
  await expect(page.getByText("Source status: saved")).toBeVisible();
});
