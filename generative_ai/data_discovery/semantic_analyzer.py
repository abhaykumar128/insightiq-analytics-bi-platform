"""Semantic Column Meaning Analyzer with Ambiguity Flagging."""

from __future__ import annotations

from typing import Any, Dict, List


def analyze_semantic_columns(profile: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Infers semantic business meanings for columns and flags ambiguous fields explicitly."""
    results: List[Dict[str, Any]] = []
    for col in profile.get("columns", []):
        name = col["column_name"]
        low = name.lower()
        dtype = col["dtype"]
        unique_cnt = col["unique_count"]
        ambiguous = False

        if dtype == "datetime" or any(k in low for k in ("date", "timestamp", "time", "created_at")):
            role = "timestamp"
            conf = 0.92
            exp = "Represents an event or transaction timestamp used for chronological trends."
        elif any(k in low for k in ("_id", "uuid", "code")) or low == "id":
            role = "identifier"
            conf = 0.90
            exp = "Entity or record identifier used for counting unique records or joining."
        elif any(k in low for k in ("state", "city", "country", "region", "zip", "lat", "lng", "location")):
            role = "geography"
            conf = 0.88
            exp = "Geographic attribute enabling regional breakdowns."
        elif any(k in low for k in ("email", "phone", "ssn", "passport", "address")):
            role = "contact_or_pii"
            conf = 0.93
            exp = "Sensitive personal/contact identifier; mask or exclude from public charts."
        elif any(k in low for k in ("revenue", "sales", "price", "salary", "cost", "freight", "balance", "payment")):
            role = "currency_amount"
            conf = 0.86
            exp = "Monetary metric (verify currency unit and gross vs net meaning before summing)."
        elif "amount" in low or "value" in low or "total" in low:
            role = "currency_amount"
            conf = 0.65
            ambiguous = True
            exp = "Ambiguous numeric magnitude ('amount'/'value'): may represent revenue, transaction sum, quantity, or score. Verify before treating as revenue."
        elif any(k in low for k in ("fraud", "churn", "attrition", "default", "target", "label", "outcome", "status")):
            role = "target_or_status"
            conf = 0.78
            ambiguous = unique_cnt > 10
            exp = "Categorical outcome, operational status, or candidate classification target."
        elif dtype == "numeric":
            role = "numeric_measure"
            conf = 0.80
            exp = "Quantitative measurement suitable for averages, distributions, and correlations."
        elif dtype == "categorical":
            role = "category"
            conf = 0.82
            exp = "Grouping dimension suitable for segmented comparisons and bar/composition charts."
        else:
            role = "text"
            conf = 0.65
            ambiguous = True
            exp = "Free-text or high-cardinality field suitable for text search or NLP summarization."

        results.append(
            {
                "column_name": name,
                "dtype": dtype,
                "semantic_role": role,
                "confidence": conf,
                "explanation": exp,
                "is_ambiguous": ambiguous,
                "missing_count": col["missing_count"],
                "missing_pct": col["missing_pct"],
                "unique_count": unique_cnt,
                "sample_values": col["sample_values"],
                "stats": col["stats"],
            }
        )
    return results
