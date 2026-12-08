"""Centralized Exception Handling Module

Defines domain exceptions and global FastAPI exception handlers.
"""

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError


class AppException(Exception):
    """Base application exception for all domain errors."""

    def __init__(
        self,
        message: str,
        error_code: str = "INTERNAL_SERVER_ERROR",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}


class DatabaseConnectionException(AppException):
    """Raised when the PostgreSQL warehouse is unreachable."""

    def __init__(self, message: str = "Database connection failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="DATABASE_UNAVAILABLE",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details,
        )


class EntityNotFoundException(AppException):
    """Raised when a requested resource does not exist."""

    def __init__(self, entity_name: str, entity_id: Any):
        super().__init__(
            message=f"{entity_name} with identifier '{entity_id}' was not found.",
            error_code="RESOURCE_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
            details={"entity_name": entity_name, "entity_id": str(entity_id)},
        )


class DataQualityException(AppException):
    """Raised when data contracts or quality assertions are violated."""

    def __init__(self, message: str, failed_rules: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="DATA_QUALITY_VIOLATION",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details={"failed_rules": failed_rules or {}},
        )


def register_exception_handlers(app: FastAPI) -> None:
    """Registers centralized global exception handlers with the FastAPI app."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status": "error",
                "error_code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "path": request.url.path,
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "status": "error",
                "error_code": "REQUEST_VALIDATION_ERROR",
                "message": "Invalid request parameters or payload format.",
                "details": {"errors": exc.errors()},
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "path": request.url.path,
            },
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "error_code": "DATABASE_ERROR",
                "message": "An internal database error occurred while executing the query.",
                "details": {"error_type": exc.__class__.__name__},
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "path": request.url.path,
            },
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "error_code": "UNHANDLED_EXCEPTION",
                "message": "An unexpected error occurred processing your request.",
                "details": {"error_type": exc.__class__.__name__, "error_detail": str(exc)},
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "path": request.url.path,
            },
        )
