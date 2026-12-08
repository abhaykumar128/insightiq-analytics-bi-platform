"""Agent 4: Predictive Analytics Specialist Agent."""

from __future__ import annotations

from typing import Any, Dict

from generative_ai.tools import ForecastTool


class ForecastingAgent:
    """Retrieves real ML forecasts, uncertainty intervals, model metrics, and SHAP drivers."""

    def __init__(self) -> None:
        self.forecast_tool = ForecastTool()

    def run(
        self,
        target_metric: str = "revenue",
        horizon_days: int = 30,
        dimension_type: str = "global",
        dimension_value: str = "ALL",
    ) -> Dict[str, Any]:
        bundle = self.forecast_tool.get_forecast_bundle(
            target_metric=target_metric,
            horizon_days=horizon_days,
            dimension_type=dimension_type,
            dimension_value=dimension_value,
        )
        return {
            "agent": "ForecastingAgent",
            "status": "success" if bundle.get("available") else "unavailable",
            "forecast": bundle,
        }
