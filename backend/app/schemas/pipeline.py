"""Pipeline Execution & Monitoring Schemas
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PipelineRunTrigger(BaseModel):
    """Payload to trigger an ETL pipeline execution."""
    mode: str = Field(default="full", description="'full', 'dataset', 'validate', or 'reprocess'")
    dataset: Optional[str] = Field(default=None, description="Specific dataset key if mode is 'dataset'")
    force: bool = Field(default=False, description="Force re-extraction and load even if checksum unchanged")


class PipelineRunResponse(BaseModel):
    """Details of a single ETL execution run."""
    run_id: str
    pipeline_name: str
    status: str = Field(description="PENDING, RUNNING, SUCCESS, FAILED, or PARTIAL_SUCCESS")
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    records_extracted: int = 0
    records_loaded: int = 0
    records_rejected: int = 0
    error_message: Optional[str] = None
    triggered_by: str = "api"
    execution_metadata: Optional[Dict[str, Any]] = None


class PipelineLogEntry(BaseModel):
    """Individual structured log emitted by a pipeline run."""
    log_id: Optional[int] = None
    run_id: str
    timestamp: datetime
    log_level: str
    component: str
    message: str
    details: Optional[Dict[str, Any]] = None


class SystemStatusResponse(BaseModel):
    """Overall system and worker operational status."""
    status: str = "operational"
    database_connected: bool
    active_runs_count: int
    data_directory_size_mb: float
    timestamp: datetime
