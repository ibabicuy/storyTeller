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
    <div className="page">
      <section className="panel stack">
        <span className="pill">Saved projects</span>
        <h1>Projects</h1>
        <p>Recent projects are listed here so you can reopen the canonical overview quickly.</p>

        {projects.length === 0 ? (
          <p>No saved projects yet.</p>
        ) : (
          <div className="card-list">
            {projects.map((project) => (
              <Link
                key={project.projectId}
                href={normalizeProjectRoute(project.overviewRoute)}
                className="card-link"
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
