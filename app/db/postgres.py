"""Async PostgreSQL connectivity using SQLAlchemy 2.0 + asyncpg."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings
from app.core.logging import get_logger
from app.db.base import Base

logger = get_logger(__name__)

# A single engine/connection-pool is shared for the whole application lifetime.
engine: AsyncEngine = create_async_engine(
    settings.postgres_dsn,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    future=True,
)

AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
)


async def init_postgres() -> None:
    """Create tables from the ORM metadata.

    For real production use, replace `create_all` with Alembic migrations.
    Models must be imported before this runs so they register on the metadata.
    """
    import app.models  # noqa: F401  (ensure models are registered)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("PostgreSQL schema ready")


async def close_postgres() -> None:
    """Dispose of the engine and its connection pool."""
    await engine.dispose()
    logger.info("PostgreSQL engine disposed")


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a transactional session per request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
