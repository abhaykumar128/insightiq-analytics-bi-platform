"""Health & Diagnostics Schemas

Defines Pydantic response models for system and database health endpoints.
"""

from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class ApplicationHealthResponse(BaseModel):
    """Payload for GET /health endpoint."""

    status: str = Field(example="healthy", description="Application status: healthy or degraded")
    app_name: str = Field(example="Analytics Engineering & BI Reporting API")
    version: str = Field(example="1.0.0")
    environment: str = Field(example="development")
    timestamp: datetime = Field(description="Current UTC timestamp")


class DatabasePoolInfo(BaseModel):
    """Database connection pool metrics."""

    size: int
    checked_in: int
    checked_out: int
    overflow: int


class DatabaseHealthResponse(BaseModel):
    """Payload for GET /health/database endpoint."""

    status: str = Field(example="connected", description="Database status: connected, degraded, or disconnected")
    database: str = Field(example="analytics_warehouse")
    host: Optional[str] = Field(default=None, example="localhost")
    port: Optional[int] = Field(default=None, example=5432)
    latency_ms: Optional[float] = Field(default=None, example=2.45, description="Ping query latency in milliseconds")
    pool: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime = Field(description="Current UTC timestamp")
