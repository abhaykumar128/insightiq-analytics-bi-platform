"""Agent 7: Structured Business Report Generation Agent."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict

from generative_ai.agents.analytics_agent import BusinessAnalyticsAgent
from generative_ai.agents.anomaly_agent import AnomalyInvestigationAgent
from generative_ai.agents.forecasting_agent import ForecastingAgent
from generative_ai.agents.recommendation_agent import RecommendationAgent


class ReportGenerationAgent:
    """Compiles evidence-grounded structured reports across 6 business domains."""

    REPORT_TITLES = {
        "executive": "Executive Business Intelligence Report",
        "sales": "Sales Performance & Revenue Trajectory Report",
        "customer": "Customer Intelligence & Retention Report",
        "operational": "Delivery SLA & Logistics Operations Report",
        "forecasting": "ML Demand & Revenue Forecasting Report",
        "risk": "Business Anomaly & Operational Risk Report",
    }

    def generate(
        self,
        report_type: str = "executive",
        cadence: str = "monthly",
        user_id: str = "default_analyst",
    ) -> Dict[str, Any]:
        period_days = 7 if cadence == "weekly" else 1 if cadence == "daily" else 30
        eval_days = max(7, period_days)

        analytics_res = BusinessAnalyticsAgent().run(period_days=eval_days)
        forecast_res = ForecastingAgent().run(target_metric="revenue", horizon_days=30)
        anomaly_res = AnomalyInvestigationAgent().run(limit=5)
        recs = RecommendationAgent().run(analytics_res, forecast_res, anomaly_res)

        comp = analytics_res["comparison"]
        fc = forecast_res["forecast"]
        anomalies = anomaly_res["anomalies"]

        title = f"{self.REPORT_TITLES.get(report_type, 'Business Intelligence Report')} ({cadence.title()})"
        report_id = f"rep-{uuid.uuid4().hex[:10]}"

        exec_summary = (
            f"Over {comp['current_period']}, net merchandise revenue totaled R$ {comp['current_revenue']:,.2f} "
            f"({comp['revenue_change_pct']:+.2f}% vs prior {eval_days} days) across {comp['current_orders']:,} orders "
            f"(AOV R$ {comp['current_aov']:,.2f}). "
        )
        if fc.get("available"):
            exec_summary += (
                f"Active ML model ({fc['model_name']}) forecasts R$ {fc['total_predicted']:,.2f} over the next 30 days "
                f"({fc['projected_change_pct']:+.2f}% vs prior 30d). "
            )
        exec_summary += f"{len(anomalies)} notable business anomalies were flagged for review."

        return {
            "report_id": report_id,
            "user_id": user_id,
            "report_type": report_type,
            "cadence": cadence,
            "title": title,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "report_payload": {
                "executive_summary": exec_summary,
                "key_business_metrics": {
                    "current_revenue_brl": comp["current_revenue"],
                    "previous_revenue_brl": comp["previous_revenue"],
                    "revenue_change_pct": comp["revenue_change_pct"],
                    "current_orders": comp["current_orders"],
                    "average_order_value_brl": comp["current_aov"],
                    "cancellation_rate_pct": comp["cancellation_rate_pct"],
                    "avg_delivery_days": comp["avg_delivery_days"],
                    "late_delivery_rate_pct": comp["late_delivery_rate_pct"],
                },
                "category_movers": comp["top_category_movers"],
                "forecasted_trends": {
                    "available": fc.get("available", False),
                    "model_name": fc.get("model_name"),
                    "model_version": fc.get("model_version"),
                    "total_predicted_30d": fc.get("total_predicted"),
                    "confidence_interval_90": [fc.get("total_lower_bound"), fc.get("total_upper_bound")] if fc.get("available") else None,
                    "validation_wape_pct": fc.get("val_metrics", {}).get("wape"),
                },
                "detected_anomalies": anomalies,
                "recommendations": recs,
            },
            "data_sources": [
                comp["data_source"],
                "analytics.v_daily_sales",
                "analytics.v_product_category_performance",
                "ml.model_registry",
                "ml.anomalies",
            ],
            "limitations": (
                "Product cost and margin data are not present in the Olist dataset; figures represent gross merchandise revenue. "
                "Forecast intervals widen with horizon and exclude unrecorded external campaigns."
            ),
        }
