import { expect, test } from "@playwright/test";

test("shows processing status on the project overview", async ({ page }) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("Piranesi");
  await page.getByLabel("Short description").fill("A house of tides, statues, and obsessive notes.");
  await page.getByLabel("Story text").fill("When I first came to the House, I thought it was all there was.");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);
  // CardTitle renders as <div data-slot="card-title">, not a semantic heading.
  await expect(page.getByText("Piranesi").first()).toBeVisible();
  await expect(page.getByText("Processing").first()).toBeVisible();
  await expect(page.getByText(/Current stage:/)).toBeVisible();
  await expect(page.getByText(/Run kind: initial/)).toBeVisible();
});
