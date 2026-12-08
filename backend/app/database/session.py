"""SQLAlchemy Session Management Module

Provides async session factory, dependency injection for route handlers, and base model.
"""

from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.orm import declarative_base
from app.database.connection import get_async_engine
from app.core.logging import get_logger

logger = get_logger(__name__)

# Base class for SQLAlchemy ORM models
Base = declarative_base()

# Async session factory
_async_session_maker = None


def get_session_maker() -> async_sessionmaker[AsyncSession]:
    """Returns the singleton session maker bound to the async engine."""
    global _async_session_maker
    if _async_session_maker is None:
        engine = get_async_engine()
        _async_session_maker = async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    return _async_session_maker


async def get_db_session() -> AsyncGenerator[Optional[AsyncSession], None]:
    """FastAPI dependency yielding an isolated AsyncSession per request.

    Automatically handles transaction commit or rollback on exceptions.
    Yields None gracefully in offline/testing mode when database is unavailable.
    """
    try:
        session_maker = get_session_maker()
    except Exception as exc:
        logger.warning("Database engine/driver unavailable (%s); operating in offline repository mode.", exc)
        yield None
        return

    try:
        async with session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    except Exception as exc:
        logger.warning("Database connection failed (%s); operating in offline repository mode.", exc)
        yield None
