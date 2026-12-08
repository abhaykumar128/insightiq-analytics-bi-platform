"""AI Machine Learning & Deep Learning Model Advisor."""

from __future__ import annotations

from typing import Any, Dict, List


def recommend_ml_approaches(
    file_classification: str,
    capabilities: Dict[str, Any],
    profile: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Recommends validated ML tasks grounded strictly in available features, targets, and row depth."""
    recs: List[Dict[str, Any]] = []
    cols = capabilities.get("detected_columns", {})
    num_cols = cols.get("numeric", [])
    cat_cols = cols.get("categorical", [])
    date_cols = cols.get("datetime", [])
    targets = cols.get("candidate_targets", [])
    text_cols = cols.get("text", [])
    rows = profile.get("total_rows", 0)

    # 1. NLP for documents or text fields
    if capabilities.get("supports_nlp_or_rag"):
        recs.append(
            {
                "task_family": "Natural Language Processing",
                "model_names": ["FAISS Semantic Search", "Extractive Document Summarization", "Question Answering"],
                "what_it_does": "Indexes text passages and tables so you can summarize findings and ask grounded questions.",
                "why_suitable": "Your upload contains readable document pages or free-text columns.",
                "required_features": text_cols or ["Document Text Pages"],
                "candidate_target": None,
                "target_required": False,
                "readiness_status": "Ready to use",
                "limitations": "Cannot invent exact financial KPIs absent from the source text; scanned pages require OCR.",
                "evaluation_metrics": ["Retrieval Relevance", "Groundedness"],
                "expected_output": "Page-cited answers, risk excerpts, and executive summaries.",
            }
        )

    if not capabilities.get("is_tabular"):
        return recs

    # 2. Time-Series Forecasting
    recs.append(
        {
            "task_family": "Forecasting",
            "model_names": ["Seasonal Naive Baseline", "XGBoost Regressor", "PyTorch LSTM (when 180+ days)"],
            "what_it_does": "Learns calendar cycles and trailing lags to predict future values over 7–30 day horizons.",
            "why_suitable": (
                f"Detected date column '{date_cols[0]}' and numeric metric '{num_cols[0]}' with {capabilities.get('unique_dates', 0)} unique dates."
                if date_cols and num_cols
                else "Requires both a valid timestamp column and a numeric target metric."
            ),
            "required_features": [date_cols[0], num_cols[0]] if date_cols and num_cols else ["Timestamp column", "Numeric metric"],
            "candidate_target": num_cols[0] if num_cols else None,
            "target_required": True,
            "readiness_status": "Ready to use" if capabilities.get("supports_forecasting") else ("Requires additional data" if not date_cols else "Insufficient historical data"),
            "limitations": "Requires chronological splits (no random shuffling) and at least 30 unique historical dates.",
            "evaluation_metrics": ["MAE", "RMSE", "WAPE"],
            "expected_output": "Future daily trajectory with 90% residual prediction intervals.",
        }
    )

    # 3. Anomaly Detection
    if num_cols:
        recs.append(
            {
                "task_family": "Anomaly Detection",
                "model_names": ["Isolation Forest", "Rolling Statistical Z-Score", "PyTorch Autoencoder"],
                "what_it_does": "Identifies unusual transactions, sudden metric drops, or outlier records without needing labels.",
                "why_suitable": f"Numeric columns ({', '.join(num_cols[:3])}) enable multivariate outlier scoring.",
                "required_features": num_cols[:4],
                "candidate_target": None,
                "target_required": False,
                "readiness_status": "Ready to use" if capabilities.get("supports_anomaly_detection") else "Insufficient historical data",
                "limitations": "Flags statistical anomalies; domain investigation is needed to distinguish real incidents from seasonality.",
                "evaluation_metrics": ["Anomaly Score", "Z-Score Deviation %"],
                "expected_output": "Severity-ranked anomalies with contributing feature evidence.",
            }
        )

    # 4. Regression
    if len(num_cols) >= 2:
        recs.append(
            {
                "task_family": "Regression",
                "model_names": ["Linear Regression", "Random Forest Regressor", "XGBoost Regressor"],
                "what_it_does": f"Predicts a continuous numeric target (e.g. '{num_cols[-1]}') from other numeric & categorical features.",
                "why_suitable": f"{len(num_cols)} numeric measures and {rows} records support supervised regression after target confirmation.",
                "required_features": num_cols[:-1] + cat_cols[:2],
                "candidate_target": num_cols[-1],
                "target_required": True,
                "readiness_status": "Ready to use" if capabilities.get("supports_regression") else "Insufficient historical data",
                "limitations": "User must confirm the exact target column to avoid target leakage from derived columns.",
                "evaluation_metrics": ["MAE", "RMSE", "R-Squared"],
                "expected_output": "Predicted continuous values + SHAP feature attributions.",
            }
        )

    # 5. Classification
    if targets:
        recs.append(
            {
                "task_family": "Classification",
                "model_names": ["Logistic Regression", "Random Forest Classifier", "XGBoost Classifier"],
                "what_it_does": f"Predicts discrete outcomes in '{targets[0]}' and surfaces top contributing factors.",
                "why_suitable": f"Detected low-cardinality outcome column '{targets[0]}' alongside {len(num_cols) + len(cat_cols)} features.",
                "required_features": num_cols[:4] + [c for c in cat_cols if c != targets[0]][:3],
                "candidate_target": targets[0],
                "target_required": True,
                "readiness_status": "Ready to use" if capabilities.get("supports_classification") else "Insufficient historical data",
                "limitations": "Imbalanced classes can skew accuracy; verify class balance and never automate sensitive decisions without human review.",
                "evaluation_metrics": ["ROC-AUC", "F1-Score", "Precision / Recall"],
                "expected_output": "Outcome probabilities and SHAP feature driver rankings.",
            }
        )

    # 6. Clustering
    if len(num_cols) >= 2:
        recs.append(
            {
                "task_family": "Clustering",
                "model_names": ["K-Means", "DBSCAN"],
                "what_it_does": "Groups similar records into distinct segments without requiring pre-labeled targets.",
                "why_suitable": f"Multiple numeric features ({', '.join(num_cols[:3])}) support distance-based segmentation.",
                "required_features": num_cols[:4],
                "candidate_target": None,
                "target_required": False,
                "readiness_status": "Ready to use" if capabilities.get("supports_segmentation") else "Insufficient historical data",
                "limitations": "Features must be standardized; cluster count k requires domain interpretation.",
                "evaluation_metrics": ["Silhouette Score", "Inertia"],
                "expected_output": "Segment labels and per-cluster summary statistics.",
            }
        )

    return recs
