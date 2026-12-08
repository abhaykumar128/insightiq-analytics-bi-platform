"""Analytics Reporting Schemas
"""

from datetime import date
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AnalyticsOverviewResponse(BaseModel):
    """Executive KPI summary card metrics."""
    total_revenue: float
    total_orders: int
    total_customers: int
    average_order_value: float
    avg_delivery_duration_days: float
    on_time_delivery_rate_pct: float
    average_csat_score: float
    total_freight_revenue: float


class DailySalesItem(BaseModel):
    full_date: date
    year: int
    month: int
    day_name: str
    is_weekend: bool
    total_orders: int
    total_units_sold: int
    total_revenue: float
    total_freight: float
    average_order_value: float


class MonthlySalesItem(BaseModel):
    year: int
    month: int
    year_month: str
    quarter: int
    total_orders: int
    total_units_sold: int
    monthly_revenue: float
    monthly_freight: float
    average_order_value: float
    revenue_growth_mom_pct: Optional[float] = None


class ProductCategoryItem(BaseModel):
    category_name: str
    total_orders: int
    total_units_sold: int
    category_revenue: float
    category_freight: float
    average_unit_price: float
    sales_contribution_pct: float
    category_revenue_rank: int


class CustomerCohortItem(BaseModel):
    acquisition_month: str
    new_customers_acquired: int
    repeat_customers_count: int
    repeat_customer_rate_pct: float
    orders_per_customer: float
    customer_lifetime_value: float


class DeliveryPerformanceItem(BaseModel):
    destination_state: str
    total_delivered_orders: int
    on_time_orders: int
    late_orders: int
    on_time_delivery_rate_pct: float
    avg_delivery_days: float
    avg_days_ahead_of_schedule: float


class PaymentMethodItem(BaseModel):
    payment_type_name: str
    is_cash_equivalent: bool
    total_orders: int
    total_transactions: int
    total_payment_value: float
    payment_method_share_pct: float
    average_payment_value: float
    average_installments: float


class ReviewCSATItem(BaseModel):
    review_score: int
    review_count: int
    score_distribution_pct: float
    comment_engagement_rate_pct: float
    avg_response_time_hours: float


class GeographicPerformanceItem(BaseModel):
    customer_state: str
    customer_city: str
    total_unique_customers: int
    total_orders: int
    total_merchandise_spend: float
    total_freight_spend: float
    average_order_value: float
