"""Database Connection Management Module

Manages SQLAlchemy 2.0 async engine, connection pool lifecycle, and health diagnostics.
"""

import time
from typing import Any, Dict, Optional
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    create_async_engine,
)
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Global async engine singleton
async_engine: Optional[AsyncEngine] = None


def get_async_engine() -> AsyncEngine:
    """Returns or creates the singleton SQLAlchemy async engine."""
    global async_engine
    if async_engine is None:
        async_engine = create_async_engine(
            settings.async_database_url,
            pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_MAX_OVERFLOW,
            pool_timeout=settings.DB_POOL_TIMEOUT,
            pool_recycle=settings.DB_POOL_RECYCLE,
            pool_pre_ping=True,
            echo=settings.DB_ECHO,
        )
        logger.info(
            "Created SQLAlchemy async engine for database: %s at %s:%s",
            settings.POSTGRES_DB,
            settings.POSTGRES_HOST,
            settings.POSTGRES_PORT,
        )
    return async_engine


async def close_db_engine() -> None:
    """Disposes and cleans up the engine connection pool gracefully on shutdown."""
    global async_engine
    if async_engine is not None:
        logger.info("Disposing database connection pool...")
        await async_engine.dispose()
        async_engine = None
        logger.info("Database connection pool closed.")


async def check_database_connection() -> Dict[str, Any]:
    """Probes PostgreSQL database health by executing a ping query (SELECT 1).

    Returns detailed diagnostic dictionary including latency, pool status, and error messages.
    """
    start_time = time.perf_counter()
    try:
        engine = get_async_engine()
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1 AS ping;"))
            row = result.scalar()
            latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

            if row == 1:
                pool = engine.pool
                return {
                    "status": "connected",
                    "database": settings.POSTGRES_DB,
                    "host": settings.POSTGRES_HOST,
                    "port": settings.POSTGRES_PORT,
                    "latency_ms": latency_ms,
                    "pool": {
                        "size": pool.size() if hasattr(pool, "size") else settings.DB_POOL_SIZE,
                        "checked_in": pool.checkedin() if hasattr(pool, "checkedin") else 0,
                        "checked_out": pool.checkedout() if hasattr(pool, "checkedout") else 0,
                        "overflow": pool.overflow() if hasattr(pool, "overflow") else 0,
                    },
                }
            else:
                return {
                    "status": "degraded",
                    "database": settings.POSTGRES_DB,
                    "latency_ms": latency_ms,
                    "message": "Unexpected ping response from database.",
                }

    except Exception as exc:
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        logger.warning("Database connectivity check failed: %s", str(exc))
        return {
            "status": "disconnected",
            "database": settings.POSTGRES_DB,
            "host": settings.POSTGRES_HOST,
            "port": settings.POSTGRES_PORT,
            "latency_ms": latency_ms,
            "error": exc.__class__.__name__,
            "message": str(exc),
        }
