"""Unit Tests for Backend Configuration Module
"""

import pytest
from app.core.config import Settings


def test_default_settings():
    """Verifies that default settings load with expected values."""
    s = Settings()
    assert s.PROJECT_NAME == "Analytics Engineering & BI Reporting API"
    assert s.VERSION == "1.0.0"
    assert s.POSTGRES_DB == "analytics_warehouse"
    assert s.POSTGRES_PORT == 5432
    assert s.API_V1_STR == "/api/v1"


def test_cors_origins_parsing():
    """Verifies string-delimited and JSON CORS origin parsing."""
    # Test comma-separated string
    s1 = Settings(CORS_ORIGINS="http://localhost:3000,http://example.com")
    assert s1.CORS_ORIGINS == ["http://localhost:3000", "http://example.com"]

    # Test list format
    s2 = Settings(CORS_ORIGINS=["http://custom-domain.com"])
    assert s2.CORS_ORIGINS == ["http://custom-domain.com"]


def test_database_url_assembly():
    """Verifies dynamic construction of sync and async PostgreSQL database URLs."""
    s = Settings(
        POSTGRES_USER="test_user",
        POSTGRES_PASSWORD="test_password",
        POSTGRES_HOST="db.internal",
        POSTGRES_PORT=5433,
        POSTGRES_DB="test_warehouse",
    )
    assert s.sync_database_url == "postgresql+psycopg://test_user:test_password@db.internal:5433/test_warehouse"
    assert s.async_database_url == "postgresql+asyncpg://test_user:test_password@db.internal:5433/test_warehouse"
