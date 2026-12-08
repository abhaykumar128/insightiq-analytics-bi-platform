"""Population Stability Index (PSI) Data Drift Detection."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List
import uuid
import numpy as np
import pandas as pd

from machine_learning.config import get_ml_settings
from machine_learning.preprocessing import compute_dataset_fingerprint

DRIFT_MONITORED_FEATURES: List[str] = [
    "total_revenue",
    "total_orders",
    "average_order_value",
    "cancellation_rate",
    "avg_delivery_days",
]


def _calculate_psi(reference: np.ndarray, current: np.ndarray, bins: int = 8) -> float:
    """Computes Population Stability Index between reference and current windows."""
    if len(reference) < 10 or len(current) < 5:
        return 0.0
    quantiles = np.linspace(0, 100, bins + 1)
    edges = np.unique(np.percentile(reference, quantiles))
    if len(edges) < 3:
        return 0.0

    ref_counts, _ = np.histogram(reference, bins=edges)
    cur_counts, _ = np.histogram(current, bins=edges)

    ref_pct = np.clip(ref_counts / max(1, len(reference)), 1e-4, 1.0)
    cur_pct = np.clip(cur_counts / max(1, len(current)), 1e-4, 1.0)

    psi = float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))
    return round(max(0.0, psi), 6)


def compute_drift_report(df: pd.DataFrame, model_id: str = "active") -> Dict[str, Any]:
    """Compares recent 30-day feature distributions against earlier historical baseline."""
    settings = get_ml_settings()
    ordered = df.sort_values("metric_date").reset_index(drop=True)
    split_idx = max(30, len(ordered) - 30)
    ref_df = ordered.iloc[:split_idx]
    cur_df = ordered.iloc[split_idx:]

    details: Dict[str, Any] = {}
    psi_values: List[float] = []

    for col in DRIFT_MONITORED_FEATURES:
        if col not in ordered.columns:
            continue
        psi = _calculate_psi(ref_df[col].astype(float).values, cur_df[col].astype(float).values)
        psi_values.append(psi)
        details[col] = {
            "psi": psi,
            "drift_detected": psi >= settings.DRIFT_PSI_THRESHOLD,
            "reference_mean": round(float(ref_df[col].mean()), 3),
            "current_mean": round(float(cur_df[col].mean()), 3),
        }

    overall_score = round(float(np.mean(psi_values)) if psi_values else 0.0, 6)
    overall_drift = any(d["drift_detected"] for d in details.values())

    return {
        "drift_id": f"drift-{uuid.uuid4().hex[:8]}",
        "model_id": model_id,
        "reference_dataset_fingerprint": compute_dataset_fingerprint(ref_df),
        "current_dataset_fingerprint": compute_dataset_fingerprint(cur_df),
        "overall_drift_detected": overall_drift,
        "drift_score": overall_score,
        "psi_threshold": settings.DRIFT_PSI_THRESHOLD,
        "feature_drift_details": details,
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
    }
