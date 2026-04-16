# Phase 7 Test Suite

## Running the smoke suite

```
cd apps/web
npx playwright test --grep @phase7-smoke
```

Runtime: ~45-90 seconds depending on machine.

## Running the full suite (including visual snapshots)

```
cd apps/web
npx playwright test
```

## Updating visual snapshots (eye-test.spec.ts)

If intentional visual changes land (palette tweak, spacing adjustment, new component), regenerate baselines:

```
cd apps/web
npx playwright test tests/phase7/eye-test.spec.ts --update-snapshots
```

Review the diffed PNGs, commit the new baselines. **Never update snapshots blindly** -- always eyeball each diff to ensure it matches the intended change, not a regression.

## Per-OS drift

Playwright writes `<test>-<platform>.png` per-OS. macOS baselines (darwin) and Linux baselines (CI) are separate. If CI fails with a drift report, verify locally on the same OS.

## Seeded demo project

All Phase 7 specs use `resolveSeedProjectId()` from `./setup.ts`. This helper resolves the project id by:

1. Reading `process.env.SEED_PROJECT_ID` if set.
2. Falling back to `GET {API_BASE_URL}/projects` and returning the first project whose title matches the seeded demo ("The Fall of the Obsidian Citadel").

Never hard-code project UUIDs in specs.

## Reduced-motion specs

Run just the reduced-motion assertions:

```
npx playwright test tests/phase7/reduced-motion.spec.ts
```

These emulate `prefers-reduced-motion: reduce` via `test.use({ reducedMotion: "reduce" })`.

## Accessibility audit

Eye-test covers ten surfaces with `@axe-core/playwright`. Violations with impact `critical` or `serious` fail the suite. `moderate` / `minor` are logged but non-blocking.

## Debugging a failing smoke test

```
cd apps/web
npx playwright test tests/phase7/<spec>.spec.ts --headed --debug
```
