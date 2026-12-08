"""Analytics & Business Intelligence API Routes

Endpoints:
GET /api/v1/analytics/overview
GET /api/v1/analytics/sales
GET /api/v1/analytics/products
GET /api/v1/analytics/customers
GET /api/v1/analytics/geography
GET /api/v1/analytics/delivery
GET /api/v1/analytics/payments
GET /api/v1/analytics/reviews
"""

from datetime import date
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db_session
from app.repositories.analytics_repository import AnalyticsRepository
from app.schemas.analytics import (
    AnalyticsOverviewResponse,
    CustomerCohortItem,
    DailySalesItem,
    DeliveryPerformanceItem,
    GeographicPerformanceItem,
    MonthlySalesItem,
    PaymentMethodItem,
    ProductCategoryItem,
    ReviewCSATItem,
)

router = APIRouter(prefix="/analytics", tags=["Analytics & BI Reporting"])


@router.get(
    "/overview",
    response_model=AnalyticsOverviewResponse,
    summary="Executive Overview KPIs",
    description="Returns top-line enterprise KPI card metrics: Net Revenue, Orders, Customers, AOV, Delivery SLAs, and CSAT.",
)
async def get_overview(
    session: AsyncSession = Depends(get_db_session),
) -> AnalyticsOverviewResponse:
    repo = AnalyticsRepository(session)
    metrics = await repo.get_overview_metrics()
    return AnalyticsOverviewResponse(**metrics)


@router.get(
    "/sales",
    summary="Sales Performance & Revenue Trends",
    description="Returns daily and monthly sales rollups, order volume, and month-over-month revenue growth.",
)
async def get_sales(
    granularity: str = Query(default="monthly", regex="^(daily|monthly)$", description="'daily' or 'monthly'"),
    start_date: Optional[date] = Query(None, description="Start date filter (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date filter (YYYY-MM-DD)"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db_session),
) -> Dict[str, Any]:
    repo = AnalyticsRepository(session)
    if granularity == "daily":
        items = await repo.get_daily_sales(start_date=start_date, end_date=end_date, limit=limit, offset=offset)
        return {"granularity": "daily", "total_records": len(items), "data": items}
    else:
        items = await repo.get_monthly_sales()
        return {"granularity": "monthly", "total_records": len(items), "data": items}


@router.get(
    "/products",
    response_model=List[ProductCategoryItem],
    summary="Product Category Performance & Rankings",
    description="Returns category unit volume, product revenue, pareto contribution %, and sales ranking.",
)
async def get_products(
    limit: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db_session),
) -> List[ProductCategoryItem]:
    repo = AnalyticsRepository(session)
    items = await repo.get_product_categories(limit=limit)
    return [ProductCategoryItem(**i) for i in items]


@router.get(
    "/customers",
    response_model=List[CustomerCohortItem],
    summary="Customer Cohorts & Retention",
    description="Returns acquisition cohorts, repeat purchase rates, and customer lifetime value.",
)
async def get_customers(
    session: AsyncSession = Depends(get_db_session),
) -> List[CustomerCohortItem]:
    repo = AnalyticsRepository(session)
    items = await repo.get_customer_cohorts()
    return [CustomerCohortItem(**i) for i in items]


@router.get(
    "/geography",
    response_model=List[GeographicPerformanceItem],
    summary="Regional & Geographic Analytics",
    description="Returns orders, customers, and merchandise spend broken down by Brazilian state and city.",
)
async def get_geography(
    limit: int = Query(default=50, ge=1, le=200),
    session: AsyncSession = Depends(get_db_session),
) -> List[GeographicPerformanceItem]:
    repo = AnalyticsRepository(session)
    items = await repo.get_geographic_performance(limit=limit)
    return [GeographicPerformanceItem(**i) for i in items]


@router.get(
    "/delivery",
    response_model=List[DeliveryPerformanceItem],
    summary="Logistics & Delivery SLAs",
    description="Returns average delivery transit days, on-time delivery rates, and late percentages by destination state.",
)
async def get_delivery(
    session: AsyncSession = Depends(get_db_session),
) -> List[DeliveryPerformanceItem]:
    repo = AnalyticsRepository(session)
    items = await repo.get_delivery_performance()
    return [DeliveryPerformanceItem(**i) for i in items]


@router.get(
    "/payments",
    response_model=List[PaymentMethodItem],
    summary="Payment Tender Breakdown",
    description="Returns transacted amounts, method share percentages, and installment averages.",
)
async def get_payments(
    session: AsyncSession = Depends(get_db_session),
) -> List[PaymentMethodItem]:
    repo = AnalyticsRepository(session)
    items = await repo.get_payment_methods()
    return [PaymentMethodItem(**i) for i in items]


@router.get(
    "/reviews",
    response_model=List[ReviewCSATItem],
    summary="Customer Satisfaction & CSAT Ratings",
    description="Returns star rating distribution (1 to 5), comment engagement rates, and survey response times.",
)
async def get_reviews(
    session: AsyncSession = Depends(get_db_session),
) -> List[ReviewCSATItem]:
    repo = AnalyticsRepository(session)
    items = await repo.get_review_metrics()
    return [ReviewCSATItem(**i) for i in items]
