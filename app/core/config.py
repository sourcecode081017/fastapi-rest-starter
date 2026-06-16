"""Application configuration via environment variables.

Settings are loaded once and cached. All values can be overridden through
environment variables (or a local `.env` file during development).
"""

from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @model_validator(mode="after")
    def _guard_secret_key(self) -> "Settings":
        """Prevent accidentally running with the default secret in production."""
        if (
            self.ENVIRONMENT != "development"
            and self.SECRET_KEY == "CHANGE_ME_super_secret_key_for_dev_only"
        ):
            raise RuntimeError(
                "SECRET_KEY must be changed for non-development environments. "
                "Generate one with: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
            )
        return self

    # --- Application -------------------------------------------------------
    PROJECT_NAME: str = "FastAPI REST Starter"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # CORS: comma-separated list of allowed origins ("*" allows all)
    BACKEND_CORS_ORIGINS: list[str] = Field(default_factory=lambda: ["*"])

    # --- Security / JWT ----------------------------------------------------
    # Generate one with: python -c "import secrets; print(secrets.token_urlsafe(32))"
    SECRET_KEY: str = "CHANGE_ME_super_secret_key_for_dev_only"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # --- PostgreSQL (SQL) --------------------------------------------------
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "app"

    @property
    def postgres_dsn(self) -> str:
        """Async SQLAlchemy DSN for asyncpg."""
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # --- MongoDB (NoSQL) ---------------------------------------------------
    MONGO_HOST: str = "localhost"
    MONGO_PORT: int = 27017
    MONGO_USER: str = "mongo"
    MONGO_PASSWORD: str = "mongo"
    MONGO_DB: str = "app"

    @property
    def mongo_dsn(self) -> str:
        """MongoDB connection URI."""
        return (
            f"mongodb://{self.MONGO_USER}:{self.MONGO_PASSWORD}"
            f"@{self.MONGO_HOST}:{self.MONGO_PORT}/?authSource=admin"
        )


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


settings = get_settings()
