"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import type { ProjectOverviewResponse } from "../../lib/api/contracts";
import { listProjects, normalizeProjectRoute } from "../../lib/api/projects";

export default function ProjectsIndexPage() {
  const [projects, setProjects] = useState<ProjectOverviewResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    listProjects()
      .then((items) => {
        if (cancelled) return;
        setProjects(items);
        setError(null);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(err instanceof Error ? err.message : "Failed to load projects.");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="p-7">
      <section className="grid gap-4 rounded-[var(--radius)] border border-border bg-card p-6">
        <span className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-2 text-[0.95rem] w-fit">Saved projects</span>
        <h1>Projects</h1>
        <p>All canonical story projects available on this server.</p>

        {loading ? (
          <p>Loading projects…</p>
        ) : error ? (
          <p className="text-[--destructive]">{error}</p>
        ) : projects.length === 0 ? (
          <p>No saved projects yet.</p>
        ) : (
          <div className="grid gap-3.5">
            {projects.map((project) => (
              <Link
                key={project.projectId}
                href={normalizeProjectRoute(project.overviewRoute)}
                className="block rounded-[var(--radius)] border border-border bg-card p-4.5 no-underline"
              >
                <strong>{project.title}</strong>
                <p>{project.description}</p>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
