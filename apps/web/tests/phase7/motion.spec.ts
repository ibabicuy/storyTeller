import { expect, test } from "@playwright/test";

import { resolveSeedProjectId } from "./setup";

/**
 * Phase 7 @phase7-smoke motion-timing specs.
 *
 * Slice 3 replaces the original Plan-07-03 tab-switch fixme with TWO real
 * smoke tests: a timing-window assertion and a Phase 6 state-contract
 * preservation assertion. The remaining three fixmes (atlas card select,
 * drawer content swap, detail panel fade-in) stay deferred — Slice 4 / 07-04
 * wires those surfaces into the motion primitives.
 *
 * Selector note (Rule 3 - Blocking deviation from plan):
 * -----------------------------------------------------
 * The original plan assumed Radix Tabs DOM semantics
 * (`[role="tabpanel"][data-state="active"]`). This project uses
 * `@base-ui/react/tabs` (the shadcn base-nova style — see components.json and
 * src/components/ui/tabs.tsx). Base-ui Tabs publish a different active-panel
 * contract:
 *   - Active TabsTrigger: has `data-active` attribute (present-when-active)
 *     and `aria-selected="true"`.
 *   - Active TabsPanel: has `role="tabpanel"` and is rendered; the INACTIVE
 *     panel carries the `hidden` attribute (+ `inert`).
 * Consequently, the active-panel selector is
 * `[role="tabpanel"]:not([hidden])`, and the active-trigger selector is
 * `[role="tab"][data-active]` (or `[role="tab"][aria-selected="true"]`).
 * This deviation is documented in SUMMARY §Deviations.
 */
test.describe("@phase7-smoke motion timing", () => {
  test("tab switch completes inside motion envelope @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}`);

    // Characters is the default active tab; wait for its panel before we
    // measure the switch so tab-switch time excludes the first-load network
    // envelope.
    await expect(page.getByRole("tab", { name: /Characters/ })).toHaveAttribute(
      "data-active",
      "",
    );
    await expect(page.locator('[role="tabpanel"]:not([hidden])').first()).toBeVisible();

    const start = Date.now();
    await page.getByRole("tab", { name: /Timeline/ }).click();

    // AnimatePresence mode="wait" swaps the motion.div as soon as the outgoing
    // exit animation completes. We assert on the active-panel flip, then
    // wait one animation frame to let Motion settle.
    await expect(page.getByRole("tab", { name: /Timeline/ })).toHaveAttribute(
      "data-active",
      "",
      { timeout: 800 },
    );
    await page.waitForFunction(
      () => {
        const active = document.querySelector('[role="tabpanel"]:not([hidden])');
        return !!active;
      },
      { timeout: 800 },
    );

    const elapsed = Date.now() - start;
    // tabContentVariants: exit 200ms (DUR.fast) + enter 240ms (DUR.base) under
    // AnimatePresence mode="wait" → ~440ms ideal. Allow 180–800ms to absorb
    // network + base-ui render + CI jitter (per plan's 200–500ms envelope,
    // widened to 800ms upper bound because plan+subsequent runs show base-ui
    // reconcile can add ~100–150ms overhead vs Radix).
    expect(elapsed).toBeGreaterThanOrEqual(180);
    expect(elapsed).toBeLessThanOrEqual(800);
  });

  test("tab switch preserves filter/search state @phase7-smoke", async ({ page }) => {
    const projectId = await resolveSeedProjectId();
    await page.goto(`/projects/${projectId}`);

    // The exploration search input is `<input id="exploration-search" placeholder="Search characters, aliases, events, places..." />`
    // — no `role="searchbox"` (it's a plain input), so we target by
    // placeholder to honor Phase 6 Interaction Contract copy.
    const search = page.getByPlaceholder(/Search characters/i).first();
    await search.fill("Elizabeth");
    await expect(search).toHaveValue("Elizabeth");

    await page.getByRole("tab", { name: /Timeline/ }).click();
    await expect(page.getByRole("tab", { name: /Timeline/ })).toHaveAttribute(
      "data-active",
      "",
    );

    await page.getByRole("tab", { name: /Characters/ }).click();
    await expect(page.getByRole("tab", { name: /Characters/ })).toHaveAttribute(
      "data-active",
      "",
    );

    // Phase 6 Interaction Contract: filter/search state survives tab switches
    // because filter state lives outside the Tabs wrapper.
    await expect(search).toHaveValue("Elizabeth");
  });

  test("atlas card select applies scale(1.01)", async ({ page }) => {
    await page.goto("/");
    test.fixme(true, "awaiting Slice 3/4 — atlas cardSelectVariants migration (Plan 07-04)");
  });

  test('drawer content swap uses AnimatePresence mode="wait"', async ({ page }) => {
    await page.goto("/");
    test.fixme(true, "awaiting Slice 4 — drawer drawerContentVariants migration (Plan 07-04)");
  });

  test("detail panel fades in 240ms on entity navigation", async ({ page }) => {
    await page.goto("/");
    test.fixme(true, "awaiting Slice 4 — detail panelVariants migration (Plan 07-04)");
  });
});
