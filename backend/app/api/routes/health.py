"""Health & Diagnostics API Routes

Provides endpoints for application uptime and PostgreSQL warehouse connectivity checks.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Response, status
from app.core.config import settings
from app.database.connection import check_database_connection
from app.schemas.health import (
    ApplicationHealthResponse,
    DatabaseHealthResponse,
)

router = APIRouter(prefix="", tags=["Health & Diagnostics"])


@router.get(
    "/health",
    response_model=ApplicationHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Application Health Check",
    description="Returns the operational status, current version, and active environment of the API.",
)
async def get_application_health() -> ApplicationHealthResponse:
    """Verifies that the web server is running and responsive."""
    return ApplicationHealthResponse(
        status="healthy",
        app_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(timezone.utc),
    )


@router.get(
    "/health/database",
    response_model=DatabaseHealthResponse,
    summary="Database Connectivity Health Check",
    description="Probes the PostgreSQL warehouse connection pool and executes a ping query to verify database health.",
)
async def get_database_health(response: Response) -> DatabaseHealthResponse:
    """Checks PostgreSQL warehouse connectivity and latency."""
    db_result = await check_database_connection()

    # If database is disconnected or degraded, set HTTP 503 status code
    if db_result.get("status") == "disconnected":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return DatabaseHealthResponse(
        status=db_result.get("status", "disconnected"),
        database=db_result.get("database", settings.POSTGRES_DB),
        host=db_result.get("host"),
        port=db_result.get("port"),
        latency_ms=db_result.get("latency_ms"),
        pool=db_result.get("pool"),
        message=db_result.get("message"),
        error=db_result.get("error"),
        timestamp=datetime.now(timezone.utc),
    )
