/**
 * Resolves the demo project's id for Playwright tests.
 *
 * Priority:
 * 1. process.env.SEED_PROJECT_ID — honored if set (CI can inject a known id)
 * 2. GET {API_BASE_URL}/api/projects — returns the first project's id
 *    (services/api/app/seed.py seeds "The Fall of the Obsidian Citadel" on
 *    empty DB via main.py lifespan; commit d474999)
 *
 * Callers: tests/phase7/motion.spec.ts, reduced-motion.spec.ts, curation.spec.ts,
 * drawer-motion.spec.ts, detail-panel.spec.ts, merge-dialog.spec.ts navigate to
 * `/projects/${await resolveSeedProjectId()}`.
 *
 * Note (Plan 07-01 deviation): The backend does not currently expose a
 * `GET /api/projects` list endpoint (only `GET /api/projects/{project_id}`).
 * The env-var path works today for Wave 0 smoke tests (which do not navigate
 * to project pages). Slices 3-6 MUST either set `SEED_PROJECT_ID` in the test
 * environment or the backend MUST add the list endpoint before those slices
 * can resolve the id at runtime. Tracked in deferred-items.md.
 */
const API_BASE_URL = process.env.API_BASE_URL ?? "http://localhost:8000";

export async function resolveSeedProjectId(): Promise<string> {
  const fromEnv = process.env.SEED_PROJECT_ID;
  if (fromEnv && fromEnv.length > 0) return fromEnv;

  const res = await fetch(`${API_BASE_URL}/api/projects`);
  if (!res.ok) {
    throw new Error(
      `resolveSeedProjectId: GET ${API_BASE_URL}/api/projects returned ${res.status}. ` +
        `Ensure the API is running and services/api/app/seed.py has seeded the demo project. ` +
        `If the list endpoint does not yet exist, set SEED_PROJECT_ID env var instead.`,
    );
  }
  const projects = (await res.json()) as Array<{ id?: string; projectId?: string }>;
  if (!Array.isArray(projects) || projects.length === 0) {
    throw new Error(
      `resolveSeedProjectId: no projects found. Seed path (services/api/app/seed.py) ` +
        `should have created "The Fall of the Obsidian Citadel" on empty DB.`,
    );
  }
  const id = projects[0].id ?? projects[0].projectId;
  if (typeof id !== "string" || id.length === 0) {
    throw new Error(
      `resolveSeedProjectId: first project missing id field. Shape: ${JSON.stringify(projects[0])}`,
    );
  }
  return id;
}
