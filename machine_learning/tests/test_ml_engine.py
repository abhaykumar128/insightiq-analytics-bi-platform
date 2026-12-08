"""Comprehensive Automated Tests for the Predictive Analytics & ML Engine."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from fastapi.testclient import TestClient
from app.main import app

from machine_learning.anomaly_detection import (
    IsolationForestDetector,
    RollingStatisticalDetector,
    detect_business_anomalies,
)
from machine_learning.data_access import WarehouseReader
from machine_learning.evaluation.metrics import chronological_split, compute_regression_metrics
from machine_learning.feature_engineering import FEATURE_COLUMNS, build_forecasting_features
from machine_learning.forecasting.baseline import SeasonalNaiveForecaster
from machine_learning.forecasting.xgboost_model import XGBoostForecaster
from machine_learning.monitoring import compute_drift_report
from machine_learning.pipelines import MLOrchestrator
from machine_learning.preprocessing import prepare_continuous_daily_series
from machine_learning.registry import ModelRegistry


def _get_clean_daily() -> pd.DataFrame:
    raw, _ = WarehouseReader().load_daily_business_metrics()
    return prepare_continuous_daily_series(raw, date_col="metric_date")


def test_feature_engineering_no_future_data_leakage():
    """Perturbing future target values must NOT alter features for earlier dates."""
    df = _get_clean_daily().head(120).copy()
    feat_original = build_forecasting_features(df, target_col="total_revenue", drop_na=True)

    df_perturbed = df.copy()
    df_perturbed.loc[df_perturbed.index[-10:], "total_revenue"] = 9_999_999.0
    feat_perturbed = build_forecasting_features(df_perturbed, target_col="total_revenue", drop_na=True)

    # All rows prior to the perturbation index must have identical features
    cutoff_date = pd.to_datetime(df.iloc[-10]["metric_date"])
    orig_early = feat_original[feat_original["metric_date"] < cutoff_date][FEATURE_COLUMNS].reset_index(drop=True)
    pert_early = feat_perturbed[feat_perturbed["metric_date"] < cutoff_date][FEATURE_COLUMNS].reset_index(drop=True)
    pd.testing.assert_frame_equal(orig_early, pert_early)


def test_chronological_split_preserves_temporal_order():
    """Validation and test splits must strictly follow training dates without shuffling."""
    df = _get_clean_daily()
    train_df, val_df, test_df = chronological_split(df, val_days=30, test_days=30)

    assert len(val_df) == 30
    assert len(test_df) == 30
    assert train_df["metric_date"].max() < val_df["metric_date"].min()
    assert val_df["metric_date"].max() < test_df["metric_date"].min()


def test_xgboost_training_and_recursive_prediction():
    """XGBoost trains cleanly on chronological features and produces non-negative forecasts."""
    df = _get_clean_daily()
    feat_df = build_forecasting_features(df, target_col="total_revenue", drop_na=True)
    train_df, val_df, test_df = chronological_split(feat_df, val_days=30, test_days=30)

    xgb = XGBoostForecaster()
    tuning = xgb.fit_with_tuning(
        train_df[FEATURE_COLUMNS],
        train_df["total_revenue"],
        val_df[FEATURE_COLUMNS],
        val_df["total_revenue"],
    )
    assert "best_params" in tuning

    preds = xgb.predict(test_df[FEATURE_COLUMNS])
    assert len(preds) == len(test_df)
    assert np.all(preds >= 0.0)

    metrics = compute_regression_metrics(test_df["total_revenue"].values, preds)
    assert metrics["mae"] > 0 and metrics["rmse"] >= metrics["mae"]

    rollout = xgb.predict_recursive(
        last_date=pd.Timestamp(df["metric_date"].max()),
        history_targets=df["total_revenue"].astype(float).tolist(),
        horizon=7,
        history_orders=df["total_orders"].astype(float).tolist(),
    )
    assert len(rollout) == 7
    assert all(p["predicted_value"] >= 0.0 for p in rollout)


def test_anomaly_detection_and_investigation():
    """Detects planted anomalies and builds dimensional investigation reports with causal disclaimer."""
    df = _get_clean_daily()
    stat_res = RollingStatisticalDetector(window=28).detect_metric(df, "total_revenue")
    assert len(stat_res) > 0

    if_det = IsolationForestDetector(contamination=0.04).fit(df)
    scored = if_det.score(df)
    assert int(scored["is_anomaly"].sum()) > 0

    full_res = detect_business_anomalies(limit=10)
    assert full_res["total_anomalies"] > 0
    first_id = full_res["anomalies"][0]["anomaly_id"]
    inv = full_res["investigations"][first_id]
    assert "causal_disclaimer" in inv
    assert len(inv["recommended_actions"]) > 0


def test_drift_detection_and_failed_training_recovery(tmp_path):
    """Drift detector computes PSI and failed training preserves the previous active model."""
    df = _get_clean_daily()
    drift = compute_drift_report(df, model_id="test_model")
    assert "drift_score" in drift
    assert "total_revenue" in drift["feature_drift_details"]

    reg = ModelRegistry(store_path=tmp_path / "reg.json")
    reg.register_and_maybe_promote(
        {
            "target_metric": "revenue",
            "best_model_id": "m1",
            "dataset_fingerprint": "fp1",
            "data_source": "test",
            "history_days": 100,
            "models": [
                {
                    "model_id": "m1",
                    "model_name": "Baseline",
                    "model_type": "statistical_baseline",
                    "model_version": "v1",
                    "artifact_path": "none",
                    "val_metrics": {"mae": 100.0, "rmse": 120.0, "wape": 5.0},
                    "test_metrics": {"mae": 110.0, "rmse": 130.0, "wape": 5.2},
                }
            ],
        }
    )

    # Simulate failed training pipeline; active model must remain m1
    orch = MLOrchestrator()
    orch.registry = reg

    def _boom():
        raise RuntimeError("Simulated DB failure")

    orch.reader.load_daily_business_metrics = _boom  # type: ignore[method-assign]
    job = orch.run_training_pipeline(target_metric="revenue", force_retrain=True)
    assert job["status"] == "failed"
    assert reg.get_active_model("revenue")["model_id"] == "m1"


def test_fastapi_ml_endpoints():
    """Validates all /api/v1/ml/* FastAPI endpoints using TestClient."""
    client = TestClient(app)

    models_resp = client.get("/api/v1/ml/models")
    assert models_resp.status_code == 200
    assert len(models_resp.json()) >= 2

    fc_resp = client.get("/api/v1/ml/forecasts?target_metric=revenue&horizon_days=30")
    assert fc_resp.status_code == 200
    fc_data = fc_resp.json()
    assert len(fc_data["forecasts"]) == 30
    assert len(fc_data["historical"]) > 0

    anom_resp = client.get("/api/v1/ml/anomalies")
    assert anom_resp.status_code == 200
    anom_list = anom_resp.json()["anomalies"]
    assert len(anom_list) > 0

    inv_resp = client.get(f"/api/v1/ml/anomalies/{anom_list[0]['anomaly_id']}/investigation")
    assert inv_resp.status_code == 200
    assert "contributing_factors" in inv_resp.json()

    exp_resp = client.get("/api/v1/ml/explainability/global")
    assert exp_resp.status_code == 200
    assert len(exp_resp.json()["global_importance"]) > 0

    mon_resp = client.get("/api/v1/ml/monitoring")
    assert mon_resp.status_code == 200
    assert "drift_reports" in mon_resp.json()
