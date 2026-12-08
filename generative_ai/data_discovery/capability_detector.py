"""Rule-Based Analytical Capability Detector (Prevents Unsupported Operations)."""

from __future__ import annotations

from typing import Any, Dict, List


def detect_capabilities(
    file_classification: str,
    profile: Dict[str, Any],
    semantic_cols: List[Dict[str, Any]],
    document_data: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Determines exact analytical, charting, and ML capabilities supported by the dataset."""
    is_tabular = file_classification in ("structured_tabular", "semi_structured", "mixed_document") and profile.get("total_rows", 0) > 0
    rows = profile.get("total_rows", 0)
    num_cols = [c["column_name"] for c in semantic_cols if c["dtype"] == "numeric"]
    cat_cols = [c["column_name"] for c in semantic_cols if c["dtype"] == "categorical"]
    date_cols = [c["column_name"] for c in semantic_cols if c["semantic_role"] == "timestamp"]
    geo_cols = [c["column_name"] for c in semantic_cols if c["semantic_role"] == "geography"]
    text_cols = [c["column_name"] for c in semantic_cols if c["semantic_role"] == "text"]
    target_cols = [c["column_name"] for c in semantic_cols if c["semantic_role"] == "target_or_status" and 2 <= c["unique_count"] <= 10]
    currency_cols = [c["column_name"] for c in semantic_cols if c["semantic_role"] == "currency_amount"]

    date_span_days = int(profile.get("date_range", {}).get("span_days", 0))
    unique_dates = int(profile.get("date_range", {}).get("unique_dates", 0))
    avg_missing = float(profile.get("avg_missing_pct", 0.0))

    has_document = document_data is not None and len(document_data.get("pages", [])) > 0

    return {
        "is_tabular": is_tabular,
        "has_document": has_document,
        "row_count": rows,
        "needs_cleaning": avg_missing > 5.0 or profile.get("duplicate_rows", 0) > 0,
        "supports_time_series": bool(date_cols and num_cols and unique_dates >= 7),
        "supports_forecasting": bool(date_cols and num_cols and unique_dates >= 30 and date_span_days >= 30),
        "supports_90d_forecasting": bool(date_cols and num_cols and unique_dates >= 180 and date_span_days >= 240),
        "supports_segmentation": bool(len(num_cols) >= 2 and rows >= 20),
        "supports_regression": bool(len(num_cols) >= 2 and rows >= 30),
        "supports_classification": bool(target_cols and (len(num_cols) + len(cat_cols)) >= 2 and rows >= 30),
        "supports_anomaly_detection": bool(len(num_cols) >= 1 and rows >= 20),
        "supports_geography": bool(geo_cols and (num_cols or cat_cols)),
        "supports_nlp_or_rag": bool(has_document or text_cols),
        "detected_columns": {
            "numeric": num_cols,
            "categorical": cat_cols,
            "datetime": date_cols,
            "geography": geo_cols,
            "currency": currency_cols,
            "candidate_targets": target_cols,
            "text": text_cols,
        },
        "date_span_days": date_span_days,
        "unique_dates": unique_dates,
    }
