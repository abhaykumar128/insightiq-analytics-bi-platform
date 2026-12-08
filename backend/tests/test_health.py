"""Unit Tests for Health and Diagnostics Endpoints
"""

from unittest.mock import AsyncMock, patch
import pytest


@pytest.mark.asyncio
async def test_root_welcome(async_client):
    """Verifies that GET / returns the application welcome metadata."""
    response = await async_client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "version" in data
    assert data["docs_url"] == "/docs"


@pytest.mark.asyncio
async def test_application_health(async_client):
    """Verifies that GET /health returns status 200 with healthy state."""
    response = await async_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_versioned_health_endpoint(async_client):
    """Verifies that GET /api/v1/health functions identically to root /health."""
    response = await async_client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_database_health_connected(async_client):
    """Verifies that GET /health/database returns status 200 when database responds to ping."""
    mock_db_status = {
        "status": "connected",
        "database": "analytics_warehouse",
        "host": "localhost",
        "port": 5432,
        "latency_ms": 1.25,
        "pool": {"size": 10, "checked_in": 10, "checked_out": 0, "overflow": 0},
    }

    with patch("app.api.routes.health.check_database_connection", new_callable=AsyncMock) as mock_ping:
        mock_ping.return_value = mock_db_status
        response = await async_client.get("/health/database")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "connected"
        assert data["database"] == "analytics_warehouse"
        assert data["latency_ms"] == 1.25


@pytest.mark.asyncio
async def test_database_health_disconnected(async_client):
    """Verifies that GET /health/database returns status 503 when database is unreachable."""
    mock_db_status = {
        "status": "disconnected",
        "database": "analytics_warehouse",
        "host": "localhost",
        "port": 5432,
        "latency_ms": 15.0,
        "error": "ConnectionRefusedError",
        "message": "Connection refused to PostgreSQL host localhost:5432",
    }

    with patch("app.api.routes.health.check_database_connection", new_callable=AsyncMock) as mock_ping:
        mock_ping.return_value = mock_db_status
        response = await async_client.get("/health/database")
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "disconnected"
        assert data["error"] == "ConnectionRefusedError"
