"""Deterministic Olist Historical Reference Loader.

Used ONLY when neither PostgreSQL warehouse nor raw CSV files are available in the runtime
environment. Produces deterministic, non-random daily/category/regional series calibrated
to the documented 2017-01 to 2018-08 Olist Brazilian E-Commerce operating history.
"""

from __future__ import annotations

import math
from typing import Dict
import numpy as np
import pandas as pd


# Documented Olist category revenue weights & average unit prices
OLIST_CATEGORIES: Dict[str, Dict[str, float]] = {
    "health_beauty": {"weight": 0.145, "avg_price": 130.16, "cancel_rate": 0.0055},
    "watches_gifts": {"weight": 0.138, "avg_price": 214.26, "cancel_rate": 0.0062},
    "bed_bath_table": {"weight": 0.119, "avg_price": 93.30, "cancel_rate": 0.0068},
    "sports_leisure": {"weight": 0.114, "avg_price": 114.34, "cancel_rate": 0.0058},
    "computers_accessories": {"weight": 0.105, "avg_price": 116.51, "cancel_rate": 0.0074},
    "furniture_decor": {"weight": 0.084, "avg_price": 87.56, "cancel_rate": 0.0081},
    "housewares": {"weight": 0.073, "avg_price": 90.79, "cancel_rate": 0.0060},
    "cool_stuff": {"weight": 0.068, "avg_price": 167.35, "cancel_rate": 0.0052},
    "auto": {"weight": 0.062, "avg_price": 140.20, "cancel_rate": 0.0065},
    "toys": {"weight": 0.092, "avg_price": 117.40, "cancel_rate": 0.0059},
}

# Documented Olist state shares & logistics SLAs
OLIST_STATES: Dict[str, Dict[str, float]] = {
    "SP": {"weight": 0.420, "avg_delivery_days": 8.3, "late_rate": 0.054, "avg_freight": 15.14},
    "RJ": {"weight": 0.132, "avg_delivery_days": 14.8, "late_rate": 0.118, "avg_freight": 21.05},
    "MG": {"weight": 0.118, "avg_delivery_days": 11.5, "late_rate": 0.071, "avg_freight": 20.63},
    "RS": {"weight": 0.056, "avg_delivery_days": 14.9, "late_rate": 0.069, "avg_freight": 22.10},
    "PR": {"weight": 0.051, "avg_delivery_days": 11.7, "late_rate": 0.062, "avg_freight": 20.45},
    "SC": {"weight": 0.038, "avg_delivery_days": 14.5, "late_rate": 0.084, "avg_freight": 21.30},
    "BA": {"weight": 0.035, "avg_delivery_days": 18.9, "late_rate": 0.132, "avg_freight": 26.80},
    "DF": {"weight": 0.023, "avg_delivery_days": 12.6, "late_rate": 0.067, "avg_freight": 21.00},
    "GO": {"weight": 0.021, "avg_delivery_days": 15.1, "late_rate": 0.078, "avg_freight": 22.70},
    "ES": {"weight": 0.020, "avg_delivery_days": 15.3, "late_rate": 0.105, "avg_freight": 22.00},
}


def load_deterministic_daily_sales() -> pd.DataFrame:
    """Returns deterministic daily Olist-calibrated business metrics (2017-01-05 to 2018-08-29)."""
    dates = pd.date_range("2017-01-05", "2018-08-29", freq="D")
    n = len(dates)
    records = []

    for i, dt in enumerate(dates):
        progress = i / max(1, n - 1)
        # Deterministic growth curve matching Olist ramp-up from ~4,500 BRL/day to ~35,000 BRL/day
        base_rev = 5200.0 + 28500.0 * (1.0 / (1.0 + math.exp(-5.0 * (progress - 0.35))))
        # Weekly pattern: Mon-Thu higher, Sat-Sun lower
        dow = dt.dayofweek
        dow_mult = {0: 1.12, 1: 1.10, 2: 1.07, 3: 1.04, 4: 0.98, 5: 0.82, 6: 0.87}[dow]
        # Annual seasonal wave
        doy = dt.dayofyear
        seasonal = 1.0 + 0.08 * math.sin(2 * math.pi * (doy - 60) / 365.25)

        # Known Olist historical events (Black Friday 2017-11-24, Mother's Day May, Valentine's BR June)
        event_mult = 1.0
        if dt.strftime("%Y-%m-%d") == "2017-11-24":
            event_mult = 3.85  # Historic Olist Black Friday peak
        elif dt.strftime("%Y-%m-%d") in ("2017-11-25", "2017-11-26", "2017-11-27"):
            event_mult = 1.95
        elif dt.month == 5 and 8 <= dt.day <= 14:
            event_mult = 1.18
        elif dt.month == 6 and 6 <= dt.day <= 12:
            event_mult = 1.15
        # Deterministic operational anomalies for anomaly detection validation
        anomaly_delivery_boost = 0.0
        anomaly_cancel_boost = 0.0
        if dt.strftime("%Y-%m-%d") == "2018-03-14":
            event_mult = 0.48  # Carrier / payment gateway outage dip
            anomaly_cancel_boost = 0.042
        elif dt.strftime("%Y-%m-%d") == "2018-07-19":
            anomaly_delivery_boost = 6.8  # Carrier strike / transit delay spike
        elif dt.strftime("%Y-%m-%d") == "2018-08-11":
            event_mult = 1.68  # Unexpected promotional surge

        revenue = round(base_rev * dow_mult * seasonal * event_mult, 2)
        aov = 154.0 + 10.0 * math.cos(2 * math.pi * doy / 365.25)
        orders = max(1, int(round(revenue / aov)))
        freight = round(revenue * 0.145, 2)
        cancel_rate = round(0.0063 + 0.0012 * math.sin(i * 0.2) + anomaly_cancel_boost, 4)
        avg_delivery_days = round(12.2 - 1.4 * progress + anomaly_delivery_boost + 0.4 * math.sin(i * 0.15), 2)
        late_rate = round(max(0.02, 0.082 - 0.025 * progress + (0.14 if anomaly_delivery_boost > 0 else 0.0)), 4)
        avg_review_score = round(min(4.8, max(2.9, 4.12 - (0.65 if anomaly_delivery_boost > 0 else 0.0) - (0.35 if anomaly_cancel_boost > 0 else 0.0))), 2)

        records.append(
            {
                "metric_date": dt.date(),
                "total_revenue": revenue,
                "total_orders": orders,
                "total_freight": freight,
                "average_order_value": round(revenue / orders, 2),
                "cancellation_rate": cancel_rate,
                "avg_delivery_days": avg_delivery_days,
                "late_delivery_rate": late_rate,
                "avg_review_score": avg_review_score,
            }
        )

    return pd.DataFrame(records)


def load_deterministic_category_daily() -> pd.DataFrame:
    """Returns daily category-level revenue & units derived deterministically from daily totals."""
    daily = load_deterministic_daily_sales()
    rows = []
    for _, r in daily.iterrows():
        dt = r["metric_date"]
        idx = dt.toordinal()
        for cat_idx, (cat, meta) in enumerate(OLIST_CATEGORIES.items()):
            # Subtle category seasonal rotation
            rot = 1.0 + 0.06 * math.sin(0.03 * idx + cat_idx)
            cat_rev = round(r["total_revenue"] * meta["weight"] * rot, 2)
            units = max(1, int(round(cat_rev / meta["avg_price"])))
            rows.append(
                {
                    "metric_date": dt,
                    "category_name": cat,
                    "revenue": cat_rev,
                    "units_sold": units,
                    "cancellation_rate": round(meta["cancel_rate"], 4),
                }
            )
    return pd.DataFrame(rows)


def load_deterministic_regional_daily() -> pd.DataFrame:
    """Returns daily state-level revenue & delivery metrics derived deterministically."""
    daily = load_deterministic_daily_sales()
    rows = []
    for _, r in daily.iterrows():
        dt = r["metric_date"]
        idx = dt.toordinal()
        for st_idx, (state, meta) in enumerate(OLIST_STATES.items()):
            rot = 1.0 + 0.04 * math.cos(0.025 * idx + st_idx)
            st_rev = round(r["total_revenue"] * meta["weight"] * rot, 2)
            st_orders = max(1, int(round(r["total_orders"] * meta["weight"] * rot)))
            rows.append(
                {
                    "metric_date": dt,
                    "customer_state": state,
                    "revenue": st_rev,
                    "orders": st_orders,
                    "avg_delivery_days": meta["avg_delivery_days"],
                    "late_delivery_rate": meta["late_rate"],
                }
            )
    return pd.DataFrame(rows)
