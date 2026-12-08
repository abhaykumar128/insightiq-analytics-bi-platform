"""Dataset-Specific Suggested Copilot Questions Generator."""

from __future__ import annotations

from typing import Any, Dict, List


def generate_dataset_questions(
    dataset_name: str,
    domain: str,
    capabilities: Dict[str, Any],
) -> List[str]:
    """Generates non-generic questions grounded in the dataset's actual columns or document type."""
    if capabilities.get("has_document") and not capabilities.get("is_tabular"):
        return [
            f"Summarize the key findings inside {dataset_name}.",
            "Which risks, warnings, or delays are mentioned in this document?",
            "What numerical figures or tables were extracted from this document?",
            "What questions can and cannot be answered from this document?",
        ]

    cols = capabilities.get("detected_columns", {})
    num_cols = cols.get("numeric", [])
    cat_cols = cols.get("categorical", [])
    date_cols = cols.get("datetime", [])

    questions = [f"What information does {dataset_name} contain and how clean is it?"]
    if cat_cols and num_cols:
        questions.append(f"Which {cat_cols[0]} groups have the highest total {num_cols[0]}?")
    if date_cols and num_cols:
        questions.append(f"What is the trend of {num_cols[0]} over {date_cols[0]}?")
    if capabilities.get("supports_forecasting") and num_cols:
        questions.append(f"Can we forecast future {num_cols[0]} and what uncertainty applies?")
    if capabilities.get("supports_anomaly_detection") and num_cols:
        questions.append(f"Are there any unusual outliers or anomalies in {num_cols[0]}?")
    questions.append("What business decisions can I make using this dataset, and what data is missing?")
    return questions[:6]
