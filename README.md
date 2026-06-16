# FastAPI REST Starter

A production-ready **FastAPI** starter you can clone to bootstrap a REST API in
minutes. It ships with JWT authentication, **both SQL (PostgreSQL) and NoSQL
(MongoDB)** connectivity, full CRUD examples, auto-generated OpenAPI docs, and
one-command containerized local development.

## Features

- **JWT authentication** — OAuth2 password flow, `Authorization: Bearer <token>`
  header, password hashing with Argon2 (bcrypt fallback).
- **PostgreSQL (SQL)** — async SQLAlchemy 2.0 + asyncpg. Example resource: `Item`.
- **MongoDB (NoSQL)** — async Motor driver. Example resource: `Note`.
- **Full CRUD** — `GET`, `POST`, `PUT`, `PATCH`, `DELETE` for both resources.
- **OpenAPI out of the box** — Swagger UI at `/docs`, ReDoc at `/redoc`.
- **Health & readiness** — `/api/v1/health` (liveness) and `/api/v1/status`
  (checks Postgres + Mongo connectivity).
- **Production patterns** — app factory, settings via env vars, layered
  architecture (routers → repositories → models), request-id middleware,
  lifespan-managed connection pools, multi-stage Docker build, non-root runtime.
- **Tooling** — `uv` for dependency management, `ruff` for linting, `pytest` for tests.

## Quick start (Docker — single command)

```bash
docker compose up --build
```

This starts three services: the API, PostgreSQL, and MongoDB. Once healthy:

- API root: http://localhost:8000/
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health: http://localhost:8000/api/v1/health

> Tables are created automatically on startup. For production, swap the
> `create_all` call in `app/db/postgres.py` for Alembic migrations.

## Local development (without Docker)

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/), plus a local
Postgres and Mongo (or just run the two DB services from compose).

```bash
uv sync                       # install dependencies
cp .env.example .env          # configure (generate a real SECRET_KEY!)
uv run uvicorn app.main:app --reload
```

Run the database dependencies only:

```bash
docker compose up postgres mongo
```

## Trying the API

1. **Register a user**

   ```bash
   curl -X POST http://localhost:8000/api/v1/auth/register \
     -H "Content-Type: application/json" \
     -d '{"email": "demo@example.com", "password": "supersecret", "full_name": "Demo"}'
   ```

2. **Log in to get a JWT** (OAuth2 form: `username` is the email)

   ```bash
   TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
     -d "username=demo@example.com&password=supersecret" \
     | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
   ```

3. **Create an Item (SQL / Postgres)**

   ```bash
   curl -X POST http://localhost:8000/api/v1/items \
     -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
     -d '{"name": "Wireless Mouse", "description": "2.4GHz", "price": 29.99}'
   ```

4. **Create a Note (NoSQL / Mongo)**

   ```bash
   curl -X POST http://localhost:8000/api/v1/notes \
     -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
     -d '{"title": "Shopping", "content": "Milk, eggs", "tags": ["todo"]}'
   ```

5. **List / Get / Replace (PUT) / Update (PATCH) / Delete** follow the same
   pattern — explore them all interactively in `/docs` (click **Authorize** and
   paste the token).

## API overview

| Method | Path                          | Description                | Auth |
|--------|-------------------------------|----------------------------|------|
| GET    | `/api/v1/health`              | Liveness probe             | No   |
| GET    | `/api/v1/status`              | Readiness (DB checks)      | No   |
| POST   | `/api/v1/auth/register`       | Create user                | No   |
| POST   | `/api/v1/auth/login`          | Get JWT access token       | No   |
| GET    | `/api/v1/auth/me`             | Current user               | Yes  |
| GET    | `/api/v1/items`               | List items (SQL)           | Yes  |
| POST   | `/api/v1/items`               | Create item                | Yes  |
| GET    | `/api/v1/items/{id}`          | Get item                   | Yes  |
| PUT    | `/api/v1/items/{id}`          | Replace item               | Yes  |
| PATCH  | `/api/v1/items/{id}`          | Partially update item      | Yes  |
| DELETE | `/api/v1/items/{id}`          | Delete item                | Yes  |
| GET    | `/api/v1/notes`               | List notes (NoSQL)         | Yes  |
| POST   | `/api/v1/notes`               | Create note                | Yes  |
| GET    | `/api/v1/notes/{id}`          | Get note                   | Yes  |
| PUT    | `/api/v1/notes/{id}`          | Replace note               | Yes  |
| PATCH  | `/api/v1/notes/{id}`          | Partially update note      | Yes  |
| DELETE | `/api/v1/notes/{id}`          | Delete note                | Yes  |

## Project structure

```
app/
├── main.py                # App factory, lifespan, middleware wiring
├── middleware.py          # Request-id / timing middleware
├── core/
│   ├── config.py          # Pydantic settings (env vars)
│   ├── security.py        # Password hashing + JWT
│   └── logging.py         # Logging setup
├── db/
│   ├── base.py            # SQLAlchemy declarative base + mixins
│   ├── postgres.py        # Async engine / session / init
│   └── mongo.py           # Motor client / init
├── models/                # SQLAlchemy ORM models (User, Item)
├── schemas/               # Pydantic request/response models
├── repositories/          # Data-access layer (User, Item, Note)
└── api/
    ├── deps.py            # Auth + DB dependencies
    └── v1/
        ├── router.py      # Aggregates v1 routers
        └── endpoints/     # health, auth, items (SQL), notes (NoSQL)
tests/                     # Unit tests (security, health)
Dockerfile                 # Multi-stage, non-root runtime
docker-compose.yml         # api + postgres + mongo
```

## Configuration

All settings come from environment variables (see `.env.example`). Key ones:

| Variable                      | Default     | Description                       |
|-------------------------------|-------------|-----------------------------------|
| `SECRET_KEY`                  | _dev value_ | JWT signing key — **change it!**  |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60`        | Token lifetime                    |
| `POSTGRES_*`                  | see file    | Postgres connection               |
| `MONGO_*`                     | see file    | Mongo connection                  |

Generate a secret: `python -c "import secrets; print(secrets.token_urlsafe(32))"`

## Testing & linting

```bash
uv run pytest        # run tests
uv run ruff check .  # lint
```

## License

MIT
