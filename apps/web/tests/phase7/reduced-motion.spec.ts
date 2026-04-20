import { expect, test } from "@playwright/test";

import { resolveSeedProjectId } from "./setup";

// Per Playwright 1.56 types, `reducedMotion` is not hoisted onto
// PlaywrightTestOptions directly — it must be set via contextOptions so it
// reaches the BrowserContext. String literal "reduce" is preserved for
// acceptance-criteria grep.
test.use({ contextOptions: { reducedMotion: "reduce" } });

/**
 * Phase 7 @phase7-smoke reduced-motion spec.
 *
 * Slice 3 upgrades the original `prefers-reduced-motion is honored` fixme
 * into a real tab-switch assertion: under `reducedMotion: "reduce"`, the
 * `useMotionPreset` hook collapses `tabContentVariants` to opacity-only, so
 * the active TabPanel's `transform` CSS MUST NOT change across a tab switch
 * (WCAG 2.3.3 conformance).
 *
 * Selector note: see motion.spec.ts header — base-ui Tabs expose the active
 * panel as `[role="tabpanel"]:not([hidden])`, not Radix's
 * `[role="tabpanel"][data-state="active"]`.
 */
test.describe("@phase7-smoke reduced motion", () => {
  test("prefers-reduced-motion media query is honored", async ({ page }) => {
    await page.goto("/");
    const mq = await page.evaluate(() =>
      window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    );
    expect(mq).toBe(true);
  });

  test("tab switch under reduced motion — no transform change @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}`);

    // Wait for the default (Characters) tab panel to render.
    await expect(page.getByRole("tab", { name: /Characters/ })).toHaveAttribute(
      "data-active",
      "",
    );
    await expect(page.locator('[role="tabpanel"]:not([hidden])').first()).toBeVisible();

    const before = await page.evaluate(() => {
      const el = document.querySelector('[role="tabpanel"]:not([hidden])');
      return el ? getComputedStyle(el).transform : null;
    });

    await page.getByRole("tab", { name: /Timeline/ }).click();
    await expect(page.getByRole("tab", { name: /Timeline/ })).toHaveAttribute(
      "data-active",
      "",
    );
    // Allow slightly more than the reduced-motion duration (DUR.reduced=120ms)
    // for the motion.div to settle.
    await page.waitForTimeout(200);

    const after = await page.evaluate(() => {
      const el = document.querySelector('[role="tabpanel"]:not([hidden])');
      return el ? getComputedStyle(el).transform : null;
    });

    // Under reduced motion the motion.div uses opacity-only variants, so the
    // computed `transform` on the active TabPanel must be identical before
    // and after the tab switch. Both values are typically the browser's
    // default `none` or a `matrix(1, 0, 0, 1, 0, 0)` — we only assert
    // equality, not a specific literal.
    expect(after).toBe(before);
  });
});
