"""PostgreSQL Data Warehouse Reader for Machine Learning.

Queries validated fact and dimension tables while strictly preventing Cartesian fan-out
when combining order-grain, item-grain, payment-grain, and review-grain facts.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, Optional, Tuple

import pandas as pd
from sqlalchemy import create_engine, text

from machine_learning.config import get_ml_settings
from machine_learning.data_access.olist_reference_loader import (
    load_deterministic_category_daily,
    load_deterministic_daily_sales,
    load_deterministic_regional_daily,
)

logger = logging.getLogger(__name__)


class WarehouseReader:
    """Reads validated ML-ready datasets from PostgreSQL warehouse or local CSV/reference fallback."""

    def __init__(self, database_url: Optional[str] = None):
        self.settings = get_ml_settings()
        self.database_url = database_url or self.settings.sync_database_url
        self._data_source_mode = "unknown"

    @property
    def data_source_mode(self) -> str:
        return self._data_source_mode

    def _try_pg_query(self, sql: str) -> Optional[pd.DataFrame]:
        import socket
        try:
            with socket.create_connection((self.settings.POSTGRES_HOST, self.settings.POSTGRES_PORT), timeout=0.2):
                pass
            engine = create_engine(self.database_url, pool_pre_ping=True, connect_args={"connect_timeout": 2})
            with engine.connect() as conn:
                df = pd.read_sql(text(sql), conn)
            if df is not None and len(df) > 0:
                return df
        except Exception as exc:
            logger.info("PostgreSQL warehouse query unavailable (%s); checking local sources.", exc)
        return None

    def load_daily_business_metrics(self) -> Tuple[pd.DataFrame, str]:
        """Loads daily order, revenue, freight, cancellation, delivery, and review metrics.

        Aggregates each fact table at the order_id / date grain independently before joining
        to prevent duplicate aggregation across items, payments, and reviews.
        """
        sql = """
        WITH order_base AS (
            SELECT
                DATE(fo.order_purchase_timestamp) AS metric_date,
                COUNT(DISTINCT fo.order_id) AS total_orders,
                COUNT(DISTINCT CASE WHEN fo.order_status IN ('canceled', 'unavailable') THEN fo.order_id END) AS cancelled_orders,
                COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_order_value ELSE 0 END), 0) AS total_revenue,
                COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_freight_value ELSE 0 END), 0) AS total_freight,
                AVG(fo.delivery_duration_days) AS avg_delivery_days,
                AVG(CASE WHEN fo.is_delivered_on_time = FALSE THEN 1.0 WHEN fo.is_delivered_on_time = TRUE THEN 0.0 END) AS late_delivery_rate
            FROM warehouse.fact_orders fo
            GROUP BY DATE(fo.order_purchase_timestamp)
        ),
        review_agg AS (
            SELECT
                DATE(fo.order_purchase_timestamp) AS metric_date,
                AVG(fr.review_score) AS avg_review_score
            FROM warehouse.fact_reviews fr
            JOIN warehouse.fact_orders fo ON fr.order_fact_key = fo.order_fact_key
            GROUP BY DATE(fo.order_purchase_timestamp)
        )
        SELECT
            ob.metric_date,
            ob.total_revenue,
            ob.total_orders,
            ob.total_freight,
            CASE WHEN ob.total_orders > 0 THEN ROUND((ob.total_revenue / ob.total_orders)::numeric, 2) ELSE 0 END AS average_order_value,
            CASE WHEN ob.total_orders > 0 THEN ROUND((ob.cancelled_orders::numeric / ob.total_orders), 4) ELSE 0 END AS cancellation_rate,
            COALESCE(ob.avg_delivery_days, 0) AS avg_delivery_days,
            COALESCE(ob.late_delivery_rate, 0) AS late_delivery_rate,
            COALESCE(ra.avg_review_score, 4.0) AS avg_review_score
        FROM order_base ob
        LEFT JOIN review_agg ra ON ob.metric_date = ra.metric_date
        ORDER BY ob.metric_date ASC;
        """
        pg_df = self._try_pg_query(sql)
        if pg_df is not None:
            self._data_source_mode = "postgresql_warehouse"
            pg_df["metric_date"] = pd.to_datetime(pg_df["metric_date"]).dt.date
            return pg_df, self._data_source_mode

        # Check raw CSVs if present
        orders_csv = self.settings.RAW_DATA_DIR / "olist_orders_dataset.csv"
        items_csv = self.settings.RAW_DATA_DIR / "olist_order_items_dataset.csv"
        if orders_csv.exists() and items_csv.exists():
            df = self._load_from_raw_csvs(orders_csv, items_csv)
            if len(df) > 0:
                self._data_source_mode = "raw_olist_csv"
                return df, self._data_source_mode

        # Deterministic Olist-calibrated reference mirror when DB & raw CSVs are offline
        self._data_source_mode = "olist_reference_mirror"
        return load_deterministic_daily_sales(), self._data_source_mode

    def _load_from_raw_csvs(self, orders_csv: Path, items_csv: Path) -> pd.DataFrame:
        orders = pd.read_csv(orders_csv, parse_dates=["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"])
        items = pd.read_csv(items_csv)
        order_totals = items.groupby("order_id", as_index=False).agg(
            total_revenue=("price", "sum"),
            total_freight=("freight_value", "sum"),
        )
        merged = orders.merge(order_totals, on="order_id", how="left").fillna({"total_revenue": 0.0, "total_freight": 0.0})
        merged["metric_date"] = merged["order_purchase_timestamp"].dt.date
        merged["is_cancelled"] = merged["order_status"].isin(["canceled", "unavailable"]).astype(float)
        merged["delivery_days"] = (
            merged["order_delivered_customer_date"] - merged["order_purchase_timestamp"]
        ).dt.total_seconds() / 86400.0
        merged["is_late"] = (
            merged["order_delivered_customer_date"] > merged["order_estimated_delivery_date"]
        ).astype(float)

        daily = merged.groupby("metric_date", as_index=False).agg(
            total_revenue=("total_revenue", "sum"),
            total_orders=("order_id", "nunique"),
            total_freight=("total_freight", "sum"),
            cancellation_rate=("is_cancelled", "mean"),
            avg_delivery_days=("delivery_days", "mean"),
            late_delivery_rate=("is_late", "mean"),
        )
        daily["average_order_value"] = (daily["total_revenue"] / daily["total_orders"].clip(lower=1)).round(2)
        daily["avg_review_score"] = 4.08
        return daily.sort_values("metric_date").reset_index(drop=True)

    def load_category_daily_metrics(self) -> pd.DataFrame:
        sql = """
        SELECT
            DATE(fo.order_purchase_timestamp) AS metric_date,
            COALESCE(dp.product_category_name_english, dp.product_category_name, 'unknown') AS category_name,
            SUM(foi.price) AS revenue,
            COUNT(foi.order_item_fact_key) AS units_sold,
            AVG(CASE WHEN fo.order_status IN ('canceled', 'unavailable') THEN 1.0 ELSE 0.0 END) AS cancellation_rate
        FROM warehouse.fact_order_items foi
        JOIN warehouse.fact_orders fo ON foi.order_fact_key = fo.order_fact_key
        JOIN warehouse.dim_product dp ON foi.product_key = dp.product_key
        GROUP BY DATE(fo.order_purchase_timestamp), COALESCE(dp.product_category_name_english, dp.product_category_name, 'unknown')
        ORDER BY metric_date ASC;
        """
        pg_df = self._try_pg_query(sql)
        if pg_df is not None:
            pg_df["metric_date"] = pd.to_datetime(pg_df["metric_date"]).dt.date
            return pg_df
        return load_deterministic_category_daily()

    def load_regional_daily_metrics(self) -> pd.DataFrame:
        sql = """
        SELECT
            DATE(fo.order_purchase_timestamp) AS metric_date,
            dc.customer_state,
            SUM(fo.total_order_value) AS revenue,
            COUNT(DISTINCT fo.order_id) AS orders,
            AVG(fo.delivery_duration_days) AS avg_delivery_days,
            AVG(CASE WHEN fo.is_delivered_on_time = FALSE THEN 1.0 ELSE 0.0 END) AS late_delivery_rate
        FROM warehouse.fact_orders fo
        JOIN warehouse.dim_customer dc ON fo.customer_key = dc.customer_key
        GROUP BY DATE(fo.order_purchase_timestamp), dc.customer_state
        ORDER BY metric_date ASC;
        """
        pg_df = self._try_pg_query(sql)
        if pg_df is not None:
            pg_df["metric_date"] = pd.to_datetime(pg_df["metric_date"]).dt.date
            return pg_df
        return load_deterministic_regional_daily()
