"""Business KPI Catalogue API Routes

Endpoints:
GET /api/v1/kpis
GET /api/v1/kpis/{metric_name}
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db_session
from app.repositories.analytics_repository import AnalyticsRepository
from app.schemas.kpi import KPIDefinition, KPIResponse

router = APIRouter(prefix="/kpis", tags=["KPI Engine & Catalogue"])

# Master catalogue of defined KPIs
KPI_REGISTRY: Dict[str, Dict[str, Any]] = {
    "total_revenue": {
        "id": "total_revenue",
        "name": "Total Net Revenue",
        "family": "sales",
        "business_meaning": "Total value of merchandise sold across all confirmed, non-canceled orders.",
        "mathematical_formula": "SUM(total_order_value) WHERE order_status NOT IN ('canceled', 'unavailable')",
        "unit": "BRL (R$)",
        "grain": "Portfolio Aggregate",
        "limitations": "Excludes courier shipping fees and product acquisition costs.",
    },
    "average_order_value": {
        "id": "average_order_value",
        "name": "Average Order Value (AOV)",
        "family": "sales",
        "business_meaning": "Average merchandise value per confirmed purchase order.",
        "mathematical_formula": "Total Revenue / Total Confirmed Orders",
        "unit": "BRL (R$)",
        "grain": "Ratio",
        "limitations": "Does not differentiate between order item quantity distributions.",
    },
    "repeat_customer_rate": {
        "id": "repeat_customer_rate",
        "name": "Repeat Customer Rate",
        "family": "customers",
        "business_meaning": "Percentage of unique customers with more than one lifetime purchase.",
        "mathematical_formula": "(Customers with >1 Orders / Total Customers) * 100",
        "unit": "Percentage (%)",
        "grain": "Cohort Aggregate",
        "limitations": "Subject to buyer lifecycle length.",
    },
    "on_time_delivery_rate": {
        "id": "on_time_delivery_rate",
        "name": "On-Time Delivery Rate",
        "family": "operations",
        "business_meaning": "Percentage of delivered orders received on or before the estimated SLA date.",
        "mathematical_formula": "(Delivered on-time orders / Total delivered orders with SLA) * 100",
        "unit": "Percentage (%)",
        "grain": "Fulfillment Metric",
        "limitations": "Excludes shipments currently in-transit or canceled.",
    },
    "average_delivery_duration": {
        "id": "average_delivery_duration",
        "name": "Average Delivery Duration",
        "family": "operations",
        "business_meaning": "Mean calendar transit days elapsed between order purchase and customer receipt.",
        "mathematical_formula": "AVG(delivered_customer_date - order_purchase_timestamp)",
        "unit": "Days",
        "grain": "Operational Average",
        "limitations": "Dependent on carrier timestamp sync accuracy.",
    },
    "average_csat_score": {
        "id": "average_csat_score",
        "name": "Average CSAT Score",
        "family": "reviews",
        "business_meaning": "Mean customer satisfaction survey rating on a 1 to 5 star scale.",
        "mathematical_formula": "AVG(review_score)",
        "unit": "Stars (1-5)",
        "grain": "Survey Average",
        "limitations": "Voluntary survey responses may over-represent extreme experiences.",
    },
}


@router.get(
    "",
    response_model=List[KPIDefinition],
    summary="List All KPI Definitions",
    description="Returns the standardized business KPI definitions, formulas, units, and limitations.",
)
async def list_kpis(
    session: AsyncSession = Depends(get_db_session),
) -> List[KPIDefinition]:
    repo = AnalyticsRepository(session)
    overview = await repo.get_overview_metrics()

    items = []
    for k, v in KPI_REGISTRY.items():
        definition = v.copy()
        if k == "total_revenue":
            definition["current_value"] = overview.get("total_revenue")
        elif k == "average_order_value":
            definition["current_value"] = overview.get("average_order_value")
        elif k == "on_time_delivery_rate":
            definition["current_value"] = overview.get("on_time_delivery_rate_pct")
        elif k == "average_delivery_duration":
            definition["current_value"] = overview.get("avg_delivery_duration_days")
        elif k == "average_csat_score":
            definition["current_value"] = overview.get("average_csat_score")

        items.append(KPIDefinition(**definition))

    return items


@router.get(
    "/{metric_name}",
    response_model=KPIResponse,
    summary="Get Specific KPI Details",
    description="Retrieves formula, definition, and current computed value for a specific KPI metric.",
)
async def get_kpi(
    metric_name: str,
    session: AsyncSession = Depends(get_db_session),
) -> KPIResponse:
    conf = KPI_REGISTRY.get(metric_name)
    if not conf:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Metric '{metric_name}' is not in the KPI catalogue. Available: {list(KPI_REGISTRY.keys())}",
        )

    repo = AnalyticsRepository(session)
    overview = await repo.get_overview_metrics()

    val = 0.0
    if metric_name == "total_revenue":
        val = overview.get("total_revenue", 0.0)
    elif metric_name == "average_order_value":
        val = overview.get("average_order_value", 0.0)
    elif metric_name == "on_time_delivery_rate":
        val = overview.get("on_time_delivery_rate_pct", 0.0)
    elif metric_name == "average_delivery_duration":
        val = overview.get("avg_delivery_duration_days", 0.0)
    elif metric_name == "average_csat_score":
        val = overview.get("average_csat_score", 0.0)

    definition_dict = conf.copy()
    definition_dict["current_value"] = val

    return KPIResponse(
        metric=metric_name,
        name=conf["name"],
        family=conf["family"],
        value=val,
        unit=conf["unit"],
        definition=KPIDefinition(**definition_dict),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
