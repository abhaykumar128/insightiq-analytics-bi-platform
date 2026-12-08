"""Forecasting Model Evaluation Runner."""

from __future__ import annotations

from typing import Dict
import numpy as np
import pandas as pd

from machine_learning.evaluation.metrics import compute_regression_metrics


def compare_against_baseline(
    y_true: np.ndarray,
    baseline_preds: np.ndarray,
    candidate_preds: np.ndarray,
    candidate_name: str,
) -> Dict[str, float | str | bool]:
    """Compares a candidate model's errors against the statistical baseline."""
    base_m = compute_regression_metrics(y_true, baseline_preds)
    cand_m = compute_regression_metrics(y_true, candidate_preds)

    rmse_improvement_pct = (
        ((base_m["rmse"] - cand_m["rmse"]) / base_m["rmse"] * 100.0) if base_m["rmse"] > 1e-9 else 0.0
    )
    return {
        "model_name": candidate_name,
        "mae": cand_m["mae"],
        "rmse": cand_m["rmse"],
        "wape": cand_m["wape"],
        "mape": cand_m["mape"],
        "baseline_rmse": base_m["rmse"],
        "rmse_improvement_pct": round(rmse_improvement_pct, 2),
        "beats_baseline": cand_m["rmse"] < base_m["rmse"],
    }
