"""Agent 3: Business Analytics Specialist Agent."""

from __future__ import annotations

from typing import Any, Dict

from generative_ai.tools import KPITool


class BusinessAnalyticsAgent:
    """Performs validated period-over-period comparisons and category/metric decomposition."""

    def __init__(self) -> None:
        self.kpi_tool = KPITool()

    def run(self, period_days: int = 30) -> Dict[str, Any]:
        comp = self.kpi_tool.get_period_comparison(period_days=period_days)
        return {
            "agent": "BusinessAnalyticsAgent",
            "status": "success",
            "comparison": comp,
            "data_sources": [comp["data_source"], "analytics.v_daily_sales", "analytics.v_product_category_performance"],
        }
