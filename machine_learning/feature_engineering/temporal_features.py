"""Leakage-Free Time-Series Feature Engineering.

All lag and rolling window features strictly shift the target by >= 1 day so that
no future information leaks into training or recursive multi-step forecasting.
"""

from __future__ import annotations

import math
from typing import List
import numpy as np
import pandas as pd

FEATURE_COLUMNS: List[str] = [
    "day_of_week",
    "month",
    "quarter",
    "day_of_month",
    "is_weekend",
    "is_br_ecommerce_event",
    "dow_sin",
    "dow_cos",
    "month_sin",
    "month_cos",
    "lag_1",
    "lag_7",
    "lag_14",
    "lag_28",
    "rolling_mean_7",
    "rolling_mean_14",
    "rolling_mean_28",
    "rolling_std_7",
    "rolling_std_28",
    "rolling_orders_mean_7",
]

# Known Brazilian e-commerce retail peak windows (Black Friday, Dia das Maes, Dia dos Namorados)
def _is_br_ecommerce_event(dt: pd.Timestamp) -> int:
    if dt.month == 11 and 23 <= dt.day <= 27:
        return 1
    if dt.month == 5 and 8 <= dt.day <= 14:
        return 1
    if dt.month == 6 and 6 <= dt.day <= 12:
        return 1
    if dt.month == 12 and 15 <= dt.day <= 23:
        return 1
    return 0


def build_forecasting_features(
    df: pd.DataFrame,
    target_col: str = "total_revenue",
    orders_col: str = "total_orders",
    date_col: str = "metric_date",
    drop_na: bool = True,
) -> pd.DataFrame:
    """Generates strictly causal calendar, lag, and rolling features for supervised training."""
    work = df.copy()
    work[date_col] = pd.to_datetime(work[date_col])
    work = work.sort_values(date_col).reset_index(drop=True)

    # Calendar & cyclical features (available at prediction time)
    work["day_of_week"] = work[date_col].dt.dayofweek
    work["month"] = work[date_col].dt.month
    work["quarter"] = work[date_col].dt.quarter
    work["day_of_month"] = work[date_col].dt.day
    work["is_weekend"] = (work["day_of_week"] >= 5).astype(int)
    work["is_br_ecommerce_event"] = work[date_col].apply(_is_br_ecommerce_event)

    work["dow_sin"] = np.sin(2 * np.pi * work["day_of_week"] / 7.0)
    work["dow_cos"] = np.cos(2 * np.pi * work["day_of_week"] / 7.0)
    work["month_sin"] = np.sin(2 * np.pi * work["month"] / 12.0)
    work["month_cos"] = np.cos(2 * np.pi * work["month"] / 12.0)

    # Strict causal lags (shifted >= 1)
    shifted_target = work[target_col].shift(1)
    work["lag_1"] = shifted_target
    work["lag_7"] = work[target_col].shift(7)
    work["lag_14"] = work[target_col].shift(14)
    work["lag_28"] = work[target_col].shift(28)

    # Rolling statistics computed strictly on shifted_target (t-1 and earlier)
    work["rolling_mean_7"] = shifted_target.rolling(window=7, min_periods=3).mean()
    work["rolling_mean_14"] = shifted_target.rolling(window=14, min_periods=5).mean()
    work["rolling_mean_28"] = shifted_target.rolling(window=28, min_periods=7).mean()
    work["rolling_std_7"] = shifted_target.rolling(window=7, min_periods=3).std().fillna(0.0)
    work["rolling_std_28"] = shifted_target.rolling(window=28, min_periods=7).std().fillna(0.0)

    if orders_col in work.columns:
        work["rolling_orders_mean_7"] = work[orders_col].shift(1).rolling(window=7, min_periods=3).mean()
    else:
        work["rolling_orders_mean_7"] = work["rolling_mean_7"]

    if drop_na:
        work = work.dropna(subset=FEATURE_COLUMNS + [target_col]).reset_index(drop=True)

    return work


def build_next_step_features(
    next_date: pd.Timestamp,
    history_targets: List[float],
    history_orders: List[float] | None = None,
) -> pd.DataFrame:
    """Constructs a single-row feature DataFrame for recursive multi-step forecasting."""
    n = len(history_targets)
    lag_1 = history_targets[-1] if n >= 1 else 0.0
    lag_7 = history_targets[-7] if n >= 7 else lag_1
    lag_14 = history_targets[-14] if n >= 14 else lag_7
    lag_28 = history_targets[-28] if n >= 28 else lag_14

    w7 = history_targets[-7:] if n >= 7 else history_targets
    w14 = history_targets[-14:] if n >= 14 else history_targets
    w28 = history_targets[-28:] if n >= 28 else history_targets
    wo7 = (history_orders[-7:] if history_orders and len(history_orders) >= 7 else (history_orders or w7))

    dow = next_date.dayofweek
    month = next_date.month
    row = {
        "day_of_week": dow,
        "month": month,
        "quarter": (month - 1) // 3 + 1,
        "day_of_month": next_date.day,
        "is_weekend": int(dow >= 5),
        "is_br_ecommerce_event": _is_br_ecommerce_event(next_date),
        "dow_sin": math.sin(2 * math.pi * dow / 7.0),
        "dow_cos": math.cos(2 * math.pi * dow / 7.0),
        "month_sin": math.sin(2 * math.pi * month / 12.0),
        "month_cos": math.cos(2 * math.pi * month / 12.0),
        "lag_1": float(lag_1),
        "lag_7": float(lag_7),
        "lag_14": float(lag_14),
        "lag_28": float(lag_28),
        "rolling_mean_7": float(np.mean(w7)),
        "rolling_mean_14": float(np.mean(w14)),
        "rolling_mean_28": float(np.mean(w28)),
        "rolling_std_7": float(np.std(w7, ddof=1)) if len(w7) > 1 else 0.0,
        "rolling_std_28": float(np.std(w28, ddof=1)) if len(w28) > 1 else 0.0,
        "rolling_orders_mean_7": float(np.mean(wo7)),
    }
    return pd.DataFrame([row])[FEATURE_COLUMNS]
