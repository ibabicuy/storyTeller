<!-- GSD:project-start source:PROJECT.md -->
## Project

**Narrative Intelligence Platform**

Narrative Intelligence Platform is a web-based story analysis product for fans and lore explorers who want to turn books, scripts, and story documents into structured, explorable story maps. The first version focuses on uploading a story, extracting characters, events, and per-character knowledge, then letting users inspect and correct that data through visual views for characters, timelines, and events.

**Core Value:** Make complex fictional narratives explorable and understandable by turning raw story text into a living story graph that users can inspect and refine.

### Constraints

- **Scope**: MVP must stay focused on story ingestion, exploration, visualization, and manual correction — prevents the first release from being diluted by advanced AI features.
- **Audience**: v1 is optimized for fans and lore explorers first — prioritization should favor discoverability and exploration over professional writing workflows.
- **Product shape**: Web-based experience — the first roadmap should assume browser-first delivery.
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->
## Technology Stack

## Recommended Stack
### Core Technologies
| Technology | Version | Purpose | Why Recommended | Confidence |
|------------|---------|---------|-----------------|------------|
| Next.js | 16.1.x | Web app shell, routing, SSR, server components, auth-adjacent UI flows | This is the default React web app stack in 2026 for products that need fast interactive UI plus server-rendered navigation. The App Router is the current path, not the legacy Pages Router. | HIGH |
| React | 19.2.x | UI runtime for timeline, graph, inspector, and editor views | React 19 is the stable baseline for modern full-stack React. It aligns with Next.js 16 and avoids building against deprecated patterns. | HIGH |
| TypeScript | 5.9.x | Frontend and shared schema typing | This product has lots of entity, event, relation, and editor state shapes. TypeScript materially reduces integration bugs between graph UI, timeline UI, and backend contracts. | HIGH |
| FastAPI | 0.135.x | Ingestion/extraction API, internal orchestration endpoints, async job control | Python remains the practical center of gravity for document parsing, LLM extraction, NLP post-processing, and graph ETL. FastAPI stays the fastest path to a typed API in that ecosystem. | HIGH |
| Pydantic | 2.12.x | Canonical schemas for extraction output and API contracts | Narrative extraction lives or dies on schema discipline. Pydantic gives you one typed source of truth for entities, events, claims, spans, and confidence metadata. | HIGH |
| PostgreSQL | 18.3 | Source-of-truth relational store for projects, documents, users, revisions, extracted records, and edit history | Narrative products need transactions, auditability, joins, JSONB, and strong constraints more than they need schemaless writes. PostgreSQL 18 is the safest core database choice. | HIGH |
| pgvector | 0.8.1 | Embeddings for semantic retrieval, dedupe, and excerpt recall | Keep embeddings in Postgres with the rest of the narrative data early on. It simplifies ops and keeps semantic lookup close to the canonical records. | HIGH |
| Neo4j | 2026.01+ | Operational story graph store for traversals across character-event-location-knowledge relationships | Editable story graphs are a first-class product surface here, not a side feature. A real graph database is justified because users will traverse and edit relationship-heavy data directly. | HIGH |
| Temporal | 1.23.x Python SDK | Durable workflow orchestration for long-running ingestion, OCR, extraction, retries, and reprocessing | Story ingestion is not a single request-response action. It is a failure-prone pipeline with retries, fan-out, human correction, and re-runs. Temporal is better than ad hoc queues for this workload. | MEDIUM |
| Docling | 2.78.x | Document parsing and normalization for PDF, DOCX, HTML, images, and OCR-heavy inputs | This is the strongest current open source ingestion layer for mixed-format documents and scanned sources. It gives better structure than plain text extraction and preserves layout provenance. | HIGH |
### Supporting Libraries
| Library | Version | Purpose | When to Use | Confidence |
|---------|---------|---------|-------------|------------|
| `@xyflow/react` | 12.10.x | Interactive node-edge editor for story graph editing | Use for the editable narrative graph canvas, custom entity/event cards, edge creation, grouping, and graph navigation. | HIGH |
| Apache ECharts | 6.0.x | Timeline, distribution, and overview visualizations | Use for event timelines, character presence charts, scene density, and narrative pacing summaries. Use the native package, not a stale React wrapper. | HIGH |
| TanStack Query | 5.87.x | Client-side async state, caching, mutations | Use for explorer views, graph inspector panels, optimistic edits, and background refresh after extraction jobs complete. | HIGH |
| Zod | 4.1.x | Browser-side validation for forms and mutation payloads | Use at the UI boundary for edit forms, filters, import wizards, and client-generated mutation payloads. | HIGH |
| SQLAlchemy | 2.0.49 | Python ORM/query layer for Postgres | Use for the operational relational model and migration-safe persistence. It is a better fit than trying to force the Node app to own backend persistence. | HIGH |
| Alembic | 1.x | Database migrations | Use for schema evolution across extracted object models, human correction tables, and audit/version tables. | HIGH |
| OpenAI Responses API with Structured Outputs | Current | Schema-constrained extraction of characters, events, relationships, dialogue, and knowledge-state changes | Use for the extraction layer so model output lands directly into typed schemas instead of brittle string parsing. | MEDIUM |
| OpenTelemetry | 1.x | Tracing across upload, parse, extract, and persist stages | Use once ingestion becomes multi-step and failures need root-cause visibility across frontend, API, worker, and database boundaries. | MEDIUM |
| Yjs | 13.x | Real-time collaborative graph editing | Add only if multi-user concurrent editing becomes a product requirement. Do not include in the first single-user or lightly collaborative MVP. | MEDIUM |
### Development Tools
| Tool | Purpose | Notes |
|------|---------|-------|
| `pnpm` | Frontend package management | Best fit for a monorepo with a Next.js app plus shared TypeScript packages. |
| `uv` | Python package and virtualenv management | Faster and simpler than `pip` + ad hoc virtualenv tooling for a Python-heavy extraction service. |
| Docker Compose | Local multi-service development | Run Postgres, Neo4j, Temporal, and object storage locally without inventing custom scripts. |
| Ruff | Python lint/format | Use as the default Python quality gate. |
| Playwright | End-to-end browser verification | Essential for validating graph editing, timeline filtering, and ingestion-result correction flows. |
## Recommended Deployment Shape
- Frontend: `Next.js` on Vercel or a standard container platform.
- API + workers: Python containers running `FastAPI`, extraction workers, and Temporal workers.
- Relational DB: managed PostgreSQL, preferably Neon for greenfield speed or RDS/Cloud SQL for enterprise networking.
- Graph DB: Neo4j AuraDB unless there is a hard self-hosting requirement.
- Workflow engine: Temporal Cloud unless team already operates Temporal well.
- Files: S3-compatible object storage such as AWS S3 or Cloudflare R2.
## Installation
# Frontend
# Python backend / workers
# Local infra notes
# PostgreSQL 18 + pgvector 0.8.1
# Neo4j 2026.01+ with GDS only if you need graph analytics
# Temporal server/cloud for durable ingestion workflows
## Alternatives Considered
| Recommended | Alternative | When to Use Alternative |
|-------------|-------------|-------------------------|
| FastAPI | Django / Django Ninja | Use Django only if admin-heavy CRUD and built-in auth/admin matter more than the extraction pipeline. For this product, they do not. |
| Neo4j | Postgres-only graph model | Use Postgres-only for a prototype if the graph is read-only and small. Once users can edit and traverse dense relationship networks, it becomes the wrong compromise. |
| Temporal | Celery + Redis/RabbitMQ | Use Celery only if the team needs the lightest possible queue right now and accepts weaker workflow semantics for replays, retries, and long-running jobs. |
| Docling | Unstructured | Use Unstructured if your team already has production experience with it. For a greenfield story-analysis platform, Docling looks stronger today for structure-preserving parsing. |
| Native `echarts` | `echarts-for-react` | Use the wrapper only if you inherit it. The wrapper is older and adds another abstraction layer without enough payoff. |
| OpenAI Structured Outputs + Pydantic | LangChain-first chains | Use LangChain only if you truly need provider abstraction plus agent tooling. For extraction, schema-first calls are simpler and more reliable. |
## What NOT to Use
| Avoid | Why | Use Instead |
|-------|-----|-------------|
| MongoDB as the primary system of record | Narrative intelligence needs relational integrity, revision history, joins, and strong constraints across entities, events, and edits. MongoDB makes core narrative consistency harder, not easier. | PostgreSQL 18 as the canonical store |
| A standalone vector database for v1 | It creates another operational system before you have enough retrieval complexity to justify it. Embeddings are not your source of truth. | PostgreSQL + pgvector |
| Postgres-only if the product promise includes editable graph exploration | You can model edges in tables, but the UX and query ergonomics degrade once users expect real graph traversal and direct graph editing. | Postgres for records plus Neo4j for the operational story graph |
| Celery-first orchestration for long-running ingestion/re-extraction pipelines | It works for basic jobs, but narrative ingestion has retries, resumability, compensation, and human-in-the-loop reprocessing. Celery is usually where teams accumulate workflow debt. | Temporal |
| Legacy React setup (`create-react-app`, Pages Router first, client-only SPA`) | The product benefits from server rendering, streaming, and route-level data loading. Legacy setups add work without improving the narrative workflow. | Next.js 16 App Router |
| OCR/text extraction done purely in the browser | Story uploads are too large, too slow, and too variable in format quality. You need server-side parsing with provenance and retries. | Server-side Docling pipeline |
## Stack Patterns by Variant
- Use `Next.js + FastAPI + PostgreSQL + pgvector + Docling`.
- Defer Neo4j for one phase if the graph is initially generated from Postgres edge tables.
- Add Neo4j before shipping serious manual graph editing.
- Start with `PostgreSQL + Neo4j` together.
- Keep Postgres as canonical record storage and Neo4j as the traversal/edit engine.
- Synchronize graph writes through the backend, not directly from the client.
- Budget for `Docling` OCR/VLM-heavy parsing workers from the start.
- Keep ingestion asynchronous with Temporal.
- Store page-level provenance, bounding boxes, and extraction confidence so corrections are explainable.
- Add `Yjs` and a presence layer later.
- Do not let collaborative editing reshape the initial storage model.
- Keep the authoritative write path on the backend even if the UI feels realtime.
## Version Compatibility
| Package A | Compatible With | Notes |
|-----------|-----------------|-------|
| `next@16.1.x` | `react@19.x`, `react-dom@19.x`, Node `>=20.9` | Next.js docs list Node 20.9 minimum and recommend App Router. |
| `react@19.2.x` | `next@16.1.x` | Pin React carefully because server-component internals can shift between minors in framework implementations. |
| `fastapi@0.135.x` | `pydantic>=2.9` | FastAPI release notes explicitly raised the lower bound to Pydantic 2.9. |
| `postgresql@18.x` | `pgvector@0.8.1` | pgvector supports Postgres 13+, including current Postgres 18. |
| `neo4j@2026.01.x` | `gds@2.26` | Neo4j GDS docs recommend matching latest supported pairings. |
| `docling@2.78.x` | Python `>=3.10` | Docling dropped Python 3.9 support in 2.70.0. |
## Recommendation Summary
## Sources
- Next.js App Router docs: https://nextjs.org/docs/app
- Next.js installation/system requirements: https://nextjs.org/docs/app/getting-started/installation
- Next.js upgrading / latest version guidance: https://nextjs.org/docs/app/getting-started/upgrading
- React versions: https://react.dev/versions
- React 19.2 release: https://react.dev/blog/2025/10/01/react-19-2
- FastAPI release notes: https://fastapi.tiangolo.com/release-notes/
- PostgreSQL documentation index: https://www.postgresql.org/docs/
- PostgreSQL 18 release notes: https://www.postgresql.org/docs/release/18/
- PostgreSQL 18 release announcement: https://www.postgresql.org/about/news/postgresql-18-released-3142/
- pgvector README: https://github.com/pgvector/pgvector
- Neo4j docs archive/current version guidance: https://neo4j.com/docs/reference/docs-archive/
- Neo4j GDS compatibility matrix: https://neo4j.com/docs/graph-data-science/current/installation/supported-neo4j-versions/
- Temporal docs: https://docs.temporal.io/
- Temporal Python SDK on PyPI: https://pypi.org/project/temporalio/
- Docling docs: https://docling-project.github.io/docling/
- Docling on PyPI: https://pypi.org/project/docling/
- React Flow docs/examples: https://reactflow.dev/examples
- React Flow docs concept guide: https://reactflow.dev/docs/concepts/introduction
- Apache ECharts changelog: https://echarts.apache.org/en/changelog.html
- Apache ECharts npm package: https://www.npmjs.com/package/echarts
- Cytoscape.js docs: https://js.cytoscape.org/
- TanStack Query npm package: https://www.npmjs.com/package/@tanstack/react-query
- Zod npm package: https://www.npmjs.com/package/zod
- SQLAlchemy on PyPI: https://pypi.org/project/SQLAlchemy/
- OpenAI Structured Outputs guide: https://platform.openai.com/docs/guides/structured-outputs
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

No project skills found. Add skills to any of: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, or `.github/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
