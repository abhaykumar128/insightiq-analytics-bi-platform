"""Isolation Forest Multivariate Business Anomaly Detector."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

ANOMALY_FEATURES: List[str] = [
    "total_revenue",
    "total_orders",
    "average_order_value",
    "cancellation_rate",
    "avg_delivery_days",
    "late_delivery_rate",
]


class IsolationForestDetector:
    """Multivariate unsupervised Isolation Forest with StandardScaler normalization."""

    def __init__(self, contamination: float = 0.04, random_state: int = 42) -> None:
        self.contamination = contamination
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.model = IsolationForest(
            n_estimators=200,
            contamination=contamination,
            random_state=random_state,
            n_jobs=2,
        )
        self.feature_cols = list(ANOMALY_FEATURES)

    def fit(self, df: pd.DataFrame) -> "IsolationForestDetector":
        X = df[self.feature_cols].astype(float).fillna(0.0).values
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        return self

    def score(self, df: pd.DataFrame) -> pd.DataFrame:
        X = df[self.feature_cols].astype(float).fillna(0.0).values
        X_scaled = self.scaler.transform(X)
        preds = self.model.predict(X_scaled)  # -1 = anomaly, 1 = normal
        # Negate decision_function so higher score = more anomalous
        raw_scores = -self.model.decision_function(X_scaled)
        out = df[["metric_date"] + self.feature_cols].copy()
        out["is_anomaly"] = preds == -1
        out["if_score"] = np.round(raw_scores, 6)
        return out

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"scaler": self.scaler, "model": self.model, "features": self.feature_cols}, path)
        return path

    @classmethod
    def load(cls, path: Path) -> "IsolationForestDetector":
        payload = joblib.load(path)
        inst = cls()
        inst.scaler = payload["scaler"]
        inst.model = payload["model"]
        inst.feature_cols = payload["features"]
        return inst
