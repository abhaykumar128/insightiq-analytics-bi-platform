"""Autonomous Business Insight Engine (Deduplicated Post-ETL & Post-ML Insights)."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from generative_ai.memory import AISessionStore
from generative_ai.tools import AnomalyTool, ForecastTool, KPITool, QualityTool


class AutonomousInsightEngine:
    """Generates verified, deduplicated business insights from warehouse KPIs, ML forecasts, and anomalies."""

    def __init__(self, store: AISessionStore | None = None) -> None:
        self.store = store or AISessionStore()

    def generate_and_persist_insights(self) -> List[Dict[str, Any]]:
        now_iso = datetime.now(timezone.utc).isoformat()
        comp = KPITool().get_period_comparison(period_days=30)
        fc = ForecastTool().get_forecast_bundle(target_metric="revenue", horizon_days=30)
        anom_res = AnomalyTool().get_anomalies_and_investigations(limit=5)
        quality = QualityTool().inspect_data_quality()

        generated: List[Dict[str, Any]] = []

        # 1. Period Revenue Shift Insight
        rev_chg = comp["revenue_change_pct"]
        rev_key = f"kpi_rev_{comp['current_period']}"
        generated.append(
            self.store.upsert_insight(
                rev_key,
                {
                    "insight_id": f"ins-{uuid.uuid4().hex[:8]}",
                    "dedup_key": rev_key,
                    "insight_category": "Sales Performance",
                    "business_metric": "Total Net Revenue",
                    "title": f"30-Day Revenue Shifted {rev_chg:+.2f}%",
                    "summary": (
                        f"Net merchandise revenue reached R$ {comp['current_revenue']:,.2f} ({rev_chg:+.2f}% vs prior 30d) "
                        f"across {comp['current_orders']:,} orders."
                    ),
                    "severity": "High" if abs(rev_chg) >= 12.0 else "Medium" if abs(rev_chg) >= 5.0 else "Low",
                    "supporting_data": {"current_revenue": comp["current_revenue"], "previous_revenue": comp["previous_revenue"], "pct_change": rev_chg},
                    "source_reference": "KPITool / analytics.v_daily_sales",
                    "recommended_investigation": "Inspect top category movers and order volume vs AOV decomposition.",
                    "review_status": "new",
                    "generated_at": now_iso,
                },
            )
        )

        # 2. Top Category Driver Insight
        if comp.get("top_category_movers"):
            top_c = comp["top_category_movers"][0]
            cat_key = f"cat_mover_{top_c['category']}_{comp['current_period']}"
            generated.append(
                self.store.upsert_insight(
                    cat_key,
                    {
                        "insight_id": f"ins-{uuid.uuid4().hex[:8]}",
                        "dedup_key": cat_key,
                        "insight_category": "Category Intelligence",
                        "business_metric": "Category Revenue",
                        "title": f"Top Category Mover: {top_c['category']} ({top_c['pct_change']:+.2f}%)",
                        "summary": f"{top_c['category']} generated R$ {top_c['current_revenue']:,.2f} vs R$ {top_c['previous_revenue']:,.2f} in the prior period.",
                        "severity": "Medium",
                        "supporting_data": top_c,
                        "source_reference": "KPITool / analytics.v_product_category_performance",
                        "recommended_investigation": "Review inventory depth and seller fulfillment metrics for this category.",
                        "review_status": "new",
                        "generated_at": now_iso,
                    },
                )
            )

        # 3. ML Forecast Demand Insight
        if fc.get("available"):
            fc_key = f"ml_fc_{fc['model_id']}"
            generated.append(
                self.store.upsert_insight(
                    fc_key,
                    {
                        "insight_id": f"ins-{uuid.uuid4().hex[:8]}",
                        "dedup_key": fc_key,
                        "insight_category": "Predictive Demand",
                        "business_metric": "30-Day Revenue Forecast",
                        "title": f"ML Model Projects {fc['projected_change_pct']:+.2f}% Revenue Trajectory",
                        "summary": (
                            f"{fc['model_name']} projects R$ {fc['total_predicted']:,.2f} over the next 30 days "
                            f"(90% interval: R$ {fc['total_lower_bound']:,.2f}–{fc['total_upper_bound']:,.2f})."
                        ),
                        "severity": "Medium" if abs(fc["projected_change_pct"]) >= 5.0 else "Low",
                        "supporting_data": {"model_id": fc["model_id"], "projected_change_pct": fc["projected_change_pct"]},
                        "source_reference": f"ForecastTool / {fc['model_id']}",
                        "recommended_investigation": "Align inventory & carrier SLA buffers with the forecasted range.",
                        "review_status": "new",
                        "generated_at": now_iso,
                    },
                )
            )

        # 4. Top Business Anomaly Insights
        for anom in anom_res.get("anomalies", [])[:3]:
            a_key = f"anom_ins_{anom['anomaly_id']}"
            generated.append(
                self.store.upsert_insight(
                    a_key,
                    {
                        "insight_id": f"ins-{uuid.uuid4().hex[:8]}",
                        "dedup_key": a_key,
                        "insight_category": "Business Anomaly",
                        "business_metric": anom["metric_label"],
                        "title": f"{anom['severity']} Anomaly: {anom['metric_label']} ({anom['percentage_deviation']:+.1f}%)",
                        "summary": f"Observed {anom['observed_value']} vs expected {anom['expected_min']}–{anom['expected_max']} on {anom['metric_date']}.",
                        "severity": anom["severity"],
                        "supporting_data": {"anomaly_id": anom["anomaly_id"], "score": anom["anomaly_score"]},
                        "source_reference": f"AnomalyTool / {anom['anomaly_id']}",
                        "recommended_investigation": "Open Business Investigation Center to inspect dimensional factors.",
                        "review_status": "new",
                        "generated_at": now_iso,
                    },
                )
            )

        # 5. Data Quality Completeness Check
        q_key = f"dq_{quality['date_range']}"
        generated.append(
            self.store.upsert_insight(
                q_key,
                {
                    "insight_id": f"ins-{uuid.uuid4().hex[:8]}",
                    "dedup_key": q_key,
                    "insight_category": "Data Quality",
                    "business_metric": "Warehouse Calendar Completeness",
                    "title": f"Data Completeness Verified at {quality['composite_score_pct']}%",
                    "summary": f"Observed {quality.get('total_days_observed', 0)} days across {quality.get('date_range', '')} with {quality.get('missing_calendar_days', 0)} missing calendar dates.",
                    "severity": "High" if quality["composite_score_pct"] < 95.0 else "Low",
                    "supporting_data": quality,
                    "source_reference": "QualityTool",
                    "recommended_investigation": "Confirm ETL staging logs if completeness drops below 95%.",
                    "review_status": "new",
                    "generated_at": now_iso,
                },
            )
        )

        return self.store.list_insights()
