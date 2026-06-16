"""Aggregates all v1 endpoint routers into a single router."""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, health, items, notes

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(items.router)
api_router.include_router(notes.router)
