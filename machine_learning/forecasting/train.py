"""Forecasting Training Pipeline.

Trains Seasonal Baseline, XGBoost Regressor (tuned), and PyTorch LSTM (when history permits),
evaluates on chronological validation & test splits + expanding-window backtests,
and saves artifacts & evaluation metrics.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid
import numpy as np
import pandas as pd

from machine_learning.config import get_ml_settings
from machine_learning.data_access import WarehouseReader
from machine_learning.evaluation.metrics import (
    chronological_split,
    compute_regression_metrics,
    compute_residual_interval_half_width,
    expanding_window_backtest,
)
from machine_learning.explainability import ShapExplainerService
from machine_learning.feature_engineering import FEATURE_COLUMNS, build_forecasting_features
from machine_learning.forecasting.baseline import SeasonalNaiveForecaster
from machine_learning.forecasting.lstm_model import LSTMForecaster
from machine_learning.forecasting.xgboost_model import XGBoostForecaster
from machine_learning.preprocessing import compute_dataset_fingerprint, prepare_continuous_daily_series


def train_forecasting_suite(
    target_metric: str = "revenue",
    horizon_days: int = 30,
    run_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Trains and compares Baseline, XGBoost, and LSTM models on chronological splits."""
    settings = get_ml_settings()
    target_col = "total_revenue" if target_metric == "revenue" else "total_orders"
    run_id = run_id or f"run-{uuid.uuid4().hex[:10]}"
    version_tag = datetime.now(timezone.utc).strftime("v%Y%m%d.%H%M%S")

    reader = WarehouseReader()
    raw_df, data_source = reader.load_daily_business_metrics()
    clean_df = prepare_continuous_daily_series(raw_df, date_col="metric_date")
    dataset_fp = compute_dataset_fingerprint(clean_df)

    feat_df = build_forecasting_features(
        clean_df,
        target_col=target_col,
        orders_col="total_orders",
        date_col="metric_date",
        drop_na=True,
    )

    train_df, val_df, test_df = chronological_split(
        feat_df,
        val_days=settings.VALIDATION_DAYS,
        test_days=settings.TEST_DAYS,
        date_col="metric_date",
    )

    results: List[Dict[str, Any]] = []

    # 1. Statistical Baseline (Seasonal Naive 7-day)
    base_model = SeasonalNaiveForecaster(season_length=7).fit(train_df[target_col])
    base_val_pred = base_model.predict_on_dataframe(val_df, target_col)
    base_test_pred = base_model.predict_on_dataframe(test_df, target_col)
    base_val_metrics = compute_regression_metrics(val_df[target_col].values, base_val_pred)
    base_test_metrics = compute_regression_metrics(test_df[target_col].values, base_test_pred)
    base_half_width = compute_residual_interval_half_width(
        val_df[target_col].values, base_val_pred, settings.CONFIDENCE_LEVEL
    )
    results.append(
        {
            "model_id": f"baseline_{target_metric}_{version_tag}",
            "model_name": "Seasonal Naive (7-Day Baseline)",
            "model_type": "statistical_baseline",
            "model_version": version_tag,
            "artifact_path": str(settings.ARTIFACTS_DIR / f"baseline_{target_metric}_{version_tag}.json"),
            "val_metrics": base_val_metrics,
            "test_metrics": base_test_metrics,
            "interval_half_width": round(base_half_width, 2),
            "hyperparameters": {"season_length": 7},
            "backtest_metrics": {},
        }
    )

    # 2. XGBoost Regressor with Validation Hyperparameter Tuning
    xgb = XGBoostForecaster()
    tuning_info = xgb.fit_with_tuning(
        train_df[FEATURE_COLUMNS],
        train_df[target_col],
        val_df[FEATURE_COLUMNS],
        val_df[target_col],
    )
    xgb_val_pred = xgb.predict(val_df[FEATURE_COLUMNS])
    xgb_test_pred = xgb.predict(test_df[FEATURE_COLUMNS])
    xgb_val_metrics = compute_regression_metrics(val_df[target_col].values, xgb_val_pred)
    xgb_test_metrics = compute_regression_metrics(test_df[target_col].values, xgb_test_pred)
    xgb_half_width = compute_residual_interval_half_width(
        val_df[target_col].values, xgb_val_pred, settings.CONFIDENCE_LEVEL
    )

    def _xgb_bt(tr: pd.DataFrame, te: pd.DataFrame) -> np.ndarray:
        m = XGBoostForecaster(params=xgb.best_params).fit(tr[FEATURE_COLUMNS], tr[target_col])
        return m.predict(te[FEATURE_COLUMNS])

    xgb_backtest = expanding_window_backtest(feat_df, _xgb_bt, target_col=target_col, n_splits=3, horizon_days=14)

    # Compute SHAP global feature importance on validation/test sample before final refit
    shap_svc = ShapExplainerService(xgb.model, FEATURE_COLUMNS)
    global_shap = shap_svc.global_importance(pd.concat([val_df, test_df], ignore_index=True))

    # Refit XGBoost on full available history with tuned parameters for future forecasting
    xgb.fit(feat_df[FEATURE_COLUMNS], feat_df[target_col])
    xgb_artifact = settings.ARTIFACTS_DIR / f"xgboost_{target_metric}_{version_tag}.joblib"
    xgb.save(xgb_artifact)

    results.append(
        {
            "model_id": f"xgboost_{target_metric}_{version_tag}",
            "model_name": "XGBoost Regressor (Tuned)",
            "model_type": "xgboost",
            "model_version": version_tag,
            "artifact_path": str(xgb_artifact),
            "val_metrics": xgb_val_metrics,
            "test_metrics": xgb_test_metrics,
            "interval_half_width": round(xgb_half_width, 2),
            "hyperparameters": tuning_info["best_params"],
            "backtest_metrics": xgb_backtest,
            "global_shap": global_shap,
        }
    )

    # 3. PyTorch LSTM Neural Network (only if sufficient history exists)
    if len(clean_df) >= settings.MIN_HISTORY_FOR_LSTM:
        lstm = LSTMForecaster(lookback=settings.LSTM_LOOKBACK_WINDOW, epochs=30, patience=6)
        raw_train = train_df[target_col].values
        raw_val = val_df[target_col].values
        raw_test = test_df[target_col].values

        lstm_artifact = settings.ARTIFACTS_DIR / f"lstm_{target_metric}_{version_tag}.pt"
        lstm_hist = lstm.fit(raw_train, raw_val, checkpoint_path=lstm_artifact)

        val_ctx = np.concatenate([raw_train[-lstm.lookback :], raw_val])
        lstm_val_pred = lstm.predict_sequence(val_ctx, len(raw_val))

        test_ctx = np.concatenate([raw_val[-lstm.lookback :], raw_test])
        lstm_test_pred = lstm.predict_sequence(test_ctx, len(raw_test))

        lstm_val_metrics = compute_regression_metrics(raw_val, lstm_val_pred)
        lstm_test_metrics = compute_regression_metrics(raw_test, lstm_test_pred)
        lstm_half_width = compute_residual_interval_half_width(raw_val, lstm_val_pred, settings.CONFIDENCE_LEVEL)

        # Refit on train+val for production checkpoint
        lstm_full = LSTMForecaster(lookback=settings.LSTM_LOOKBACK_WINDOW, epochs=25, patience=5)
        lstm_full.fit(np.concatenate([raw_train, raw_val]), raw_test, checkpoint_path=lstm_artifact)

        results.append(
            {
                "model_id": f"lstm_{target_metric}_{version_tag}",
                "model_name": "PyTorch LSTM Neural Network",
                "model_type": "lstm",
                "model_version": version_tag,
                "artifact_path": str(lstm_artifact),
                "val_metrics": lstm_val_metrics,
                "test_metrics": lstm_test_metrics,
                "interval_half_width": round(lstm_half_width, 2),
                "hyperparameters": {
                    "lookback": lstm.lookback,
                    "hidden_size": lstm.hidden_size,
                    "num_layers": lstm.num_layers,
                    "dropout": lstm.dropout,
                    "epochs_run": lstm_hist["epochs_run"],
                },
                "backtest_metrics": {"best_val_loss": lstm_hist["best_val_loss"]},
            }
        )

    # Select best model strictly by lowest validation RMSE
    best_entry = min(results, key=lambda r: r["val_metrics"]["rmse"])

    return {
        "run_id": run_id,
        "target_metric": target_metric,
        "horizon_days": horizon_days,
        "data_source": data_source,
        "dataset_fingerprint": dataset_fp,
        "history_days": int(len(clean_df)),
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "best_model_id": best_entry["model_id"],
        "best_model_type": best_entry["model_type"],
        "models": results,
    }
