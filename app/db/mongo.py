"""Async MongoDB connectivity using Motor."""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class _MongoState:
    """Holds the singleton Motor client and database handle."""

    client: AsyncIOMotorClient | None = None
    db: AsyncIOMotorDatabase | None = None


_state = _MongoState()


async def init_mongo() -> None:
    """Open the MongoDB connection and verify it with a ping."""
    _state.client = AsyncIOMotorClient(settings.mongo_dsn, serverSelectionTimeoutMS=5000)
    _state.db = _state.client[settings.MONGO_DB]
    await _state.client.admin.command("ping")
    logger.info("MongoDB connection established")


async def close_mongo() -> None:
    """Close the MongoDB connection."""
    if _state.client is not None:
        _state.client.close()
        _state.client = None
        _state.db = None
        logger.info("MongoDB connection closed")


def get_mongo_db() -> AsyncIOMotorDatabase:
    """FastAPI dependency that returns the active MongoDB database handle."""
    if _state.db is None:
        raise RuntimeError("MongoDB is not initialized")
    return _state.db
