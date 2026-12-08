"""KPI Calculation & Period Comparison Tool."""

from __future__ import annotations

from typing import Any, Dict, List
import pandas as pd

from machine_learning.data_access import WarehouseReader
from machine_learning.preprocessing import prepare_continuous_daily_series


class KPITool:
    """Computes verified business KPIs and period-over-period comparisons."""

    def get_period_comparison(self, period_days: int = 30) -> Dict[str, Any]:
        reader = WarehouseReader()
        raw_df, data_source = reader.load_daily_business_metrics()
        df = prepare_continuous_daily_series(raw_df)
        if len(df) < period_days * 2:
            period_days = max(7, len(df) // 2)

        curr = df.tail(period_days)
        prev = df.iloc[-(period_days * 2) : -period_days]

        curr_rev = float(curr["total_revenue"].sum())
        prev_rev = float(prev["total_revenue"].sum())
        rev_change_pct = ((curr_rev - prev_rev) / prev_rev * 100.0) if prev_rev > 0 else 0.0

        curr_orders = int(curr["total_orders"].sum())
        prev_orders = int(prev["total_orders"].sum())
        ord_change_pct = ((curr_orders - prev_orders) / prev_orders * 100.0) if prev_orders > 0 else 0.0

        curr_aov = curr_rev / max(1, curr_orders)
        prev_aov = prev_rev / max(1, prev_orders)
        aov_change_pct = ((curr_aov - prev_aov) / prev_aov * 100.0) if prev_aov > 0 else 0.0

        curr_cancel = float(curr["cancellation_rate"].mean()) * 100.0
        curr_deliv = float(curr["avg_delivery_days"].mean())
        curr_late = float(curr["late_delivery_rate"].mean()) * 100.0

        cat_df = reader.load_category_daily_metrics()
        cat_df["metric_date"] = pd.to_datetime(cat_df["metric_date"])
        curr_start = pd.to_datetime(curr["metric_date"].min())
        prev_start = pd.to_datetime(prev["metric_date"].min())

        c_curr = cat_df[cat_df["metric_date"] >= curr_start].groupby("category_name")["revenue"].sum()
        c_prev = cat_df[(cat_df["metric_date"] >= prev_start) & (cat_df["metric_date"] < curr_start)].groupby("category_name")["revenue"].sum()
        cat_changes: List[Dict[str, Any]] = []
        for cat_name, val in c_curr.items():
            pv = float(c_prev.get(cat_name, 0.0))
            pct = ((float(val) - pv) / pv * 100.0) if pv > 0 else 0.0
            cat_changes.append(
                {
                    "category": cat_name,
                    "current_revenue": round(float(val), 2),
                    "previous_revenue": round(pv, 2),
                    "pct_change": round(pct, 2),
                }
            )
        cat_changes.sort(key=lambda x: abs(x["current_revenue"] - x["previous_revenue"]), reverse=True)

        return {
            "data_source": data_source,
            "period_days": period_days,
            "current_period": f"{pd.Timestamp(curr['metric_date'].min()).date()} to {pd.Timestamp(curr['metric_date'].max()).date()}",
            "previous_period": f"{pd.Timestamp(prev['metric_date'].min()).date()} to {pd.Timestamp(prev['metric_date'].max()).date()}",
            "current_revenue": round(curr_rev, 2),
            "previous_revenue": round(prev_rev, 2),
            "revenue_change_pct": round(rev_change_pct, 2),
            "current_orders": curr_orders,
            "previous_orders": prev_orders,
            "orders_change_pct": round(ord_change_pct, 2),
            "current_aov": round(curr_aov, 2),
            "previous_aov": round(prev_aov, 2),
            "aov_change_pct": round(aov_change_pct, 2),
            "cancellation_rate_pct": round(curr_cancel, 2),
            "avg_delivery_days": round(curr_deliv, 2),
            "late_delivery_rate_pct": round(curr_late, 2),
            "top_category_movers": cat_changes[:5],
        }
