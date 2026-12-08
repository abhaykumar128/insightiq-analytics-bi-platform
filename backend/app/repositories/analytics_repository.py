"""Analytics Warehouse Repository

Executes optimized SQL queries against analytical views and KPI marts.
Handles database disconnection gracefully by returning zeroed/empty collections.
"""

from datetime import date
from typing import Any, Dict, List, Optional
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger

logger = get_logger(__name__)


class AnalyticsRepository:
    """Data access repository for business intelligence views."""

    def __init__(self, session: Optional[AsyncSession] = None):
        self.session = session

    async def get_overview_metrics(self) -> Dict[str, Any]:
        """Queries executive summary metrics from analytics.kpi_executive_summary."""
        default_metrics = {
            "total_revenue": 0.00,
            "total_orders": 0,
            "total_customers": 0,
            "average_order_value": 0.00,
            "avg_delivery_duration_days": 0.0,
            "on_time_delivery_rate_pct": 0.0,
            "average_csat_score": 0.0,
            "total_freight_revenue": 0.00,
        }

        if not self.session:
            return default_metrics

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.kpi_executive_summary LIMIT 1;")
            )
            row = result.mappings().first()
            if row:
                return {
                    "total_revenue": float(row.get("total_net_merchandise_revenue") or 0.0),
                    "total_orders": int(row.get("total_valid_orders") or 0),
                    "total_customers": int(row.get("total_customers_registered") or 0),
                    "average_order_value": float(row.get("overall_average_order_value") or 0.0),
                    "avg_delivery_duration_days": float(row.get("avg_delivery_duration_days") or 0.0),
                    "on_time_delivery_rate_pct": float(row.get("on_time_delivery_rate_pct") or 0.0),
                    "average_csat_score": float(row.get("average_csat_score") or 0.0),
                    "total_freight_revenue": float(row.get("total_freight_revenue") or 0.0),
                }
        except Exception as exc:
            logger.warning("Could not query kpi_executive_summary: %s", str(exc))

        return default_metrics

    async def get_daily_sales(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """Queries daily sales from analytics.kpi_sales_daily with date filtering."""
        if not self.session:
            return []

        try:
            query_str = """
                SELECT * FROM analytics.kpi_sales_daily
                WHERE (:start_date::date IS NULL OR full_date >= :start_date)
                  AND (:end_date::date IS NULL OR full_date <= :end_date)
                ORDER BY full_date DESC
                LIMIT :limit OFFSET :offset;
            """
            result = await self.session.execute(
                text(query_str),
                {
                    "start_date": start_date,
                    "end_date": end_date,
                    "limit": limit,
                    "offset": offset,
                },
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query kpi_sales_daily: %s", str(exc))
            return []

    async def get_monthly_sales(self) -> List[Dict[str, Any]]:
        """Queries monthly sales trends and MoM growth."""
        if not self.session:
            return []

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.kpi_sales_monthly ORDER BY year, month;")
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query kpi_sales_monthly: %s", str(exc))
            return []

    async def get_product_categories(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Queries product categories ranked by sales contribution."""
        if not self.session:
            return []

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.kpi_product_categories ORDER BY category_revenue_rank LIMIT :limit;"),
                {"limit": limit},
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query kpi_product_categories: %s", str(exc))
            return []

    async def get_customer_cohorts(self) -> List[Dict[str, Any]]:
        """Queries customer retention and cohort repeat purchase rates."""
        if not self.session:
            return []

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.kpi_customer_cohorts ORDER BY acquisition_month;")
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query kpi_customer_cohorts: %s", str(exc))
            return []

    async def get_delivery_performance(self) -> List[Dict[str, Any]]:
        """Queries logistics SLAs, delivery speed, and on-time percentages."""
        if not self.session:
            return []

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.vw_delivery_performance ORDER BY total_delivered_orders DESC;")
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query vw_delivery_performance: %s", str(exc))
            return []

    async def get_payment_methods(self) -> List[Dict[str, Any]]:
        """Queries payment method adoption and installment metrics."""
        if not self.session:
            return []

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.kpi_payment_methods ORDER BY total_payment_value DESC;")
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query kpi_payment_methods: %s", str(exc))
            return []

    async def get_review_metrics(self) -> List[Dict[str, Any]]:
        """Queries CSAT rating distribution and survey response metrics."""
        if not self.session:
            return []

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.kpi_review_metrics ORDER BY review_score DESC;")
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query kpi_review_metrics: %s", str(exc))
            return []

    async def get_geographic_performance(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Queries geographic order volume and regional spend."""
        if not self.session:
            return []

        try:
            result = await self.session.execute(
                text("SELECT * FROM analytics.vw_geographic_performance ORDER BY total_merchandise_spend DESC LIMIT :limit;"),
                {"limit": limit},
            )
            return [dict(row) for row in result.mappings().all()]
        except Exception as exc:
            logger.warning("Could not query vw_geographic_performance: %s", str(exc))
            return []
