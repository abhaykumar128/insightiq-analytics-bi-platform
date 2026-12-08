"""Pipeline Monitoring & System Observability API Routes

Endpoints:
GET /api/v1/monitoring/runs
GET /api/v1/monitoring/logs
GET /api/v1/monitoring/system-status
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Query

from app.database.connection import check_database_connection
from app.schemas.pipeline import (
    PipelineLogEntry,
    PipelineRunResponse,
    SystemStatusResponse,
)
from app.services.pipeline_service import PipelineService
from etl.config import DATA_DIR

router = APIRouter(prefix="/monitoring", tags=["Monitoring & Observability"])
pipeline_service = PipelineService()


@router.get(
    "/runs",
    response_model=List[PipelineRunResponse],
    summary="List Pipeline Execution Runs",
    description="Returns detailed batch execution history, duration, throughput, and error logs.",
)
async def get_monitoring_runs(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> List[PipelineRunResponse]:
    return pipeline_service.list_pipeline_runs(limit=limit, offset=offset)


@router.get(
    "/logs",
    response_model=List[PipelineLogEntry],
    summary="Get Pipeline Execution Logs",
    description="Retrieves structured execution log stream, filterable by run ID.",
)
async def get_monitoring_logs(
    run_id: Optional[str] = Query(None, description="Filter logs for a specific run ID"),
    limit: int = Query(default=100, ge=1, le=1000),
) -> List[PipelineLogEntry]:
    return pipeline_service.get_pipeline_logs(run_id=run_id, limit=limit)


@router.get(
    "/system-status",
    response_model=SystemStatusResponse,
    summary="System & Database Health Overview",
    description="Monitors live database connectivity, disk consumption in data/, and active background worker tasks.",
)
async def get_system_status() -> SystemStatusResponse:
    db_check = await check_database_connection()
    is_db_connected = db_check.get("status") == "connected"

    # Calculate total size of data directory
    total_bytes = 0
    if DATA_DIR.exists():
        for f in DATA_DIR.rglob("*"):
            if f.is_file():
                total_bytes += f.stat().st_size
    size_mb = round(total_bytes / (1024 * 1024), 2)

    return SystemStatusResponse(
        status="operational" if is_db_connected else "degraded",
        database_connected=is_db_connected,
        active_runs_count=len([r for r in pipeline_service._recent_runs.values() if r["status"] == "RUNNING"]),
        data_directory_size_mb=size_mb,
        timestamp=datetime.now(timezone.utc),
    )
