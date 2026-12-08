"""Pytest Test Configuration and Fixtures

Provides test clients and environment overrides for unit and integration testing.
"""

import os
import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.core.config import settings

# Force testing environment during test execution
os.environ["ENVIRONMENT"] = "testing"
settings.ENVIRONMENT = "testing"


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def async_client():
    """Asynchronous HTTP test client bound to the FastAPI application via ASGITransport."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
