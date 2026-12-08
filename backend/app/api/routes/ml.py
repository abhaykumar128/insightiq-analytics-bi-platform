"""Machine Learning, Forecasting, Anomaly Detection, Explainability, and MLOps API Routes."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query, status

from app.core.config import settings
from app.schemas.ml import AnomalyDetectRequest, ModelSummaryResponse, RollbackRequest, TrainRequest, TrainingJobResponse
from app.services.ml_service import MLService

router = APIRouter(prefix="/ml", tags=["AI & Predictive Analytics"])
ml_service = MLService()


def verify_ml_operator(x_api_key: Optional[str] = Header(default=None)) -> None:
    """Lightweight authorization guard for mutating MLOps endpoints in production mode."""
    if settings.ENVIRONMENT == "production" and x_api_key != settings.SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Valid X-API-Key header required for ML training operations in production.",
        )


@router.post("/train", response_model=TrainingJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def train_models(
    payload: TrainRequest,
    background_tasks: BackgroundTasks,
    _: None = Depends(verify_ml_operator),
) -> Dict[str, Any]:
    return ml_service.trigger_training(
        target_metric=payload.target_metric,
        horizon_days=payload.horizon_days,
        force_retrain=payload.force_retrain,
        trigger_source=payload.trigger_source,
        background_tasks=background_tasks,
    )


@router.post("/retrain", response_model=TrainingJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def retrain_models(
    payload: TrainRequest,
    background_tasks: BackgroundTasks,
    _: None = Depends(verify_ml_operator),
) -> Dict[str, Any]:
    return ml_service.trigger_training(
        target_metric=payload.target_metric,
        horizon_days=payload.horizon_days,
        force_retrain=payload.force_retrain,
        trigger_source="retrain_api",
        background_tasks=background_tasks,
    )


@router.get("/training/{job_id}", response_model=TrainingJobResponse)
async def get_training_status(job_id: str) -> Dict[str, Any]:
    return ml_service.get_training_job(job_id)


@router.get("/models", response_model=List[ModelSummaryResponse])
async def list_models() -> List[Dict[str, Any]]:
    return ml_service.list_models()


@router.get("/models/{model_id}/metrics")
async def get_model_metrics(model_id: str) -> Dict[str, Any]:
    return ml_service.get_model_metrics(model_id)


@router.post("/models/{model_id}/rollback")
async def rollback_model(
    model_id: str,
    payload: RollbackRequest,
    _: None = Depends(verify_ml_operator),
) -> Dict[str, Any]:
    return ml_service.rollback(target_metric=payload.target_metric, model_id=model_id)


@router.get("/forecasts")
async def get_forecasts(
    target_metric: str = Query(default="revenue", pattern="^(revenue|orders)$"),
    horizon_days: int = Query(default=30, ge=7, le=90),
    dimension_type: str = Query(default="global", pattern="^(global|category|region)$"),
    dimension_value: str = Query(default="ALL"),
    model_type: Optional[str] = Query(default=None, pattern="^(statistical_baseline|xgboost|lstm)$"),
) -> Dict[str, Any]:
    return ml_service.get_forecasts(
        target_metric=target_metric,
        horizon_days=horizon_days,
        dimension_type=dimension_type,
        dimension_value=dimension_value,
        model_type=model_type,
    )


@router.post("/anomalies/detect")
async def detect_anomalies(
    payload: AnomalyDetectRequest = AnomalyDetectRequest(),
    _: None = Depends(verify_ml_operator),
) -> Dict[str, Any]:
    return ml_service.run_anomaly_detection(limit=payload.limit)


@router.get("/anomalies")
async def list_anomalies(severity: Optional[str] = Query(default=None)) -> Dict[str, Any]:
    return ml_service.list_anomalies(severity=severity)


@router.get("/anomalies/{anomaly_id}")
async def get_anomaly(anomaly_id: str) -> Dict[str, Any]:
    return ml_service.get_anomaly(anomaly_id)


@router.get("/anomalies/{anomaly_id}/investigation")
async def get_anomaly_investigation(anomaly_id: str) -> Dict[str, Any]:
    return ml_service.get_anomaly_investigation(anomaly_id)


@router.get("/explainability/{prediction_id}")
async def get_explainability(prediction_id: str) -> Dict[str, Any]:
    return ml_service.get_explainability(prediction_id)


@router.get("/monitoring")
async def get_ml_monitoring() -> Dict[str, Any]:
    return ml_service.get_monitoring_status()
