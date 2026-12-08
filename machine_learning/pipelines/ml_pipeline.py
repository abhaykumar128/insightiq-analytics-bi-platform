"""End-to-End ML Orchestration Pipeline (Train, Evaluate, Register, Forecast, Detect, Drift)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional
import uuid

from machine_learning.anomaly_detection import detect_business_anomalies, train_anomaly_detectors
from machine_learning.data_access import WarehouseReader
from machine_learning.forecasting.predict import generate_forecasts
from machine_learning.forecasting.train import train_forecasting_suite
from machine_learning.monitoring import compute_drift_report
from machine_learning.preprocessing import compute_dataset_fingerprint, prepare_continuous_daily_series
from machine_learning.registry import ModelRegistry


class MLOrchestrator:
    """Coordinates training, retraining guards, forecasting, anomaly detection, and drift monitoring."""

    def __init__(self) -> None:
        self.registry = ModelRegistry()
        self.reader = WarehouseReader()

    def run_training_pipeline(
        self,
        target_metric: str = "revenue",
        horizon_days: int = 30,
        force_retrain: bool = False,
        trigger_source: str = "manual",
        job_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        job_id = job_id or f"job-{uuid.uuid4().hex[:10]}"
        started_at = datetime.now(timezone.utc).isoformat()

        self.registry.record_training_run(
            job_id,
            {
                "job_id": job_id,
                "target_metric": target_metric,
                "horizon_days": horizon_days,
                "trigger_source": trigger_source,
                "status": "running",
                "progress_pct": 10.0,
                "current_stage": "Loading validated warehouse data",
                "started_at": started_at,
            },
        )

        try:
            raw_df, _ = self.reader.load_daily_business_metrics()
            clean_df = prepare_continuous_daily_series(raw_df)
            fp = compute_dataset_fingerprint(clean_df)
            prev_fp = self.registry.get_latest_fingerprint(target_metric)

            if not force_retrain and prev_fp == fp:
                skipped_payload = {
                    "job_id": job_id,
                    "target_metric": target_metric,
                    "horizon_days": horizon_days,
                    "trigger_source": trigger_source,
                    "status": "skipped",
                    "progress_pct": 100.0,
                    "current_stage": "Dataset unchanged; skipped redundant retraining",
                    "dataset_fingerprint": fp,
                    "started_at": started_at,
                    "completed_at": datetime.now(timezone.utc).isoformat(),
                }
                self.registry.record_training_run(job_id, skipped_payload)
                return skipped_payload

            self.registry.record_training_run(
                job_id,
                {
                    "job_id": job_id,
                    "target_metric": target_metric,
                    "horizon_days": horizon_days,
                    "trigger_source": trigger_source,
                    "status": "running",
                    "progress_pct": 45.0,
                    "current_stage": "Training Baseline, XGBoost, and LSTM models",
                    "started_at": started_at,
                },
            )

            train_res = train_forecasting_suite(target_metric=target_metric, horizon_days=horizon_days)
            promo_res = self.registry.register_and_maybe_promote(train_res)

            # Generate & cache default forecast horizons for the active model
            active_model = self.registry.get_active_model(target_metric)
            if active_model:
                for h in [7, 14, 30, 90]:
                    try:
                        fc = generate_forecasts(active_model, target_metric=target_metric, horizon_days=h)
                        self.registry.save_forecasts(f"{target_metric}:{h}:global:ALL:{active_model['model_type']}", fc)
                    except ValueError:
                        pass

                drift = compute_drift_report(clean_df, model_id=active_model["model_id"])
                self.registry.save_drift_report(drift)

            # Also refresh anomaly detectors & detections
            train_anomaly_detectors()
            anom_res = detect_business_anomalies(limit=25)
            self.registry.save_anomalies(anom_res)

            done_payload = {
                "job_id": job_id,
                "run_id": train_res["run_id"],
                "target_metric": target_metric,
                "horizon_days": horizon_days,
                "trigger_source": trigger_source,
                "status": "completed",
                "progress_pct": 100.0,
                "current_stage": "Completed, evaluated, and registered",
                "best_model_id": train_res["best_model_id"],
                "promoted": promo_res["promoted"],
                "dataset_fingerprint": fp,
                "started_at": started_at,
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }
            self.registry.record_training_run(job_id, done_payload)
            return done_payload

        except Exception as exc:
            # Failed training recovery: preserve previous active model & log failure cleanly
            fail_payload = {
                "job_id": job_id,
                "target_metric": target_metric,
                "horizon_days": horizon_days,
                "trigger_source": trigger_source,
                "status": "failed",
                "progress_pct": 0.0,
                "current_stage": "Failed; previous active model preserved",
                "error_message": str(exc),
                "started_at": started_at,
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }
            self.registry.record_training_run(job_id, fail_payload)
            return fail_payload
