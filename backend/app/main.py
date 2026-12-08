"""FastAPI Application Entrypoint

Initializes the FastAPI application, CORS middleware, lifespan events, routes, and error handling.
"""

import sys
from pathlib import Path

# Ensure root analytics-bi-platform project directory is on sys.path for ETL imports
root_dir = Path(__file__).resolve().parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import register_exception_handlers
from app.database.connection import get_async_engine, close_db_engine
from app.api.router import api_router
from app.api.routes import health

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manages application startup and graceful shutdown lifecycles."""
    # Startup phase
    setup_logging(settings.LOG_LEVEL)
    logger.info("Starting %s v%s in [%s] mode...", settings.PROJECT_NAME, settings.VERSION, settings.ENVIRONMENT)

    # Pre-initialize database engine pool
    try:
        get_async_engine()
        logger.info("Database engine initialized.")
    except Exception as exc:
        logger.warning("Database engine could not be initialized at startup: %s", str(exc))

    yield

    # Shutdown phase
    logger.info("Shutting down %s...", settings.PROJECT_NAME)
    await close_db_engine()
    logger.info("Application shutdown complete.")


def create_application() -> FastAPI:
    """Application factory configuring routes, middleware, and documentation."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description=settings.DESCRIPTION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
        openapi_tags=[
            {"name": "Health & Diagnostics", "description": "System uptime and PostgreSQL database health checks."},
            {"name": "Datasets & Ingestion", "description": "Upload, scan, preview, profile, and stage raw Olist datasets."},
            {"name": "Pipeline Execution", "description": "Trigger asynchronous background ETL runs and monitor execution progress."},
            {"name": "Data Quality & Reliability", "description": "Data reliability audits, completeness/uniqueness/validity scores, and issue logs."},
            {"name": "Analytics & BI Reporting", "description": "Sales trends, customer cohorts, category rankings, delivery SLAs, and regional heatmaps."},
            {"name": "KPI Engine & Catalogue", "description": "Standardized business metric definitions, formulas, and live values."},
            {"name": "Monitoring & Observability", "description": "Execution run logs, audit streams, and system disk/worker status."},
            {"name": "Report Center", "description": "Generate and stream downloadable CSV or JSON business reports."},
        ],
    )

    # 1. Register Global Exception Handlers
    register_exception_handlers(app)

    # 2. Configure CORS with explicit allowed origins
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    # 3. Mount Root Health Endpoints (GET /health and GET /health/database)
    app.include_router(health.router)

    # 4. Mount Versioned API Router (GET /api/v1/...)
    app.include_router(api_router, prefix=settings.API_V1_STR)

    # 5. Root Welcome Route
    @app.get("/", include_in_schema=False)
    async def root_welcome() -> JSONResponse:
        return JSONResponse(
            content={
                "name": settings.PROJECT_NAME,
                "version": settings.VERSION,
                "environment": settings.ENVIRONMENT,
                "status": "online",
                "docs_url": "/docs",
                "redoc_url": "/redoc",
                "health_url": "/health",
                "api_v1_prefix": settings.API_V1_STR,
            }
        )

    return app


# Application Instance
app = create_application()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
