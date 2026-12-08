"""AI-Recommended Charts & Validated Chart Specification Builder from Real Data."""

from __future__ import annotations

from typing import Any, Dict, List
import pandas as pd


def recommend_charts(
    df: pd.DataFrame | None,
    capabilities: Dict[str, Any],
    profile: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Builds validated chart recommendations computed directly from the uploaded DataFrame."""
    if df is None or df.empty or not capabilities.get("is_tabular"):
        return []

    cols = capabilities.get("detected_columns", {})
    num_cols = cols.get("numeric", [])
    cat_cols = cols.get("categorical", [])
    date_cols = cols.get("datetime", [])
    geo_cols = cols.get("geography", [])

    recommendations: List[Dict[str, Any]] = []

    # 1. Date + Numeric -> Line Chart
    if date_cols and num_cols:
        dcol, ncol = date_cols[0], num_cols[0]
        try:
            temp = df[[dcol, ncol]].copy()
            temp[dcol] = pd.to_datetime(temp[dcol], errors="coerce")
            temp[ncol] = pd.to_numeric(temp[ncol], errors="coerce")
            temp = temp.dropna()
            if not temp.empty:
                temp["period"] = temp[dcol].dt.strftime("%Y-%m-%d")
                agg = temp.groupby("period", as_index=False)[ncol].sum().sort_values("period").tail(40)
                data_rows = [{"period": r["period"], ncol: round(float(r[ncol]), 2)} for _, r in agg.iterrows()]
                recommendations.append(
                    {
                        "chart_id": "chart-time-line",
                        "title": f"{ncol} Trend Over {dcol}",
                        "chart_type": "line",
                        "why_suitable": f"Combines chronological '{dcol}' with quantitative '{ncol}' to reveal growth and seasonality.",
                        "question_answered": f"How does {ncol} evolve over time?",
                        "columns_used": [dcol, ncol],
                        "what_to_look_for": "Sustained upward/downward slopes, weekend cycles, or sudden dips.",
                        "limitations": "Does not adjust for missing calendar dates or unrecorded external promotions.",
                        "chart_spec": {
                            "chart_type": "line",
                            "title": f"{ncol} Trend Over Time",
                            "x_key": "period",
                            "y_keys": [ncol],
                            "data": data_rows,
                        },
                    }
                )
        except Exception:
            pass

    # 2. Category + Numeric -> Bar Chart
    if cat_cols and num_cols:
        ccol, ncol = cat_cols[0], num_cols[0]
        try:
            temp = df[[ccol, ncol]].copy()
            temp[ccol] = temp[ccol].astype(str).str.strip()
            temp[ncol] = pd.to_numeric(temp[ncol], errors="coerce")
            temp = temp.dropna()
            if not temp.empty:
                agg = temp.groupby(ccol, as_index=False)[ncol].sum().sort_values(ncol, ascending=False).head(10)
                data_rows = [{ccol: str(r[ccol])[:28], ncol: round(float(r[ncol]), 2)} for _, r in agg.iterrows()]
                recommendations.append(
                    {
                        "chart_id": "chart-cat-bar",
                        "title": f"Top {ccol} by {ncol}",
                        "chart_type": "bar",
                        "why_suitable": f"Categorical dimension '{ccol}' compared across summed values of '{ncol}'.",
                        "question_answered": f"Which {ccol} segments contribute the highest {ncol}?",
                        "columns_used": [ccol, ncol],
                        "what_to_look_for": "Pareto concentration where top 2–3 groups drive the majority of total volume.",
                        "limitations": "Totals reflect sums without normalizing by group size.",
                        "chart_spec": {
                            "chart_type": "bar",
                            "title": f"Top {ccol} by {ncol}",
                            "x_key": ccol,
                            "y_keys": [ncol],
                            "data": data_rows,
                        },
                    }
                )
        except Exception:
            pass

    # 3. Geography -> Regional Bar Chart
    if geo_cols and (num_cols or cat_cols):
        gcol = geo_cols[0]
        try:
            if num_cols:
                ncol = num_cols[0]
                temp = df[[gcol, ncol]].copy()
                temp[ncol] = pd.to_numeric(temp[ncol], errors="coerce")
                temp = temp.dropna()
                agg = temp.groupby(gcol, as_index=False)[ncol].sum().sort_values(ncol, ascending=False).head(10)
                data_rows = [{gcol: str(r[gcol])[:24], ncol: round(float(r[ncol]), 2)} for _, r in agg.iterrows()]
                y_key = ncol
            else:
                agg = df[gcol].astype(str).value_counts().head(10).reset_index()
                agg.columns = [gcol, "record_count"]
                data_rows = agg.to_dict(orient="records")
                y_key = "record_count"
            recommendations.append(
                {
                    "chart_id": "chart-geo-bar",
                    "title": f"Geographic Distribution by {gcol}",
                    "chart_type": "bar",
                    "why_suitable": f"Geographic column '{gcol}' reveals spatial concentration across markets.",
                    "question_answered": f"Which {gcol} locations dominate activity?",
                    "columns_used": [gcol, y_key],
                    "what_to_look_for": "Under-served regions or concentrated logistics hubs.",
                    "limitations": "Aggregates at raw location label granularity.",
                    "chart_spec": {
                        "chart_type": "bar",
                        "title": f"Regional Distribution ({gcol})",
                        "x_key": gcol,
                        "y_keys": [y_key],
                        "data": data_rows,
                    },
                }
            )
        except Exception:
            pass

    # 4. Categorical Proportion -> Composition Bar / Pie
    if cat_cols:
        ccol = cat_cols[0]
        vc = df[ccol].astype(str).value_counts().head(6)
        if len(vc) >= 2:
            data_rows = [{"segment": str(k)[:24], "count": int(v)} for k, v in vc.items()]
            recommendations.append(
                {
                    "chart_id": "chart-cat-composition",
                    "title": f"Record Share by {ccol}",
                    "chart_type": "pie",
                    "why_suitable": f"Shows relative share of records across top '{ccol}' categories.",
                    "question_answered": f"How are records distributed across {ccol}?",
                    "columns_used": [ccol],
                    "what_to_look_for": "Imbalanced classes or dominant segments.",
                    "limitations": "Truncated to top 6 categories for readability.",
                    "chart_spec": {
                        "chart_type": "pie",
                        "title": f"Composition by {ccol}",
                        "x_key": "segment",
                        "y_keys": ["count"],
                        "data": data_rows,
                    },
                }
            )

    # 5. Two Numeric Variables -> Scatter Plot
    if len(num_cols) >= 2:
        c1, c2 = num_cols[0], num_cols[1]
        temp = df[[c1, c2]].apply(pd.to_numeric, errors="coerce").dropna().head(80)
        if len(temp) >= 5:
            data_rows = [{c1: round(float(r[c1]), 2), c2: round(float(r[c2]), 2)} for _, r in temp.iterrows()]
            recommendations.append(
                {
                    "chart_id": "chart-num-scatter",
                    "title": f"Relationship: {c1} vs {c2}",
                    "chart_type": "scatter",
                    "why_suitable": f"Compares two continuous numeric fields ('{c1}' and '{c2}') to detect linear relationships or clusters.",
                    "question_answered": f"Does {c2} tend to increase or decrease with {c1}?",
                    "columns_used": [c1, c2],
                    "what_to_look_for": "Diagonal patterns, clusters, or isolated extreme points.",
                    "limitations": "Visual correlation does not imply causation.",
                    "chart_spec": {
                        "chart_type": "scatter",
                        "title": f"{c1} vs {c2}",
                        "x_key": c1,
                        "y_keys": [c2],
                        "data": data_rows,
                    },
                }
            )

    return recommendations
