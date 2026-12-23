# ADR 001: Workspace Scaffold

## Status
Accepted

## Context
Portfolio Forge needs a Python project structure that can grow into multiple distinct layers (portfolio tracking, market data, AI agents, API server) without becoming a tangled single package. Each layer has different dependencies, different deployment concerns, and a strict dependency direction: data ← portfolio ← agents ← api.

## Decisions

### uv workspace monorepo
Use a uv workspace with each layer as its own package under `packages/`. One virtual environment and one lock file at the root, but each package declares only its own direct dependencies.

Alternatives considered:
- **Flat single package** — simpler to start, but no enforcement of the dependency graph; agents could accidentally import from api, etc.
- **Separate repos per package** — too much overhead for a solo project at this stage.

### src/ layout per package
Each package uses `src/<name>/` rather than placing the package at the root of its directory. This prevents Python from accidentally importing an uninstalled package off the filesystem.

### SQLite + SQLAlchemy for portfolio persistence
The portfolio package uses SQLite (local file) via SQLAlchemy 2.x ORM, with Alembic for schema migrations.

Alternatives considered:
- **In-memory / JSON file** — no query capability, no atomic updates, data lost on restart.
- **PostgreSQL** — unnecessary operational overhead for a single-user local tool at this stage. Can migrate later via Alembic.

### Pydantic at API and inter-package boundaries
Pydantic v2 is a dependency of `api` only. SQLAlchemy models own the persistence layer; Pydantic models own data contracts at system boundaries (API requests/responses, inter-package data transfer).

## Consequences
- Adding a new layer means adding a new package under `packages/` — low friction.
- The dependency graph is explicit and enforced by pyproject.toml: `data` cannot depend on `agents`.
- SQLite is single-writer; if Portfolio Forge ever needs concurrent writes, a migration to PostgreSQL is the path (Alembic makes this straightforward).
