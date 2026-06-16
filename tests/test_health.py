"""API tests for the liveness endpoint.

Uses httpx ASGITransport directly so the app's startup lifespan (which would
otherwise connect to Postgres/Mongo) is NOT triggered — keeping this a true
unit test. For full readiness (`/status`) and CRUD tests, run against the
docker-compose stack.
"""

import httpx
import pytest

from app.main import app


@pytest.mark.asyncio
async def test_health_ok() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "version" in body


@pytest.mark.asyncio
async def test_protected_route_requires_auth() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/items")

    assert response.status_code == 401
