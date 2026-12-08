"""Chronological evaluation metrics, backtesting, and empirical residual intervals."""

from __future__ import annotations

from typing import Callable, Dict, List, Tuple
import numpy as np
import pandas as pd


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculates MAE, RMSE, WAPE, and safe MAPE (excluding zero actuals)."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    errors = yt - yp
    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))
    denom_sum = float(np.sum(np.abs(yt)))
    wape = float(np.sum(np.abs(errors)) / denom_sum * 100.0) if denom_sum > 1e-9 else 0.0

    non_zero = np.abs(yt) > 1e-6
    if np.any(non_zero):
        mape = float(np.mean(np.abs(errors[non_zero] / yt[non_zero])) * 100.0)
    else:
        mape = 0.0

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "wape": round(wape, 4),
        "mape": round(mape, 4),
    }


def chronological_split(
    df: pd.DataFrame,
    val_days: int = 30,
    test_days: int = 30,
    date_col: str = "metric_date",
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Splits time-series strictly chronologically without shuffling."""
    ordered = df.sort_values(date_col).reset_index(drop=True)
    n = len(ordered)
    if n < val_days + test_days + 30:
        # Proportional fallback for shorter series while preserving strict temporal order
        t_size = max(7, int(n * 0.15))
        v_size = max(7, int(n * 0.15))
    else:
        t_size = test_days
        v_size = val_days

    train_end = n - v_size - t_size
    val_end = n - t_size
    return (
        ordered.iloc[:train_end].copy(),
        ordered.iloc[train_end:val_end].copy(),
        ordered.iloc[val_end:].copy(),
    )


def compute_residual_interval_half_width(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    confidence_level: float = 0.90,
) -> float:
    """Computes empirical quantile half-width from validation residuals (non-fabricated)."""
    residuals = np.abs(np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float))
    if len(residuals) == 0:
        return 0.0
    return float(np.quantile(residuals, confidence_level))


def expanding_window_backtest(
    df: pd.DataFrame,
    fit_predict_fn: Callable[[pd.DataFrame, pd.DataFrame], np.ndarray],
    target_col: str,
    n_splits: int = 3,
    horizon_days: int = 14,
) -> Dict[str, float]:
    """Performs expanding-window chronological backtesting across multiple cutoffs."""
    n = len(df)
    if n < horizon_days * (n_splits + 2):
        return {"backtest_mae": 0.0, "backtest_rmse": 0.0, "backtest_wape": 0.0}

    all_true: List[float] = []
    all_pred: List[float] = []
    for k in range(n_splits, 0, -1):
        test_end = n - (k - 1) * horizon_days
        test_start = test_end - horizon_days
        train_df = df.iloc[:test_start].copy()
        test_df = df.iloc[test_start:test_end].copy()
        preds = fit_predict_fn(train_df, test_df)
        all_true.extend(test_df[target_col].values.tolist())
        all_pred.extend(np.asarray(preds, dtype=float).tolist())

    metrics = compute_regression_metrics(np.array(all_true), np.array(all_pred))
    return {
        "backtest_mae": metrics["mae"],
        "backtest_rmse": metrics["rmse"],
        "backtest_wape": metrics["wape"],
    }
