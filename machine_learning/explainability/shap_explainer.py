"""SHAP Explainability Service for XGBoost Forecasting Models."""

from __future__ import annotations

from typing import Any, Dict, List
import numpy as np
import pandas as pd
import shap


FEATURE_LABELS: Dict[str, str] = {
    "day_of_week": "Day of Week",
    "month": "Calendar Month",
    "quarter": "Fiscal Quarter",
    "day_of_month": "Day of Month",
    "is_weekend": "Weekend Indicator",
    "is_br_ecommerce_event": "Brazilian Retail Event Window",
    "dow_sin": "Weekly Cycle (Sin)",
    "dow_cos": "Weekly Cycle (Cos)",
    "month_sin": "Annual Seasonality (Sin)",
    "month_cos": "Annual Seasonality (Cos)",
    "lag_1": "Prior Day Value (t-1)",
    "lag_7": "Same Weekday Prior Week (t-7)",
    "lag_14": "Two Weeks Prior (t-14)",
    "lag_28": "Four Weeks Prior (t-28)",
    "rolling_mean_7": "7-Day Rolling Mean",
    "rolling_mean_14": "14-Day Rolling Mean",
    "rolling_mean_28": "28-Day Rolling Mean",
    "rolling_std_7": "7-Day Volatility (Std)",
    "rolling_std_28": "28-Day Volatility (Std)",
    "rolling_orders_mean_7": "7-Day Rolling Order Volume",
}


class ShapExplainerService:
    """Computes global and local SHAP explanations for XGBoost models."""

    CAUSAL_DISCLAIMER = (
        "SHAP values quantify each feature's mathematical contribution to the model's prediction "
        "relative to the training baseline; they reflect learned statistical associations and do not prove causation."
    )

    def __init__(self, xgb_model: Any, feature_columns: List[str]) -> None:
        self.explainer = shap.TreeExplainer(xgb_model)
        self.feature_columns = feature_columns

    def global_importance(self, X_sample: pd.DataFrame) -> List[Dict[str, Any]]:
        """Computes mean absolute SHAP value per feature across a sample dataframe."""
        if X_sample.empty:
            return []
        X_in = X_sample[self.feature_columns].tail(120)
        shap_vals = self.explainer.shap_values(X_in)
        mean_abs = np.mean(np.abs(shap_vals), axis=0)
        total = float(np.sum(mean_abs)) or 1.0

        items: List[Dict[str, Any]] = []
        for col, val in zip(self.feature_columns, mean_abs):
            items.append(
                {
                    "feature": col,
                    "label": FEATURE_LABELS.get(col, col),
                    "mean_abs_shap": round(float(val), 4),
                    "importance_pct": round(float(val) / total * 100.0, 2),
                }
            )
        items.sort(key=lambda x: x["mean_abs_shap"], reverse=True)
        return items

    def explain_prediction(self, X_row: pd.DataFrame, predicted_value: float) -> Dict[str, Any]:
        """Generates local positive/negative SHAP contributions and human-readable narrative."""
        X_in = X_row[self.feature_columns].iloc[[0]]
        shap_vals = self.explainer.shap_values(X_in)[0]
        base_val = float(np.asarray(self.explainer.expected_value).flatten()[0])

        contributions: List[Dict[str, Any]] = []
        for col, sv in zip(self.feature_columns, shap_vals):
            val = float(X_in[col].iloc[0])
            contributions.append(
                {
                    "feature": col,
                    "label": FEATURE_LABELS.get(col, col),
                    "feature_value": round(val, 4),
                    "shap_value": round(float(sv), 2),
                    "direction": "positive" if sv >= 0 else "negative",
                }
            )

        contributions.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
        top_pos = [c for c in contributions if c["shap_value"] > 0][:3]
        top_neg = [c for c in contributions if c["shap_value"] < 0][:2]

        narrative_parts = [f"Baseline model expectation is {base_val:,.2f}."]
        if top_pos:
            pos_str = ", ".join(f"{c['label']} (+{c['shap_value']:,.2f})" for c in top_pos)
            narrative_parts.append(f"Upward drivers: {pos_str}.")
        if top_neg:
            neg_str = ", ".join(f"{c['label']} ({c['shap_value']:,.2f})" for c in top_neg)
            narrative_parts.append(f"Downward adjustments: {neg_str}.")
        narrative_parts.append(f"Final predicted value: {predicted_value:,.2f}.")

        return {
            "base_value": round(base_val, 2),
            "predicted_value": round(float(predicted_value), 2),
            "top_contributions": contributions[:10],
            "narrative": " ".join(narrative_parts),
            "disclaimer": self.CAUSAL_DISCLAIMER,
        }
