"""Application Configuration Module

Uses Pydantic Settings to load configuration from environment variables and .env files.
"""

from typing import List, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application Metadata
    PROJECT_NAME: str = "Analytics Engineering & BI Reporting API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = (
        "Enterprise Business Intelligence & Analytics Warehouse API for Olist Brazilian E-Commerce"
    )
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = Field(default="development", description="development, testing, staging, production")
    DEBUG: bool = True
    SECRET_KEY: str = Field(
        default="development_secret_key_change_in_production_min_32_chars",
        description="JWT/Session secret encryption key",
    )
    LOG_LEVEL: str = "INFO"

    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS Settings
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        elif isinstance(v, str) and v.startswith("["):
            import json
            try:
                return json.loads(v)
            except Exception:
                return ["http://localhost:3000", "http://127.0.0.1:3000"]
        return ["http://localhost:3000", "http://127.0.0.1:3000"]

    # PostgreSQL Warehouse Settings
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "analytics_warehouse"
    POSTGRES_USER: str = "analytics_user"
    POSTGRES_PASSWORD: str = "your_secure_password_placeholder"
    POSTGRES_SCHEMA: str = "warehouse"

    # Connection Pool Settings
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800
    DB_ECHO: bool = False

    # Optional direct Database URLs (overrides individual credentials if provided)
    DATABASE_URL: Union[str, None] = None
    ASYNC_DATABASE_URL: Union[str, None] = None

    @property
    def sync_database_url(self) -> str:
        """Returns synchronous PostgreSQL connection URL with psycopg3 driver."""
        if self.DATABASE_URL:
            if self.DATABASE_URL.startswith("postgresql+"):
                return self.DATABASE_URL
            return self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg://")
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def async_database_url(self) -> str:
        """Returns asynchronous PostgreSQL connection URL with asyncpg driver."""
        if self.ASYNC_DATABASE_URL:
            return self.ASYNC_DATABASE_URL
        if self.DATABASE_URL:
            if "postgresql+asyncpg://" in self.DATABASE_URL:
                return self.DATABASE_URL
            return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://").replace(
                "postgresql+psycopg://", "postgresql+asyncpg://"
            )
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # ETL & Pipeline Paths
    DATA_RAW_DIR: str = "data/raw"
    DATA_STAGING_DIR: str = "data/staging"
    DATA_PROCESSED_DIR: str = "data/processed"
    DATA_REJECTED_DIR: str = "data/rejected"
    DATA_SAMPLE_DIR: str = "data/sample"

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )


# Instantiate singleton settings
settings = Settings()
