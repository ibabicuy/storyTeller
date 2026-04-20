import { expect, test } from "@playwright/test";

test("creates a project from pasted text", async ({ page }) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("The Dispossessed");
  await page.getByLabel("Short description").fill("Twin worlds held in tense ideological orbit.");
  await page.getByLabel("Story text").fill("There was a wall. It did not look important.");
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);
  // CardTitle renders as <div data-slot="card-title">, not a semantic heading.
  await expect(page.getByText("The Dispossessed").first()).toBeVisible();
  // Description appears in both a <p> and a read-only <textarea> — use first().
  await expect(page.getByText("Twin worlds held in tense ideological orbit.").first()).toBeVisible();
  await expect(page.getByText("Source status: saved")).toBeVisible();
  await expect(page.getByText(/Latest revision:/)).toBeVisible();
});

test("creates a project from an uploaded file", async ({ page }) => {
  await page.goto("/projects/new");

  await page.getByLabel("Project title").fill("The Hobbit");
  await page.getByLabel("Short description").fill("Bilbo is pulled out of his small, comfortable life.");
  await page.getByLabel("Story file").setInputFiles({
    name: "the-hobbit.txt",
    mimeType: "text/plain",
    buffer: Buffer.from("In a hole in the ground there lived a hobbit."),
  });
  await page.getByRole("button", { name: "Create project" }).click();

  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+$/);
  await expect(page.getByText("the-hobbit.txt")).toBeVisible();
  await expect(page.getByText("text/plain")).toBeVisible();
  await expect(page.getByText("45 bytes")).toBeVisible();
});
