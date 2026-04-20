import Link from "next/link";

export default function HomePage() {
  return (
    <div className="page">
      <section className="hero">
        <span className="pill">Evidence-first story exploration</span>
        <div className="stack">
          <h1>Turn a story into a navigable canonical project.</h1>
          <p>
            Start with a title and a short description, then add either pasted story text or a
            single story file. Phase 1 keeps the scope tight: persist the source, save revisions,
            and reopen a stable overview later.
          </p>
        </div>
        <div className="button-row">
          <Link className="button" href="/projects/new">
            Create project
          </Link>
          <Link className="button button--secondary" href="/projects">
            Open saved projects
          </Link>
        </div>
      </section>
    </div>
  );
}
