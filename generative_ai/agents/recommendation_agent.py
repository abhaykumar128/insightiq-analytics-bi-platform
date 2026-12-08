"""Agent 6: Evidence-Based Business Recommendation Specialist Agent."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List


class RecommendationAgent:
    """Generates non-prescriptive, evidence-grounded business recommendations without fabricated ROI."""

    def run(
        self,
        analytics_res: Dict[str, Any] | None = None,
        forecast_res: Dict[str, Any] | None = None,
        anomaly_res: Dict[str, Any] | None = None,
    ) -> List[Dict[str, Any]]:
        recommendations: List[Dict[str, Any]] = []
        now_iso = datetime.now(timezone.utc).isoformat()

        # 1. Analytics-driven recommendations
        comp = (analytics_res or {}).get("comparison", {})
        if comp:
            if comp.get("revenue_change_pct", 0.0) < -3.0:
                recommendations.append(
                    {
                        "recommendation_id": f"rec-{uuid.uuid4().hex[:8]}",
                        "business_problem": f"Recent period revenue declined by {comp['revenue_change_pct']}% vs prior {comp['period_days']} days.",
                        "supporting_evidence": (
                            f"Order volume shifted {comp.get('orders_change_pct', 0)}% and AOV shifted {comp.get('aov_change_pct', 0)}% "
                            f"over {comp.get('current_period', 'recent window')}."
                        ),
                        "recommended_action": "Review top declining product categories and audit conversion funnel / promotional cadence.",
                        "priority": "High",
                        "expected_qualitative_benefit": "Helps pinpoint demand contraction vs pricing pressure before budget reallocation.",
                        "uncertainty_limitation": "Observed period delta reflects historical association and may reflect seasonal calendar timing.",
                        "status": "open",
                        "created_at": now_iso,
                    }
                )
            if comp.get("late_delivery_rate_pct", 0.0) > 6.5:
                recommendations.append(
                    {
                        "recommendation_id": f"rec-{uuid.uuid4().hex[:8]}",
                        "business_problem": f"Late delivery rate averaged {comp['late_delivery_rate_pct']}% (avg transit {comp.get('avg_delivery_days')} days).",
                        "supporting_evidence": "Derived from warehouse order delivery SLA timestamps in analytics.v_delivery_performance.",
                        "recommended_action": "Review carrier dispatch SLAs and seller handling buffers in states with elevated late rates (e.g. RJ, BA).",
                        "priority": "Medium",
                        "expected_qualitative_benefit": "May improve customer review scores and reduce delivery-related support tickets.",
                        "uncertainty_limitation": "Carrier transit performance depends on third-party regional logistics beyond platform control.",
                        "status": "open",
                        "created_at": now_iso,
                    }
                )

        # 2. Forecast-driven recommendations
        fc = (forecast_res or {}).get("forecast", {})
        if fc and fc.get("available"):
            proj = fc.get("projected_change_pct", 0.0)
            if proj >= 4.0:
                recommendations.append(
                    {
                        "recommendation_id": f"rec-{uuid.uuid4().hex[:8]}",
                        "business_problem": f"ML model ({fc.get('model_name')}) forecasts +{proj}% demand growth over the next {fc.get('horizon_days')} days.",
                        "supporting_evidence": f"Predicted total: R$ {fc.get('total_predicted', 0):,.2f} (90% interval: R$ {fc.get('total_lower_bound', 0):,.2f}–{fc.get('total_upper_bound', 0):,.2f}).",
                        "recommended_action": "Coordinate seller inventory readiness and carrier capacity planning in high-velocity categories.",
                        "priority": "Medium",
                        "expected_qualitative_benefit": "Reduces stockout risk during projected demand expansion.",
                        "uncertainty_limitation": "Forecast intervals widen over longer horizons and exclude unrecorded external campaigns.",
                        "status": "open",
                        "created_at": now_iso,
                    }
                )

        # 3. Anomaly & Quality-driven recommendations
        anomalies = (anomaly_res or {}).get("anomalies", [])
        quality = (anomaly_res or {}).get("data_quality", {})
        if quality.get("missing_calendar_days", 0) > 0:
            recommendations.append(
                {
                    "recommendation_id": f"rec-{uuid.uuid4().hex[:8]}",
                    "business_problem": f"Detected {quality['missing_calendar_days']} missing calendar days in source telemetry.",
                    "supporting_evidence": f"Completeness score: {quality.get('composite_score_pct')}% ({quality.get('date_range')}).",
                    "recommended_action": "Inspect ETL pipeline ingestion logs and quarantine tables for skipped batches.",
                    "priority": "High",
                    "expected_qualitative_benefit": "Prevents missing source records from being misinterpreted as business drops.",
                    "uncertainty_limitation": "Gaps may reflect genuine zero-order days in early marketplace periods.",
                    "status": "open",
                    "created_at": now_iso,
                }
            )
        elif anomalies:
            top_a = anomalies[0]
            recommendations.append(
                {
                    "recommendation_id": f"rec-{uuid.uuid4().hex[:8]}",
                    "business_problem": f"{top_a['severity']} anomaly in {top_a['metric_label']} on {top_a['metric_date']} ({top_a['percentage_deviation']:+.1f}%).",
                    "supporting_evidence": f"Observed {top_a['observed_value']} vs expected {top_a['expected_min']}–{top_a['expected_max']} via {top_a['detection_method']}.",
                    "recommended_action": "Review the automated dimensional investigation report for affected categories, states, and carrier delays.",
                    "priority": "Urgent" if top_a["severity"] == "Critical" else "High",
                    "expected_qualitative_benefit": "Accelerates triage of operational disruptions versus normal retail seasonality.",
                    "uncertainty_limitation": "Anomaly flags capture statistical outliers, not confirmed fraud or permanent structural shifts.",
                    "status": "open",
                    "created_at": now_iso,
                }
            )

        return recommendations
