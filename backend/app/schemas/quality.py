"""Data Quality Schemas
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class QualityCategoryScore(BaseModel):
    category: str
    score: float
    weight: float
    status: str


class QualityCheckItem(BaseModel):
    category: str
    check_name: str
    status: str = Field(description="PASSED, FAILED, WARNING, or NOT_APPLICABLE")
    failed_count: int
    score: float
    message: str


class QualitySummaryResponse(BaseModel):
    """Platform-wide data reliability score and category breakdown."""
    overall_quality_score: float
    total_checks_evaluated: int
    passed_checks: int
    failed_checks: int
    warnings: int
    category_scores: Dict[str, float]
    weights: Dict[str, float]
    evaluation_timestamp: datetime


class QualityIssueItem(BaseModel):
    """Specific failing assertion or data contract violation."""
    dataset_name: str
    category: str
    check_name: str
    status: str
    failed_records_count: int
    message: str
