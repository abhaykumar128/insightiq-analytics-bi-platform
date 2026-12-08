"""Validated Chart Specification Builder."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from generative_ai.guardrails import validate_chart_specification


class ChartTool:
    """Generates safe, schema-validated Recharts specifications from verified data."""

    @staticmethod
    def build_chart(
        chart_type: str,
        title: str,
        x_key: str,
        y_keys: List[str],
        data: List[Dict[str, Any]],
        unit: str = "",
    ) -> Optional[Dict[str, Any]]:
        return validate_chart_specification(
            {
                "chart_type": chart_type,
                "title": title,
                "x_key": x_key,
                "y_keys": y_keys,
                "unit": unit,
                "data": data,
            }
        )
