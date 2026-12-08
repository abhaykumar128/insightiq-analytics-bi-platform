"""Forecasting Prediction Generator with Residual Intervals & SHAP Explanations."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid
import numpy as np
import pandas as pd

from machine_learning.config import get_ml_settings
from machine_learning.data_access import WarehouseReader
from machine_learning.explainability import ShapExplainerService
from machine_learning.feature_engineering import FEATURE_COLUMNS
from machine_learning.forecasting.baseline import SeasonalNaiveForecaster
from machine_learning.forecasting.lstm_model import LSTMForecaster
from machine_learning.forecasting.xgboost_model import XGBoostForecaster
from machine_learning.preprocessing import prepare_continuous_daily_series


def generate_forecasts(
    model_entry: Dict[str, Any],
    target_metric: str = "revenue",
    horizon_days: int = 30,
    dimension_type: str = "global",
    dimension_value: str = "ALL",
) -> Dict[str, Any]:
    """Generates future predictions, prediction intervals, and SHAP explanations."""
    settings = get_ml_settings()
    reader = WarehouseReader()
    raw_df, data_source = reader.load_daily_business_metrics()
    clean_df = prepare_continuous_daily_series(raw_df, date_col="metric_date")

    if horizon_days == 90 and len(clean_df) < settings.MIN_HISTORY_FOR_90D_FORECAST:
        raise ValueError(
            f"90-day horizon requires at least {settings.MIN_HISTORY_FOR_90D_FORECAST} days of history; "
            f"only {len(clean_df)} days available."
        )

    target_col = "total_revenue" if target_metric == "revenue" else "total_orders"

    # Scale factor for regional or category slices from validated historical shares
    slice_share = 1.0
    if dimension_type == "category" and dimension_value != "ALL":
        cat_df = reader.load_category_daily_metrics()
        total_cat_rev = float(cat_df["revenue"].sum()) or 1.0
        sub = cat_df[cat_df["category_name"] == dimension_value]
        if not sub.empty:
            slice_share = float(sub["revenue"].sum()) / total_cat_rev
    elif dimension_type == "region" and dimension_value != "ALL":
        reg_df = reader.load_regional_daily_metrics()
        total_reg_rev = float(reg_df["revenue"].sum()) or 1.0
        sub = reg_df[reg_df["customer_state"] == dimension_value]
        if not sub.empty:
            slice_share = float(sub["revenue"].sum()) / total_reg_rev

    clean_df["metric_date"] = pd.to_datetime(clean_df["metric_date"])
    last_date = clean_df["metric_date"].max()
    history_targets = (clean_df[target_col].astype(float) * slice_share).tolist()
    history_orders = clean_df["total_orders"].astype(float).tolist()

    model_type = model_entry["model_type"]
    artifact_path = Path(model_entry["artifact_path"])
    half_width = float(model_entry.get("interval_half_width", 0.0)) * slice_share

    forecast_points: List[Dict[str, Any]] = []
    explanations: Dict[str, Any] = {}

    if model_type == "xgboost" and artifact_path.exists():
        xgb = XGBoostForecaster.load(artifact_path)
        shap_svc = ShapExplainerService(xgb.model, FEATURE_COLUMNS)
        # Predict on global scale then apply slice_share so XGBoost features remain on trained scale
        global_targets = clean_df[target_col].astype(float).tolist()
        raw_preds = xgb.predict_recursive(last_date, global_targets, horizon_days, history_orders)
        for step_idx, item in enumerate(raw_preds):
            pred_id = f"pred-{uuid.uuid4().hex[:10]}"
            pred_val = round(item["predicted_value"] * slice_share, 2)
            # Uncertainty widens moderately with sqrt(horizon)
            step_hw = half_width * np.sqrt(1.0 + step_idx / 14.0)
            lower = round(max(0.0, pred_val - step_hw), 2)
            upper = round(pred_val + step_hw, 2)
            feat_row = pd.DataFrame([item["features"]])[FEATURE_COLUMNS]
            shap_detail = shap_svc.explain_prediction(feat_row, item["predicted_value"])
            explanations[pred_id] = shap_detail
            forecast_points.append(
                {
                    "prediction_id": pred_id,
                    "forecast_date": item["forecast_date"].isoformat(),
                    "predicted_value": pred_val,
                    "lower_bound": lower,
                    "upper_bound": upper,
                    "confidence_level": settings.CONFIDENCE_LEVEL,
                }
            )
    elif model_type == "lstm" and artifact_path.exists():
        lstm = LSTMForecaster.load(artifact_path)
        global_targets = clean_df[target_col].astype(float).tolist()
        raw_preds = lstm.predict_recursive(last_date, global_targets, horizon_days)
        for step_idx, item in enumerate(raw_preds):
            pred_id = f"pred-{uuid.uuid4().hex[:10]}"
            pred_val = round(item["predicted_value"] * slice_share, 2)
            step_hw = half_width * np.sqrt(1.0 + step_idx / 14.0)
            forecast_points.append(
                {
                    "prediction_id": pred_id,
                    "forecast_date": item["forecast_date"].isoformat(),
                    "predicted_value": pred_val,
                    "lower_bound": round(max(0.0, pred_val - step_hw), 2),
                    "upper_bound": round(pred_val + step_hw, 2),
                    "confidence_level": settings.CONFIDENCE_LEVEL,
                }
            )
    else:
        baseline = SeasonalNaiveForecaster(season_length=7).fit(pd.Series(history_targets))
        preds = baseline.predict_horizon(horizon_days)
        for step_idx, val in enumerate(preds):
            pred_id = f"pred-{uuid.uuid4().hex[:10]}"
            pred_val = round(float(val), 2)
            step_hw = half_width * np.sqrt(1.0 + step_idx / 14.0)
            forecast_points.append(
                {
                    "prediction_id": pred_id,
                    "forecast_date": (last_date + pd.Timedelta(days=step_idx + 1)).date().isoformat(),
                    "predicted_value": pred_val,
                    "lower_bound": round(max(0.0, pred_val - step_hw), 2),
                    "upper_bound": round(pred_val + step_hw, 2),
                    "confidence_level": settings.CONFIDENCE_LEVEL,
                }
            )

    # Recent 60 days of actual history for chart continuity (strictly separated from forecasts)
    hist_tail = clean_df.tail(60)
    historical_points = [
        {
            "metric_date": pd.Timestamp(r["metric_date"]).date().isoformat(),
            "actual_value": round(float(r[target_col]) * slice_share, 2),
        }
        for _, r in hist_tail.iterrows()
    ]

    return {
        "model_id": model_entry["model_id"],
        "model_name": model_entry["model_name"],
        "model_type": model_type,
        "target_metric": target_metric,
        "horizon_days": horizon_days,
        "dimension_type": dimension_type,
        "dimension_value": dimension_value,
        "data_source": data_source,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "historical": historical_points,
        "forecasts": forecast_points,
        "explanations": explanations,
    }
