"""Predictive Analytics Tool connecting Copilot to the ML Engine (Read-Only)."""

from __future__ import annotations

from typing import Any, Dict, Optional

from machine_learning.forecasting.predict import generate_forecasts
from machine_learning.registry import ModelRegistry


class ForecastTool:
    """Retrieves real predictions, metrics, SHAP explanations, and drift reports from ML Registry."""

    def __init__(self) -> None:
        self.registry = ModelRegistry()

    def get_forecast_bundle(
        self,
        target_metric: str = "revenue",
        horizon_days: int = 30,
        dimension_type: str = "global",
        dimension_value: str = "ALL",
    ) -> Dict[str, Any]:
        active = self.registry.get_active_model(target_metric)
        if not active:
            return {
                "available": False,
                "reason": f"No trained forecasting model is currently registered for '{target_metric}'.",
            }

        cache_key = f"{target_metric}:{horizon_days}:{dimension_type}:{dimension_value}:{active['model_type']}"
        fc = self.registry.get_forecasts(cache_key)
        if not fc:
            try:
                fc = generate_forecasts(
                    model_entry=active,
                    target_metric=target_metric,
                    horizon_days=horizon_days,
                    dimension_type=dimension_type,
                    dimension_value=dimension_value,
                )
                self.registry.save_forecasts(cache_key, fc)
            except ValueError as exc:
                return {"available": False, "reason": str(exc)}

        total_pred = sum(p["predicted_value"] for p in fc["forecasts"])
        total_lower = sum(p["lower_bound"] for p in fc["forecasts"])
        total_upper = sum(p["upper_bound"] for p in fc["forecasts"])
        recent_actual = sum(h["actual_value"] for h in fc["historical"][-horizon_days:])
        growth_pct = ((total_pred - recent_actual) / recent_actual * 100.0) if recent_actual > 0 else 0.0

        # Also pull global SHAP from XGBoost if registered
        xgb_models = [m for m in self.registry.list_models() if m.get("model_type") == "xgboost" and m.get("target_metric") == target_metric]
        global_shap = xgb_models[0].get("global_shap", [])[:5] if xgb_models else []
        drift_reports = self.registry.get_drift_reports()

        return {
            "available": True,
            "model_id": active["model_id"],
            "model_name": active["model_name"],
            "model_version": active["model_version"],
            "val_metrics": active.get("val_metrics", {}),
            "test_metrics": active.get("test_metrics", {}),
            "horizon_days": horizon_days,
            "total_predicted": round(total_pred, 2),
            "total_lower_bound": round(total_lower, 2),
            "total_upper_bound": round(total_upper, 2),
            "recent_comparable_actual": round(recent_actual, 2),
            "projected_change_pct": round(growth_pct, 2),
            "forecast_points": fc["forecasts"],
            "historical_points": fc["historical"],
            "top_shap_drivers": global_shap,
            "latest_drift": drift_reports[0] if drift_reports else None,
        }
