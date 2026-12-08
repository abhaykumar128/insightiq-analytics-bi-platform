"""Backend Service Layer for the Predictive Analytics & Machine Learning Engine."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import BackgroundTasks, HTTPException, status

from app.core.logging import get_logger
from machine_learning.anomaly_detection import detect_business_anomalies
from machine_learning.data_access import WarehouseReader
from machine_learning.forecasting.predict import generate_forecasts
from machine_learning.monitoring import compute_drift_report
from machine_learning.pipelines import MLOrchestrator
from machine_learning.preprocessing import prepare_continuous_daily_series
from machine_learning.registry import ModelRegistry

logger = get_logger(__name__)


class MLService:
    """Coordinates non-blocking ML training jobs, forecasting, anomalies, SHAP, and monitoring."""

    def __init__(self) -> None:
        self.orchestrator = MLOrchestrator()
        self.registry = ModelRegistry()

    def trigger_training(
        self,
        target_metric: str,
        horizon_days: int,
        force_retrain: bool,
        trigger_source: str,
        background_tasks: BackgroundTasks,
    ) -> Dict[str, Any]:
        job_id = f"job-{uuid.uuid4().hex[:10]}"
        initial_state = {
            "job_id": job_id,
            "target_metric": target_metric,
            "horizon_days": horizon_days,
            "trigger_source": trigger_source,
            "status": "queued",
            "progress_pct": 0.0,
            "current_stage": "Queued for background ML worker",
            "started_at": datetime.now(timezone.utc).isoformat(),
        }
        self.registry.record_training_run(job_id, initial_state)
        background_tasks.add_task(
            self.orchestrator.run_training_pipeline,
            target_metric=target_metric,
            horizon_days=horizon_days,
            force_retrain=force_retrain,
            trigger_source=trigger_source,
            job_id=job_id,
        )
        logger.info("Scheduled ML training job %s for target=%s", job_id, target_metric)
        return initial_state

    def get_training_job(self, job_id: str) -> Dict[str, Any]:
        job = self.registry.get_training_run(job_id)
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Training job '{job_id}' not found.",
            )
        return job

    def list_models(self) -> List[Dict[str, Any]]:
        return self.registry.list_models()

    def get_model_metrics(self, model_id: str) -> Dict[str, Any]:
        model = self.registry.get_model(model_id)
        if not model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model '{model_id}' not found in registry.",
            )
        return {
            "model_id": model["model_id"],
            "model_name": model["model_name"],
            "model_type": model["model_type"],
            "model_version": model["model_version"],
            "target_metric": model["target_metric"],
            "dataset_fingerprint": model["dataset_fingerprint"],
            "is_active": model["is_active"],
            "val_metrics": model.get("val_metrics", {}),
            "test_metrics": model.get("test_metrics", {}),
            "backtest_metrics": model.get("backtest_metrics", {}),
            "hyperparameters": model.get("hyperparameters", {}),
            "global_shap": model.get("global_shap", []),
        }

    def get_forecasts(
        self,
        target_metric: str = "revenue",
        horizon_days: int = 30,
        dimension_type: str = "global",
        dimension_value: str = "ALL",
        model_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        if horizon_days not in (7, 14, 30, 90):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="horizon_days must be one of 7, 14, 30, or 90.",
            )

        models = [m for m in self.registry.list_models() if m.get("target_metric") == target_metric]
        if not models:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No trained models found for target_metric='{target_metric}'. Trigger /api/v1/ml/train first.",
            )

        selected_model = None
        if model_type:
            matches = [m for m in models if m.get("model_type") == model_type]
            if matches:
                selected_model = matches[0]
        if selected_model is None:
            selected_model = self.registry.get_active_model(target_metric) or models[0]

        cache_key = f"{target_metric}:{horizon_days}:{dimension_type}:{dimension_value}:{selected_model['model_type']}"
        cached = self.registry.get_forecasts(cache_key)
        if cached:
            return cached

        try:
            result = generate_forecasts(
                model_entry=selected_model,
                target_metric=target_metric,
                horizon_days=horizon_days,
                dimension_type=dimension_type,
                dimension_value=dimension_value,
            )
            self.registry.save_forecasts(cache_key, result)
            return result
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    def run_anomaly_detection(self, limit: int = 25) -> Dict[str, Any]:
        res = detect_business_anomalies(limit=limit)
        self.registry.save_anomalies(res)
        return res

    def list_anomalies(self, severity: Optional[str] = None) -> Dict[str, Any]:
        cached = self.registry.get_anomalies()
        if not cached:
            cached = self.run_anomaly_detection(limit=25)
        anomalies = cached.get("anomalies", [])
        if severity:
            anomalies = [a for a in anomalies if a.get("severity", "").lower() == severity.lower()]
        return {
            "data_source": cached.get("data_source", "olist_reference_mirror"),
            "detected_at": cached.get("detected_at"),
            "total_anomalies": len(anomalies),
            "severity_counts": cached.get("severity_counts", {}),
            "anomalies": anomalies,
        }

    def get_anomaly(self, anomaly_id: str) -> Dict[str, Any]:
        cached = self.registry.get_anomalies()
        for a in cached.get("anomalies", []):
            if a["anomaly_id"] == anomaly_id:
                return a
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Anomaly '{anomaly_id}' not found.")

    def get_anomaly_investigation(self, anomaly_id: str) -> Dict[str, Any]:
        cached = self.registry.get_anomalies()
        inv = cached.get("investigations", {}).get(anomaly_id)
        if not inv:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Investigation for anomaly '{anomaly_id}' not found.",
            )
        return inv

    def get_explainability(self, prediction_id: str) -> Dict[str, Any]:
        if prediction_id == "global":
            active = self.registry.get_active_model("revenue")
            xgb_models = [m for m in self.registry.list_models() if m.get("model_type") == "xgboost"]
            target = xgb_models[0] if xgb_models else active
            if not target:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No trained XGBoost model available.")
            return {
                "scope": "global",
                "model_id": target["model_id"],
                "model_name": target["model_name"],
                "global_importance": target.get("global_shap", []),
                "disclaimer": (
                    "SHAP values quantify feature contribution to model predictions relative to the training baseline; "
                    "they reflect learned statistical associations and do not prove causation."
                ),
            }

        exp = self.registry.get_prediction_explanation(prediction_id)
        if not exp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"SHAP explanation for prediction '{prediction_id}' not found.",
            )
        return {"scope": "local", "prediction_id": prediction_id, **exp}

    def get_monitoring_status(self) -> Dict[str, Any]:
        runs = self.registry.list_training_runs(limit=15)
        drift_reports = self.registry.get_drift_reports()
        if not drift_reports:
            reader = WarehouseReader()
            raw_df, _ = reader.load_daily_business_metrics()
            clean_df = prepare_continuous_daily_series(raw_df)
            active = self.registry.get_active_model("revenue")
            drift = compute_drift_report(clean_df, model_id=active["model_id"] if active else "unregistered")
            self.registry.save_drift_report(drift)
            drift_reports = [drift]

        return {
            "active_revenue_model": self.registry.get_active_model("revenue"),
            "active_orders_model": self.registry.get_active_model("orders"),
            "training_runs": runs,
            "drift_reports": drift_reports,
        }

    def rollback(self, target_metric: str, model_id: str) -> Dict[str, Any]:
        try:
            return self.registry.rollback_model(target_metric, model_id)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
