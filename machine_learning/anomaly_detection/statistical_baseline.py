"""Statistical Anomaly Detection using causal rolling mean & standard deviation."""

from __future__ import annotations

from typing import Any, Dict, List
import numpy as np
import pandas as pd


class RollingStatisticalDetector:
    """Detects metric deviations using strictly causal trailing rolling windows."""

    def __init__(self, window: int = 28) -> None:
        self.window = window

    def detect_metric(
        self,
        df: pd.DataFrame,
        metric_col: str,
        z_low: float = 2.0,
        z_medium: float = 2.8,
        z_high: float = 3.5,
        z_critical: float = 4.5,
    ) -> List[Dict[str, Any]]:
        work = df.sort_values("metric_date").reset_index(drop=True)
        shifted = work[metric_col].astype(float).shift(1)
        roll_mean = shifted.rolling(window=self.window, min_periods=14).mean()
        roll_std = shifted.rolling(window=self.window, min_periods=14).std().replace(0.0, np.nan)

        findings: List[Dict[str, Any]] = []
        for idx, row in work.iterrows():
            mu = roll_mean.iloc[idx]
            sd = roll_std.iloc[idx]
            if pd.isna(mu) or pd.isna(sd) or sd <= 1e-9:
                continue

            obs = float(row[metric_col])
            z = (obs - float(mu)) / float(sd)
            abs_z = abs(z)
            if abs_z < z_low:
                continue

            if abs_z >= z_critical:
                severity = "Critical"
            elif abs_z >= z_high:
                severity = "High"
            elif abs_z >= z_medium:
                severity = "Medium"
            else:
                severity = "Low"

            exp_min = max(0.0, float(mu) - z_low * float(sd))
            exp_max = float(mu) + z_low * float(sd)
            pct_dev = ((obs - float(mu)) / float(mu) * 100.0) if abs(float(mu)) > 1e-9 else 0.0

            findings.append(
                {
                    "metric_date": pd.Timestamp(row["metric_date"]).date().isoformat(),
                    "affected_metric": metric_col,
                    "observed_value": round(obs, 4),
                    "expected_min": round(exp_min, 4),
                    "expected_max": round(exp_max, 4),
                    "expected_mean": round(float(mu), 4),
                    "percentage_deviation": round(pct_dev, 2),
                    "anomaly_score": round(abs_z, 4),
                    "severity": severity,
                    "direction": "spike" if z > 0 else "drop",
                    "detection_method": "rolling_zscore",
                }
            )
        return findings
