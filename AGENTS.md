# AGENTS.md

Guidance for AI coding agents (and humans) working in this repository.

## Project summary

A production-ready FastAPI REST starter. Async stack with JWT auth,
PostgreSQL (SQL via SQLAlchemy 2.0 + asyncpg) and MongoDB (NoSQL via Motor).
Managed with `uv`. Target Python **3.12+**.

## Setup & common commands

```bash
uv sync                                   # install deps (incl. dev group)
uv run uvicorn app.main:app --reload      # run dev server
uv run pytest                             # run tests
uv run ruff check .                       # lint
uv run ruff check . --fix                 # autofix lint
docker compose up --build                 # run full stack (api + postgres + mongo)
```

> If the Docker socket needs elevated permissions in your environment, prefer
> the daemon your setup provides; do not change group membership without asking.

## Architecture & layering

Requests flow through clear layers — keep this separation:

```
api/v1/endpoints/*  (HTTP, validation, status codes)
        │  depends on
repositories/*      (data access; no HTTP concerns)
        │  uses
models/* (SQLAlchemy)  +  raw Mongo documents
```

- **`app/core/`** — config, security (JWT + hashing), logging. No DB/HTTP logic.
- **`app/db/`** — connection lifecycle. `postgres.py` (engine/session) and
  `mongo.py` (motor client). Both are initialized/closed in `app/main.py` lifespan.
- **`app/schemas/`** — Pydantic models for I/O only. Never expose ORM models or
  secrets (e.g. `hashed_password`) in a response schema.
- **`app/api/deps.py`** — shared dependencies. `CurrentUser`, `DBSession`,
  `MongoDB` annotated types are the canonical way to inject auth/DB.

## Conventions

- **Async everywhere.** All DB calls and route handlers are `async`.
- **Auth via dependencies**, not ad-hoc checks. Protect a route by adding the
  `CurrentUser` dependency (see `app/api/v1/endpoints/items.py`).
- **Ownership scoping.** CRUD queries filter by `owner_id` so users only touch
  their own data. Preserve this when adding endpoints.
- **HTTP semantics:** `POST`→201, `DELETE`→204, missing resource→404,
  duplicate→409, auth failure→401 with `WWW-Authenticate: Bearer`.
- **PUT vs PATCH:** PUT = full replace (all fields), PATCH = partial
  (`model_dump(exclude_unset=True)`). Keep separate `*Update` / `*Patch` schemas.
- **Settings:** add new config to `app/core/config.py` `Settings` and document it
  in `.env.example`. Access via `from app.core.config import settings`.
- **IDs:** Postgres uses UUID primary keys; Mongo uses `ObjectId` serialized to
  `str` in the API.

## Adding a new resource (recipe)

1. **SQL resource:** add ORM model in `app/models/`, register it in
   `app/models/__init__.py`, add schemas in `app/schemas/`, a repository in
   `app/repositories/`, and an endpoints module in `app/api/v1/endpoints/`.
2. **NoSQL resource:** add schemas + a Motor-backed repository (see
   `repositories/note.py`) and an endpoints module.
3. Wire the router in `app/api/v1/router.py`.
4. Add tests under `tests/`.

## Testing notes

- Unit tests that hit the app use `httpx.ASGITransport` **without** triggering
  the lifespan, so they don't need live databases (see `tests/test_health.py`).
- Endpoints that touch a DB (everything except `/health` and `/`) require the
  running compose stack for integration testing.
- `pytest` is configured with `asyncio_mode = "auto"` — no need to mark every
  async test.

## Guardrails

- Never commit real secrets. `.env` is gitignored; only `.env.example` is tracked.
- `create_all` is used for schema bootstrapping (convenient for a starter). For
  production-grade changes, introduce Alembic migrations instead.
- Run `uv run ruff check .` and `uv run pytest` before considering work done.
- Don't expose internal/ORM fields through response schemas.
