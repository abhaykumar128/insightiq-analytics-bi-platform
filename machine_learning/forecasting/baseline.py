"""Statistical Baseline Forecasting Models (Naive, Seasonal Naive, Moving Average)."""

from __future__ import annotations

from typing import List
import numpy as np
import pandas as pd


class NaiveForecaster:
    """Predicts future values using the last observed value."""

    def __init__(self) -> None:
        self.last_value: float = 0.0

    def fit(self, series: pd.Series) -> "NaiveForecaster":
        self.last_value = float(series.iloc[-1]) if len(series) > 0 else 0.0
        return self

    def predict_horizon(self, horizon: int) -> np.ndarray:
        return np.full(shape=horizon, fill_value=self.last_value, dtype=float)


class SeasonalNaiveForecaster:
    """Predicts day t+h using the observation from the same weekday 7 days prior."""

    def __init__(self, season_length: int = 7) -> None:
        self.season_length = season_length
        self.history: np.ndarray = np.array([], dtype=float)

    def fit(self, series: pd.Series) -> "SeasonalNaiveForecaster":
        self.history = np.asarray(series.values, dtype=float)
        return self

    def predict_horizon(self, horizon: int) -> np.ndarray:
        if len(self.history) == 0:
            return np.zeros(horizon, dtype=float)
        tail = self.history[-self.season_length :] if len(self.history) >= self.season_length else self.history
        preds: List[float] = []
        for i in range(horizon):
            preds.append(float(tail[i % len(tail)]))
        return np.array(preds, dtype=float)

    def predict_on_dataframe(self, df: pd.DataFrame, target_col: str) -> np.ndarray:
        """One-step/rolling seasonal naive aligned to df['lag_7'] when available."""
        if "lag_7" in df.columns:
            return df["lag_7"].astype(float).values
        return self.predict_horizon(len(df))


class MovingAverageForecaster:
    """Predicts using rolling mean over the last `window` days."""

    def __init__(self, window: int = 14) -> None:
        self.window = window
        self.mean_value: float = 0.0

    def fit(self, series: pd.Series) -> "MovingAverageForecaster":
        tail = series.iloc[-self.window :] if len(series) >= self.window else series
        self.mean_value = float(tail.mean()) if len(tail) > 0 else 0.0
        return self

    def predict_horizon(self, horizon: int) -> np.ndarray:
        return np.full(shape=horizon, fill_value=self.mean_value, dtype=float)
