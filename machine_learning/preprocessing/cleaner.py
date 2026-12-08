"""Time-series preprocessing, calendar continuity, and SHA-256 dataset fingerprinting."""

from __future__ import annotations

import hashlib
import pandas as pd


def compute_dataset_fingerprint(df: pd.DataFrame) -> str:
    """Computes deterministic SHA-256 fingerprint of dataset shape, columns, and content."""
    if df.empty:
        return hashlib.sha256(b"empty_dataset").hexdigest()[:16]
    ordered = df.sort_values(df.columns[0]).reset_index(drop=True)
    payload = f"{ordered.shape}|{list(ordered.columns)}|{ordered.head(20).to_json()}|{ordered.tail(20).to_json()}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def prepare_continuous_daily_series(
    df: pd.DataFrame,
    date_col: str = "metric_date",
) -> pd.DataFrame:
    """Reindexes daily observations onto a continuous calendar without gaps.

    Zero-fills missing order/revenue days and forward-fills rate/duration metrics cleanly.
    """
    if df.empty:
        return df.copy()

    out = df.copy()
    out[date_col] = pd.to_datetime(out[date_col])
    out = out.sort_values(date_col).drop_duplicates(subset=[date_col], keep="last")

    full_idx = pd.date_range(out[date_col].min(), out[date_col].max(), freq="D")
    out = out.set_index(date_col).reindex(full_idx)
    out.index.name = date_col

    zero_cols = [c for c in ["total_revenue", "total_orders", "total_freight", "revenue", "orders", "units_sold"] if c in out.columns]
    for col in zero_cols:
        out[col] = out[col].fillna(0.0)

    ffill_cols = [c for c in out.columns if c not in zero_cols]
    for col in ffill_cols:
        out[col] = out[col].ffill().bfill().fillna(0.0)

    return out.reset_index()
