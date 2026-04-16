"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import type { ProjectOverviewResponse } from "../../lib/api/contracts";
import { normalizeProjectRoute, readRecentProjects } from "../../lib/api/projects";

export default function ProjectsIndexPage() {
  const [projects, setProjects] = useState<ProjectOverviewResponse[]>([]);

  useEffect(() => {
    setProjects(readRecentProjects());
  }, []);

  return (
    <div className="p-7">
      <section className="grid gap-4 rounded-[var(--radius)] border border-border bg-card p-6">
        <span className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-2 text-[0.95rem]">Saved projects</span>
        <h1>Projects</h1>
        <p>Recent projects are listed here so you can reopen the canonical overview quickly.</p>

        {projects.length === 0 ? (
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
