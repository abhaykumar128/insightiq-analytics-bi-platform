"""'What Can I Do With This Data?' Use Case Recommendation Generator."""

from __future__ import annotations

from typing import Any, Dict, List


def generate_use_cases(
    domain: str,
    file_classification: str,
    capabilities: Dict[str, Any],
    profile: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Generates dynamic, readiness-validated business use cases for any uploaded dataset or document."""
    use_cases: List[Dict[str, Any]] = []
    cols = capabilities.get("detected_columns", {})
    num_cols = cols.get("numeric", [])
    cat_cols = cols.get("categorical", [])
    date_cols = cols.get("datetime", [])
    geo_cols = cols.get("geography", [])
    targets = cols.get("candidate_targets", [])
    needs_clean = capabilities.get("needs_cleaning", False)

    # Document / Unstructured Text Use Cases
    if capabilities.get("has_document"):
        use_cases.extend(
            [
                {
                    "use_case_id": "uc-doc-summary",
                    "name": "Executive Document Summarization & Key Findings",
                    "simple_explanation": "Extract main takeaways, numeric mentions, and key sections from your uploaded document.",
                    "business_problem_solved": "Saves hours of manual reading across lengthy PDF/DOCX business reports.",
                    "required_columns": ["Extracted Text Pages"],
                    "available_columns": ["Document Text"],
                    "missing_requirements": [],
                    "recommended_method": "Page-Grounded Document Extraction & RAG",
                    "recommended_chart": "Key Metrics Summary Card",
                    "suitable_algorithm": "FAISS Semantic Retrieval + Grounded Summarization",
                    "expected_output": "Page-cited summary, extracted figures, and identified risk excerpts.",
                    "relevant_page": "/data-discovery",
                    "difficulty_level": "Beginner",
                    "readiness_status": "Ready to use",
                },
                {
                    "use_case_id": "uc-doc-qa",
                    "name": "Document Question Answering (RAG Copilot)",
                    "simple_explanation": "Ask natural language questions directly about clauses, numbers, and findings inside your document.",
                    "business_problem_solved": "Finds exact answers with page references without guessing.",
                    "required_columns": ["Extracted Text Sections"],
                    "available_columns": ["Document Pages"],
                    "missing_requirements": [],
                    "recommended_method": "Semantic Chunk Search + Evidence Citation",
                    "recommended_chart": "Evidence Table",
                    "suitable_algorithm": "FAISS Vector Retrieval",
                    "expected_output": "Page-cited answers and risk flags.",
                    "relevant_page": "/ai-copilot",
                    "difficulty_level": "Beginner",
                    "readiness_status": "Ready to use",
                },
            ]
        )

    if not capabilities.get("is_tabular"):
        # Explicitly communicate that forecasting is not supported on pure text
        use_cases.append(
            {
                "use_case_id": "uc-doc-forecast-blocked",
                "name": "Numerical Time-Series Sales Forecasting",
                "simple_explanation": "Predict future revenue or volume using historical timestamps and numeric values.",
                "business_problem_solved": "Forward demand and capacity planning.",
                "required_columns": ["Timestamp column", "Numeric target metric", "30+ historical dates"],
                "available_columns": [],
                "missing_requirements": ["Structured tabular time-series rows"],
                "recommended_method": "XGBoost / Seasonal Baseline",
                "recommended_chart": "Forecast Line Chart",
                "suitable_algorithm": None,
                "expected_output": "Unavailable until structured time-series tables are uploaded.",
                "relevant_page": "/data-ingestion",
                "difficulty_level": "Intermediate",
                "readiness_status": "Not supported by this dataset",
            }
        )
        return use_cases

    # Tabular Use Case 1: Exploratory Category / Metric Breakdown
    if cat_cols and num_cols:
        use_cases.append(
            {
                "use_case_id": "uc-category-perf",
                "name": f"{domain.replace('_', ' ').title()} Segment Performance Breakdown",
                "simple_explanation": f"Compare '{num_cols[0]}' across groups in '{cat_cols[0]}' to find top performers and laggards.",
                "business_problem_solved": "Identifies which segments contribute the most value or need attention.",
                "required_columns": ["Categorical column", "Numeric measure"],
                "available_columns": [cat_cols[0], num_cols[0]],
                "missing_requirements": [],
                "recommended_method": "Grouped Aggregation & Pareto Ranking",
                "recommended_chart": "Bar Chart",
                "suitable_algorithm": "Deterministic SQL Group-By",
                "expected_output": f"Ranked breakdown of {num_cols[0]} by {cat_cols[0]}.",
                "relevant_page": "/data-discovery",
                "difficulty_level": "Beginner",
                "readiness_status": "Requires data cleaning" if needs_clean else "Ready to use",
            }
        )

    # Tabular Use Case 2: Chronological Trend & Forecasting
    if date_cols and num_cols:
        ts_ready = capabilities.get("supports_time_series", False)
        fc_ready = capabilities.get("supports_forecasting", False)
        use_cases.append(
            {
                "use_case_id": "uc-time-trend",
                "name": "Historical Time-Series Trend Analysis",
                "simple_explanation": f"Track how '{num_cols[0]}' changes over '{date_cols[0]}' to spot seasonality and growth.",
                "business_problem_solved": "Monitors business momentum and period-over-period shifts.",
                "required_columns": ["Date/Time column", "Numeric metric", "7+ unique dates"],
                "available_columns": [date_cols[0], num_cols[0]],
                "missing_requirements": [] if ts_ready else ["At least 7 unique chronological dates"],
                "recommended_method": "Chronological Aggregation",
                "recommended_chart": "Line / Area Chart",
                "suitable_algorithm": "Rolling Averages",
                "expected_output": "Time-series trajectory & growth comparison.",
                "relevant_page": "/sales-analytics",
                "difficulty_level": "Beginner",
                "readiness_status": "Ready to use" if ts_ready else "Insufficient historical data",
            }
        )
        use_cases.append(
            {
                "use_case_id": "uc-forecasting",
                "name": "AI Demand & Metric Forecasting",
                "simple_explanation": f"Forecast future values of '{num_cols[0]}' for 7–30 days with uncertainty intervals.",
                "business_problem_solved": "Enables proactive budgeting, staffing, or inventory planning.",
                "required_columns": ["Date column", "Numeric measure", "30+ unique daily dates"],
                "available_columns": [date_cols[0], num_cols[0]],
                "missing_requirements": [] if fc_ready else [f"Need 30+ unique dates (currently {capabilities.get('unique_dates', 0)})"],
                "recommended_method": "Chronological ML Backtesting",
                "recommended_chart": "Forecast Chart with Confidence Band",
                "suitable_algorithm": "Seasonal Naive / XGBoost / LSTM",
                "expected_output": "Future predictions with MAE/RMSE validation metrics.",
                "relevant_page": "/sales-forecasting",
                "difficulty_level": "Intermediate",
                "readiness_status": "Ready to use" if fc_ready else "Insufficient historical data",
            }
        )
    else:
        use_cases.append(
            {
                "use_case_id": "uc-forecast-missing-date",
                "name": "Time-Series Trend & Forecasting",
                "simple_explanation": "Track trends and predict future values over time.",
                "business_problem_solved": "Forward demand planning.",
                "required_columns": ["Timestamp / Date column", "Numeric measure"],
                "available_columns": num_cols[:2],
                "missing_requirements": ["Valid Date/Timestamp column"],
                "recommended_method": "Time-Series Analysis",
                "recommended_chart": "Line Chart",
                "suitable_algorithm": None,
                "expected_output": "Requires uploading a dataset containing a date column.",
                "relevant_page": "/data-discovery",
                "difficulty_level": "Intermediate",
                "readiness_status": "Requires additional data",
            }
        )

    # Tabular Use Case 3: Anomaly Detection
    if capabilities.get("supports_anomaly_detection"):
        use_cases.append(
            {
                "use_case_id": "uc-anomaly",
                "name": "Automated Outlier & Anomaly Detection",
                "simple_explanation": f"Scan numeric fields ({', '.join(num_cols[:3])}) for unexpected spikes, drops, or abnormal behavior.",
                "business_problem_solved": "Catches operational glitches, billing errors, or sudden demand shifts early.",
                "required_columns": ["Numeric metric(s)", "20+ records"],
                "available_columns": num_cols[:4],
                "missing_requirements": [],
                "recommended_method": "Unsupervised Outlier Scoring",
                "recommended_chart": "Scatter / Anomaly Timeline",
                "suitable_algorithm": "Isolation Forest + Statistical Z-Score",
                "expected_output": "Flagged anomalous records/dates with severity and deviation %.",
                "relevant_page": "/anomaly-monitor",
                "difficulty_level": "Intermediate",
                "readiness_status": "Requires data cleaning" if needs_clean else "Ready to use",
            }
        )

    # Tabular Use Case 4: Segmentation / Clustering
    if capabilities.get("supports_segmentation"):
        use_cases.append(
            {
                "use_case_id": "uc-clustering",
                "name": "Behavioral Segmentation & Clustering",
                "simple_explanation": f"Group records into natural clusters using {', '.join(num_cols[:3])} without needing predefined labels.",
                "business_problem_solved": "Discovers distinct customer tiers, product groups, or employee cohorts.",
                "required_columns": ["2+ numeric features", "20+ records"],
                "available_columns": num_cols[:4],
                "missing_requirements": [],
                "recommended_method": "Unsupervised Clustering",
                "recommended_chart": "Scatter Plot",
                "suitable_algorithm": "K-Means / DBSCAN",
                "expected_output": "Cluster profiles showing distinct group behaviors.",
                "relevant_page": "/data-discovery",
                "difficulty_level": "Intermediate",
                "readiness_status": "Requires data cleaning" if needs_clean else "Ready to use",
            }
        )

    # Tabular Use Case 5: Supervised Classification (or note missing target)
    if targets:
        target_name = targets[0]
        note_ethics = " (Note: Do not use for automated individual HR/credit decisions without human review.)" if domain in ("human_resources", "banking") else ""
        use_cases.append(
            {
                "use_case_id": "uc-classification",
                "name": f"Outcome Driver Analysis for '{target_name}'",
                "simple_explanation": f"Identify which features correlate most strongly with '{target_name}'.{note_ethics}",
                "business_problem_solved": "Surfaces measurable risk or conversion factors associated with key outcomes.",
                "required_columns": ["Categorical target column (2–10 classes)", "2+ predictor features"],
                "available_columns": [target_name] + (num_cols + cat_cols)[:3],
                "missing_requirements": [],
                "recommended_method": "Supervised Classification + Feature Importance",
                "recommended_chart": "Feature Importance Bar Chart",
                "suitable_algorithm": "Logistic Regression / Random Forest / XGBoost Classifier",
                "expected_output": "Precision/Recall evaluation and top predictive drivers.",
                "relevant_page": "/data-discovery",
                "difficulty_level": "Advanced",
                "readiness_status": "Ready to use" if capabilities.get("supports_classification") else "Insufficient historical data",
            }
        )
    elif domain in ("banking", "human_resources"):
        use_cases.append(
            {
                "use_case_id": "uc-missing-target",
                "name": "Supervised Fraud / Attrition Classification",
                "simple_explanation": "Train a classifier to predict labeled fraud or attrition events.",
                "business_problem_solved": "Early risk flagging.",
                "required_columns": ["Verified binary target label (e.g. is_fraud, attrition)"],
                "available_columns": num_cols[:2],
                "missing_requirements": ["Verified target label column"],
                "recommended_method": "Unsupervised Anomaly Detection recommended instead",
                "recommended_chart": "Distribution Chart",
                "suitable_algorithm": None,
                "expected_output": "Cannot train supervised classifier without ground-truth labels.",
                "relevant_page": "/data-discovery",
                "difficulty_level": "Advanced",
                "readiness_status": "Requires additional data",
            }
        )

    # Tabular Use Case 6: Geographic Analysis
    if capabilities.get("supports_geography"):
        use_cases.append(
            {
                "use_case_id": "uc-geo",
                "name": "Geographic Regional Distribution",
                "simple_explanation": f"Compare performance across '{geo_cols[0]}' to uncover regional concentrations.",
                "business_problem_solved": "Optimizes regional logistics, marketing spend, or coverage.",
                "required_columns": ["Geography column (state/city/region)", "Metric column"],
                "available_columns": [geo_cols[0]] + num_cols[:1],
                "missing_requirements": [],
                "recommended_method": "Regional Aggregation",
                "recommended_chart": "Regional Bar / Geo Map",
                "suitable_algorithm": "Deterministic Spatial Aggregation",
                "expected_output": "State/region rankings and distribution share.",
                "relevant_page": "/geographic-analytics",
                "difficulty_level": "Beginner",
                "readiness_status": "Ready to use",
            }
        )

    return use_cases
