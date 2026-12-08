"""XGBoost Regressor Forecaster with configurable hyperparameter tuning and persistence."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional
import joblib
import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from machine_learning.evaluation.metrics import compute_regression_metrics
from machine_learning.feature_engineering import FEATURE_COLUMNS, build_next_step_features


class XGBoostForecaster:
    """Time-series XGBoost forecaster supporting validation-based tuning and recursive rollout."""

    def __init__(self, params: Optional[Dict[str, Any]] = None) -> None:
        self.params: Dict[str, Any] = params or {
            "n_estimators": 200,
            "max_depth": 4,
            "learning_rate": 0.05,
            "subsample": 0.85,
            "colsample_bytree": 0.85,
            "random_state": 42,
            "n_jobs": 2,
        }
        self.model: Optional[XGBRegressor] = None
        self.feature_columns: List[str] = list(FEATURE_COLUMNS)
        self.best_params: Dict[str, Any] = dict(self.params)

    def fit_with_tuning(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: pd.DataFrame,
        y_val: pd.Series,
        param_grid: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Selects best hyperparameters on chronological validation split without leakage."""
        candidates = param_grid or [
            {"n_estimators": 150, "max_depth": 3, "learning_rate": 0.05, "subsample": 0.85},
            {"n_estimators": 250, "max_depth": 4, "learning_rate": 0.05, "subsample": 0.85},
            {"n_estimators": 300, "max_depth": 5, "learning_rate": 0.03, "subsample": 0.90},
        ]

        best_rmse = float("inf")
        best_model: Optional[XGBRegressor] = None
        best_cfg: Dict[str, Any] = dict(self.params)

        for cfg in candidates:
            full_cfg = {**self.params, **cfg}
            model = XGBRegressor(**full_cfg)
            model.fit(X_train[self.feature_columns], y_train, verbose=False)
            val_preds = np.maximum(0.0, model.predict(X_val[self.feature_columns]))
            val_metrics = compute_regression_metrics(y_val.values, val_preds)
            if val_metrics["rmse"] < best_rmse:
                best_rmse = val_metrics["rmse"]
                best_model = model
                best_cfg = full_cfg

        self.model = best_model
        self.best_params = best_cfg
        return {"best_params": best_cfg, "best_val_rmse": best_rmse}

    def fit(self, X: pd.DataFrame, y: pd.Series) -> "XGBoostForecaster":
        self.model = XGBRegressor(**self.best_params)
        self.model.fit(X[self.feature_columns], y, verbose=False)
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("XGBoostForecaster must be trained before calling predict().")
        preds = self.model.predict(X[self.feature_columns])
        return np.maximum(0.0, np.asarray(preds, dtype=float))

    def predict_recursive(
        self,
        last_date: pd.Timestamp,
        history_targets: List[float],
        horizon: int,
        history_orders: Optional[List[float]] = None,
    ) -> List[Dict[str, Any]]:
        """Generates multi-step future predictions recursively using only past & predicted values."""
        if self.model is None:
            raise RuntimeError("XGBoostForecaster must be trained before recursive prediction.")

        targets_buf = list(history_targets)
        orders_buf = list(history_orders) if history_orders is not None else None
        results: List[Dict[str, Any]] = []

        for step in range(1, horizon + 1):
            next_dt = last_date + pd.Timedelta(days=step)
            X_step = build_next_step_features(next_dt, targets_buf, orders_buf)
            pred_val = float(self.predict(X_step)[0])
            targets_buf.append(pred_val)
            if orders_buf is not None:
                # Maintain rolling orders buffer smoothly
                orders_buf.append(float(np.mean(orders_buf[-7:])))
            results.append(
                {
                    "forecast_date": next_dt.date(),
                    "predicted_value": round(pred_val, 2),
                    "features": X_step.iloc[0].to_dict(),
                }
            )
        return results

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": self.model, "best_params": self.best_params, "features": self.feature_columns}, path)
        return path

    @classmethod
    def load(cls, path: Path) -> "XGBoostForecaster":
        payload = joblib.load(path)
        inst = cls(params=payload["best_params"])
        inst.model = payload["model"]
        inst.best_params = payload["best_params"]
        inst.feature_columns = payload["features"]
        return inst
