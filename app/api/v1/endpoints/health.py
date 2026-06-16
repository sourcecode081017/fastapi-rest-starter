"""Health and readiness endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text

from app.api.deps import MongoDB
from app.core.config import settings
from app.db.postgres import AsyncSessionLocal

router = APIRouter(tags=["health"])


class HealthStatus(BaseModel):
    status: str
    environment: str
    version: str


class ReadinessStatus(BaseModel):
    status: str
    postgres: str
    mongodb: str


@router.get("/health", response_model=HealthStatus, summary="Liveness probe")
async def health() -> HealthStatus:
    """Lightweight liveness check — does not touch dependencies."""
    from app import __version__

    return HealthStatus(
        status="ok",
        environment=settings.ENVIRONMENT,
        version=__version__,
    )


@router.get("/status", response_model=ReadinessStatus, summary="Readiness probe")
async def status_check(mongo: MongoDB) -> ReadinessStatus:
    """Readiness check — verifies connectivity to Postgres and MongoDB."""
    postgres_state = "ok"
    mongo_state = "ok"

    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001
        postgres_state = "unavailable"

    try:
        await mongo.command("ping")
    except Exception:  # noqa: BLE001
        mongo_state = "unavailable"

    overall = "ok" if postgres_state == "ok" and mongo_state == "ok" else "degraded"
    return ReadinessStatus(status=overall, postgres=postgres_state, mongodb=mongo_state)
