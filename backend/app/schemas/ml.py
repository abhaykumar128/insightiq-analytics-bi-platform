"""Pydantic Schemas for Machine Learning, Forecasting, Anomaly Detection, and MLOps API."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TrainRequest(BaseModel):
    target_metric: str = Field(default="revenue", pattern="^(revenue|orders)$")
    horizon_days: int = Field(default=30, ge=7, le=90)
    force_retrain: bool = Field(default=False)
    trigger_source: str = Field(default="manual")


class TrainingJobResponse(BaseModel):
    job_id: str
    run_id: Optional[str] = None
    target_metric: str
    horizon_days: int
    trigger_source: str
    status: str
    progress_pct: float
    current_stage: Optional[str] = None
    best_model_id: Optional[str] = None
    promoted: Optional[bool] = None
    dataset_fingerprint: Optional[str] = None
    error_message: Optional[str] = None
    started_at: str
    completed_at: Optional[str] = None


class ModelSummaryResponse(BaseModel):
    model_id: str
    model_name: str
    model_type: str
    task_type: str = "forecasting"
    target_metric: str
    model_version: str
    dataset_fingerprint: str
    data_source: Optional[str] = None
    artifact_path: str
    is_active: bool
    status: str
    val_metrics: Dict[str, Any] = Field(default_factory=dict)
    test_metrics: Dict[str, Any] = Field(default_factory=dict)
    backtest_metrics: Dict[str, Any] = Field(default_factory=dict)
    hyperparameters: Dict[str, Any] = Field(default_factory=dict)
    interval_half_width: Optional[float] = None
    registered_at: Optional[str] = None
    promoted_at: Optional[str] = None


class AnomalyDetectRequest(BaseModel):
    limit: int = Field(default=25, ge=1, le=100)


class RollbackRequest(BaseModel):
    target_metric: str = Field(default="revenue", pattern="^(revenue|orders)$")
