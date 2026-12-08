"""Personalized Dataset-Adapted Step-by-Step Analytics Roadmap Generator."""

from __future__ import annotations

from typing import Any, Dict, List


def generate_personalized_roadmap(
    dataset_name: str,
    domain: str,
    capabilities: Dict[str, Any],
    profile: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Generates a tailored step-by-step analytics roadmap conditioned on actual dataset properties."""
    steps: List[Dict[str, Any]] = []
    step_no = 1

    # Step 1: Always Understand Your Dataset (already completed once discovery runs, or in_progress)
    steps.append(
        {
            "step_number": step_no,
            "title": "Understand Your Dataset",
            "purpose": "Review columns, row grain, date coverage, and semantic meanings.",
            "simple_explanation": f"Inspect what each column in '{dataset_name}' ({domain.replace('_', ' ')}) represents before charting or modeling.",
            "required_data": "Uploaded dataset metadata & profile",
            "recommended_action": "Verify the detected business domain and confirm ambiguous column meanings.",
            "destination_page": "/data-discovery",
            "expected_output": "Verified column dictionary and plain-English dataset summary.",
            "status": "completed",
            "optional": False,
            "prerequisites": [],
            "help_tip": "You can manually rename ambiguous columns or correct the detected domain on the AI Data Discovery page.",
        }
    )
    step_no += 1

    if capabilities.get("has_document") and not capabilities.get("is_tabular"):
        steps.extend(
            [
                {
                    "step_number": step_no,
                    "title": "Inspect Extracted Text & Risks",
                    "purpose": "Review page-by-page document sections, extracted numbers, and flagged risk clauses.",
                    "simple_explanation": "Read the structured summary extracted safely from your document.",
                    "required_data": "Parsed PDF/DOCX/TXT pages",
                    "recommended_action": "Review extracted metrics and verify scanned-page limitations.",
                    "destination_page": "/data-discovery",
                    "expected_output": "Page-cited summary and risk highlights.",
                    "status": "in_progress",
                    "optional": False,
                    "prerequisites": [1],
                    "help_tip": "Scanned image pages without selectable text require OCR.",
                },
                {
                    "step_number": step_no + 1,
                    "title": "Ask Questions with AI Document Copilot",
                    "purpose": "Query specific facts, risks, or comparisons inside your document.",
                    "simple_explanation": "Use natural language to ask the AI Copilot questions grounded in your active document.",
                    "required_data": "Active document selected in workspace",
                    "recommended_action": "Open AI Business Copilot and try the suggested document questions.",
                    "destination_page": "/ai-copilot",
                    "expected_output": "Evidence-grounded document Q&A session.",
                    "status": "pending",
                    "optional": False,
                    "prerequisites": [step_no],
                    "help_tip": "Every response cites your active document.",
                },
                {
                    "step_number": step_no + 2,
                    "title": "Generate & Save Summary Report",
                    "purpose": "Export your findings for stakeholders.",
                    "simple_explanation": "Save your analysis and download structured CSV/PDF reports.",
                    "required_data": "Completed document analysis",
                    "recommended_action": "Save your analysis or export a report from AI Report Center.",
                    "destination_page": "/ai-reports",
                    "expected_output": "Downloadable report persisted in My Workspace.",
                    "status": "pending",
                    "optional": True,
                    "prerequisites": [step_no + 1],
                    "help_tip": "Saved reports stay available even after closing your browser.",
                },
            ]
        )
        return steps

    # Tabular Roadmap tailored to quality, time-series, and ML readiness
    needs_clean = capabilities.get("needs_cleaning", False)
    steps.append(
        {
            "step_number": step_no,
            "title": "Check Data Quality",
            "purpose": f"Inspect missing values ({profile.get('avg_missing_pct', 0)}%) and duplicates ({profile.get('duplicate_rows', 0)} rows).",
            "simple_explanation": "Make sure missing fields or duplicate rows do not distort averages or charts.",
            "required_data": "Column null & duplicate statistics",
            "recommended_action": "Open Data Quality to audit completeness and anomalous nulls." if needs_clean else "Confirm your quality score meets analytics standards.",
            "destination_page": "/data-quality",
            "expected_output": f"Data quality score ({profile.get('data_quality_score', 100)}%) verified.",
            "status": "in_progress" if needs_clean else "completed",
            "optional": False,
            "prerequisites": [1],
            "help_tip": "High missing values or duplicates should be addressed before training ML models.",
        }
    )
    step_no += 1

    steps.append(
        {
            "step_number": step_no,
            "title": "Explore Charts & Distributions",
            "purpose": "Visualize patterns across your actual columns.",
            "simple_explanation": "Preview AI-recommended charts tailored to your exact numeric, categorical, and date columns.",
            "required_data": "Profiled tabular columns",
            "recommended_action": "Explore recommended charts on AI Data Discovery or Dataset Explorer and save key visuals.",
            "destination_page": "/dataset-explorer",
            "expected_output": "Saved interactive charts in My Workspace.",
            "status": "pending",
            "optional": False,
            "prerequisites": [2],
            "help_tip": "Only mathematically valid chart types are recommended for your columns.",
        }
    )
    step_no += 1

    if capabilities.get("supports_time_series"):
        steps.append(
            {
                "step_number": step_no,
                "title": "Analyze Chronological Trends",
                "purpose": "Inspect growth, seasonality, and period comparisons.",
                "simple_explanation": f"Track changes across '{capabilities['detected_columns']['datetime'][0]}' to spot peak and low periods.",
                "required_data": "Date column + Numeric measure",
                "recommended_action": "Inspect time-series charts and Business Analytics views.",
                "destination_page": "/business-analytics",
                "expected_output": "Period-over-period growth trends.",
                "status": "pending",
                "optional": False,
                "prerequisites": [3],
                "help_tip": "Use the header date presets to compare recent windows.",
            }
        )
        step_no += 1

    if capabilities.get("supports_forecasting"):
        steps.append(
            {
                "step_number": step_no,
                "title": "Predict Future Performance",
                "purpose": "Generate validated 7–30 day forecasts with uncertainty bands.",
                "simple_explanation": "Compare statistical baselines, XGBoost, and LSTM using chronological splits.",
                "required_data": f"{capabilities.get('unique_dates', 0)} unique historical dates available",
                "recommended_action": "Review Sales Forecasting & ML Model Management to inspect predictions and MAE/RMSE scores.",
                "destination_page": "/sales-forecasting",
                "expected_output": "Validated forecast curve with 90% prediction intervals.",
                "status": "pending",
                "optional": True,
                "prerequisites": [step_no - 1],
                "help_tip": "Prediction intervals show the expected error range, not guaranteed outcomes.",
            }
        )
        step_no += 1

    if capabilities.get("supports_anomaly_detection"):
        steps.append(
            {
                "step_number": step_no,
                "title": "Detect Unusual Patterns & Anomalies",
                "purpose": "Automatically surface abnormal spikes or drops.",
                "simple_explanation": "Run Isolation Forest and statistical baselines to highlight unusual rows or days.",
                "required_data": "Numeric metrics",
                "recommended_action": "Open Anomaly Monitor to review outlier severity and dimensional drivers.",
                "destination_page": "/anomaly-monitor",
                "expected_output": "Prioritized anomaly alerts with investigation reports.",
                "status": "pending",
                "optional": True,
                "prerequisites": [3],
                "help_tip": "Not every anomaly is fraud; check calendar events and missing ingestion first.",
            }
        )
        step_no += 1

    steps.append(
        {
            "step_number": step_no,
            "title": "Ask the AI Business Copilot",
            "purpose": "Query your active dataset in plain English.",
            "simple_explanation": "Ask follow-up questions and receive verified calculations, SQL, and charts grounded in this dataset.",
            "required_data": "Active dataset selected in workspace",
            "recommended_action": "Open AI Business Copilot and run one of the dataset-specific suggested questions.",
            "destination_page": "/ai-copilot",
            "expected_output": "Saved AI conversation with evidence citations.",
            "status": "pending",
            "optional": False,
            "prerequisites": [3],
            "help_tip": "Conversations are automatically saved so you can resume after closing the tab.",
        }
    )
    step_no += 1

    steps.append(
        {
            "step_number": step_no,
            "title": "Generate & Save Executive Report",
            "purpose": "Compile findings, charts, and limitations into a shareable artifact.",
            "simple_explanation": "Save your analytical progress and export CSV/PDF reports.",
            "required_data": "Completed dataset exploration",
            "recommended_action": "Generate a report in AI Report Center and review it in My Workspace -> Saved Reports.",
            "destination_page": "/ai-reports",
            "expected_output": "Persisted executive report ready for export.",
            "status": "pending",
            "optional": True,
            "prerequisites": [step_no - 1],
            "help_tip": "Reports document data limitations alongside every finding.",
        }
    )

    return steps
