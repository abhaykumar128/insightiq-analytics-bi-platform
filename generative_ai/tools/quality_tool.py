"""Data Quality & Warehouse Completeness Verification Tool."""

from __future__ import annotations

from typing import Any, Dict
import pandas as pd

from machine_learning.data_access import WarehouseReader


class QualityTool:
    """Checks dataset completeness, missing dates, and anomaly-coincident ingestion drops."""

    def inspect_data_quality(self) -> Dict[str, Any]:
        reader = WarehouseReader()
        raw_df, data_source = reader.load_daily_business_metrics()
        if raw_df.empty:
            return {
                "data_source": data_source,
                "composite_score_pct": 0.0,
                "total_days_observed": 0,
                "missing_calendar_days": 0,
                "zero_revenue_days": 0,
                "status": "insufficient_data",
            }

        dates = pd.to_datetime(raw_df["metric_date"]).sort_values()
        expected_days = int((dates.max() - dates.min()).days) + 1
        observed_days = int(dates.nunique())
        missing_days = max(0, expected_days - observed_days)
        zero_rev_days = int((raw_df["total_revenue"].astype(float) <= 0.0).sum())
        completeness = max(0.0, min(100.0, (observed_days / max(1, expected_days)) * 100.0))

        return {
            "data_source": data_source,
            "composite_score_pct": round(completeness, 2),
            "total_days_observed": observed_days,
            "expected_calendar_days": expected_days,
            "missing_calendar_days": missing_days,
            "zero_revenue_days": zero_rev_days,
            "date_range": f"{dates.min().date()} to {dates.max().date()}",
            "status": "healthy" if completeness >= 95.0 else "degraded",
        }
