"""Evidence-Grounded AI Dataset Summary & Full Discovery Orchestrator."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import pandas as pd

from generative_ai.data_discovery.capability_detector import detect_capabilities
from generative_ai.data_discovery.chart_recommender import recommend_charts
from generative_ai.data_discovery.dataset_profiler import profile_tabular_dataframe
from generative_ai.data_discovery.document_analyzer import analyze_document
from generative_ai.data_discovery.domain_classifier import classify_domain
from generative_ai.data_discovery.ml_recommender import recommend_ml_approaches
from generative_ai.data_discovery.question_generator import generate_dataset_questions
from generative_ai.data_discovery.roadmap_generator import generate_personalized_roadmap
from generative_ai.data_discovery.semantic_analyzer import analyze_semantic_columns
from generative_ai.data_discovery.use_case_generator import generate_use_cases


def build_grounded_summary(
    dataset_name: str,
    file_classification: str,
    domain_info: Dict[str, Any],
    profile: Dict[str, Any],
    semantic_cols: List[Dict[str, Any]],
    capabilities: Dict[str, Any],
    doc_analysis: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Produces a beginner-friendly 10-question summary strictly grounded in computed metadata."""
    domain = domain_info["detected_domain"].replace("_", " ")
    if file_classification == "unstructured_text" and doc_analysis:
        return {
            "what_is_it_about": f"'{dataset_name}' is an unstructured {domain} document containing {doc_analysis['page_count']} page(s) and {doc_analysis['word_count']:,} words.",
            "one_row_represents": "Each extracted chunk represents a page or section from the uploaded document.",
            "what_it_contains": f"Text sections ({len(doc_analysis['key_sections'])} headings detected) and {doc_analysis['extracted_tables_count']} extracted tables.",
            "important_columns": doc_analysis["key_sections"][:4] or ["Document Text Pages"],
            "time_period": "Derived from document text if dates are referenced; no structured date column exists.",
            "relationships": "Cross-page narrative topics and extracted numerical mentions.",
            "data_quality_issues": "; ".join(doc_analysis["limitations"]) or "No scanned-image extraction issues detected.",
            "who_benefits": "Analysts, managers, and teams reviewing policy, financial, or operational reports.",
            "supported_decisions": "Document summarization, risk extraction, and page-grounded question answering.",
            "cannot_be_determined": "Time-series ML forecasting or SQL aggregations cannot run on unstructured text unless structured tables are available.",
        }

    num_cols = capabilities["detected_columns"]["numeric"]
    cat_cols = capabilities["detected_columns"]["categorical"]
    date_range = profile.get("date_range") or {}
    time_text = (
        f"{date_range['min_date']} to {date_range['max_date']} ({date_range['span_days']} days across '{date_range['column']}')"
        if date_range
        else "No timestamp column detected (snapshot dataset)."
    )
    ambiguous_cols = [c["column_name"] for c in semantic_cols if c.get("is_ambiguous")]
    issues: List[str] = []
    if profile.get("avg_missing_pct", 0) > 0:
        issues.append(f"Average missingness is {profile['avg_missing_pct']}%")
    if profile.get("duplicate_rows", 0) > 0:
        issues.append(f"{profile['duplicate_rows']} duplicate rows found")
    if ambiguous_cols:
        issues.append(f"Ambiguous column meanings: {', '.join(ambiguous_cols[:3])}")

    return {
        "what_is_it_about": f"'{dataset_name}' is a structured {domain} dataset with {profile['total_rows']:,} rows and {profile['total_columns']} columns.",
        "one_row_represents": (
            f"One record keyed by '{profile['candidate_primary_keys'][0]}'"
            if profile.get("candidate_primary_keys")
            else f"One individual {domain} observation or transaction record."
        ),
        "what_it_contains": f"{len(num_cols)} numeric metric(s), {len(cat_cols)} categorical dimension(s), and {len(capabilities['detected_columns']['datetime'])} date column(s).",
        "important_columns": (profile.get("candidate_primary_keys", []) + num_cols[:2] + cat_cols[:2])[:5],
        "time_period": time_text,
        "relationships": (
            f"Strongest numeric correlation: {profile['top_correlations'][0]['col_a']} & {profile['top_correlations'][0]['col_b']} (r={profile['top_correlations'][0]['pearson_r']})."
            if profile.get("top_correlations")
            else "No strong linear correlations (>= 0.35) detected among numeric columns."
        ),
        "data_quality_issues": "; ".join(issues) if issues else "Clean structure with 0 duplicates and minimal missing values.",
        "who_benefits": f"Business analysts, decision-makers, and {domain} teams seeking KPI tracking and pattern discovery.",
        "supported_decisions": "Performance comparison, segmentation, anomaly flagging" + (", and time-series forecasting." if capabilities["supports_forecasting"] else "."),
        "cannot_be_determined": (
            "Causation cannot be proven from observational correlations alone."
            + (" Time-series forecasting is disabled because no sufficient date history exists." if not capabilities["supports_forecasting"] else "")
        ),
    }


def run_full_data_discovery(
    dataset_name: str,
    original_filename: str,
    file_classification: str,
    df: Optional[pd.DataFrame] = None,
    document_data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Runs complete deterministic profiling + semantic + domain + capability + roadmap discovery."""
    if df is not None and not df.empty:
        profile = profile_tabular_dataframe(df)
        cols_list = [str(c) for c in df.columns]
    else:
        profile = {
            "total_rows": document_data.get("page_count", 1) if document_data else 0,
            "total_columns": 1,
            "duplicate_rows": 0,
            "avg_missing_pct": 0.0,
            "data_quality_score": 95.0,
            "numeric_columns": [],
            "categorical_columns": [],
            "date_columns": [],
            "candidate_primary_keys": [],
            "candidate_foreign_keys": [],
            "date_range": {},
            "top_correlations": [],
            "columns": [],
        }
        cols_list = []

    doc_analysis = analyze_document(document_data, original_filename)
    doc_text = doc_analysis["excerpt_preview"] if doc_analysis else ""
    domain_info = classify_domain(cols_list, doc_text)
    semantic_cols = analyze_semantic_columns(profile)
    capabilities = detect_capabilities(file_classification, profile, semantic_cols, document_data)

    domain = domain_info["detected_domain"]
    use_cases = generate_use_cases(domain, file_classification, capabilities, profile)
    roadmap_steps = generate_personalized_roadmap(dataset_name, domain, capabilities, profile)
    chart_recs = recommend_charts(df, capabilities, profile)
    ml_recs = recommend_ml_approaches(file_classification, capabilities, profile)
    questions = generate_dataset_questions(dataset_name, domain, capabilities)
    ai_summary = build_grounded_summary(dataset_name, file_classification, domain_info, profile, semantic_cols, capabilities, doc_analysis)

    return {
        "profile": profile,
        "domain_analysis": domain_info,
        "semantic_columns": semantic_cols,
        "capabilities": capabilities,
        "use_cases": use_cases,
        "roadmap_steps": roadmap_steps,
        "chart_recommendations": chart_recs,
        "ml_recommendations": ml_recs,
        "suggested_questions": questions,
        "document_analysis": doc_analysis,
        "ai_summary": ai_summary,
    }
