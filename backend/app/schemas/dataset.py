"""Dataset & Ingestion Schemas
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DatasetMetadata(BaseModel):
    """Metadata describing a registered or uploaded dataset."""
    id: str = Field(description="Unique dataset key, e.g. 'orders', 'customers'")
    file_name: str
    file_path: str
    exists_on_disk: bool
    size_bytes: Optional[int] = None
    size_formatted: Optional[str] = None
    checksum: Optional[str] = None
    expected_columns: List[str]
    staging_table: str
    primary_key: List[str]
    total_records: Optional[int] = None
    last_ingested_at: Optional[datetime] = None


class DatasetPreview(BaseModel):
    """Tabular preview of the dataset rows and columns."""
    dataset_id: str
    columns: List[str]
    total_preview_rows: int
    rows: List[Dict[str, Any]]


class DatasetProfileResponse(BaseModel):
    """Detailed statistical profile of the dataset."""
    dataset_id: str
    total_rows: int
    total_columns: int
    memory_usage_mb: float
    columns: Dict[str, Any]


class DatasetUploadResponse(BaseModel):
    """Response returned upon successful file upload."""
    dataset_id: str
    file_name: str
    size_bytes: int
    message: str
    checksum: str
