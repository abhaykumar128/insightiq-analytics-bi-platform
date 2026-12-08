"""Read-Only SQL Execution Tool with PostgreSQL & Local Read-Only SQLite Mirror Fallback."""

from __future__ import annotations

import logging
import sqlite3
import time
from typing import Any, Dict, List

import pandas as pd
from sqlalchemy import create_engine, text

from generative_ai.config import get_ai_settings
from generative_ai.text_to_sql.validator import SQLSecurityValidator
from machine_learning.data_access import WarehouseReader
from machine_learning.data_access.olist_reference_loader import OLIST_CATEGORIES, OLIST_STATES

logger = logging.getLogger(__name__)


class ReadOnlySQLTool:
    """Executes SQLGlot-validated SELECT queries in read-only transactions."""

    def __init__(self) -> None:
        self.settings = get_ai_settings()
        self.validator = SQLSecurityValidator()

    def _execute_postgres(self, sql: str) -> Optional[List[Dict[str, Any]]]:
        import socket
        try:
            with socket.create_connection((self.settings.POSTGRES_HOST, self.settings.POSTGRES_PORT), timeout=0.2):
                pass
            engine = create_engine(self.settings.readonly_database_url, connect_args={"connect_timeout": 2})
            with engine.connect() as conn:
                conn.execute(text("BEGIN READ ONLY;"))
                conn.execute(text(f"SET LOCAL statement_timeout = {self.settings.SQL_STATEMENT_TIMEOUT_MS};"))
                df = pd.read_sql(text(sql), conn)
                conn.execute(text("COMMIT;"))
            return df.head(self.settings.SQL_MAX_ROWS).to_dict(orient="records")
        except Exception as exc:
            logger.info("PostgreSQL read-only execution unavailable (%s); using read-only analytical mirror.", exc)
            return None

    def _execute_sqlite_mirror(self, sql: str) -> List[Dict[str, Any]]:
        """Executes validated SQL against an in-memory read-only SQLite mirror of verified warehouse views."""
        reader = WarehouseReader()
        daily_df, _ = reader.load_daily_business_metrics()
        daily_df["metric_date"] = pd.to_datetime(daily_df["metric_date"])
        v_daily = pd.DataFrame(
            {
                "full_date": daily_df["metric_date"].dt.strftime("%Y-%m-%d"),
                "year": daily_df["metric_date"].dt.year,
                "month": daily_df["metric_date"].dt.month,
                "quarter": daily_df["metric_date"].dt.quarter,
                "total_orders": daily_df["total_orders"],
                "total_product_revenue": daily_df["total_revenue"],
                "total_freight_revenue": daily_df["total_freight"],
                "average_order_value": daily_df["average_order_value"],
                "cancellation_rate": daily_df["cancellation_rate"],
                "avg_delivery_days": daily_df["avg_delivery_days"],
            }
        )

        cat_df = reader.load_category_daily_metrics()
        v_cat = cat_df.groupby("category_name", as_index=False).agg(
            unique_orders=("units_sold", "sum"),
            total_units_sold=("units_sold", "sum"),
            total_category_revenue=("revenue", "sum"),
        )
        v_cat["average_unit_price"] = (v_cat["total_category_revenue"] / v_cat["total_units_sold"].clip(lower=1)).round(2)

        reg_df = reader.load_regional_daily_metrics()
        v_deliv = reg_df.groupby("customer_state", as_index=False).agg(
            total_orders=("orders", "sum"),
            avg_delivery_duration_days=("avg_delivery_days", "mean"),
            late_rate=("late_delivery_rate", "mean"),
        )
        v_deliv["late_deliveries"] = (v_deliv["total_orders"] * v_deliv["late_rate"]).round().astype(int)
        v_deliv["on_time_deliveries"] = (v_deliv["total_orders"] - v_deliv["late_deliveries"]).clip(lower=0)
        v_deliv["on_time_delivery_rate_pct"] = ((1.0 - v_deliv["late_rate"]) * 100.0).round(2)

        conn = sqlite3.connect(":memory:")
        v_daily.to_sql("analytics_v_daily_sales", conn, index=False)
        v_cat.to_sql("analytics_v_product_category_performance", conn, index=False)
        v_deliv.to_sql("analytics_v_delivery_performance", conn, index=False)
        conn.execute("PRAGMA query_only = ON;")

        # Map schema-qualified view names to SQLite table aliases
        local_sql = sql
        for pg_name, sq_name in [
            ("analytics.v_daily_sales", "analytics_v_daily_sales"),
            ("analytics.v_product_category_performance", "analytics_v_product_category_performance"),
            ("analytics.v_delivery_performance", "analytics_v_delivery_performance"),
        ]:
            local_sql = local_sql.replace(pg_name, sq_name)
        # Convert PostgreSQL ::numeric casts if any
        local_sql = local_sql.replace("::numeric", "")

        cur = conn.execute(local_sql)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = [dict(zip(cols, r)) for r in cur.fetchmany(self.settings.SQL_MAX_ROWS)]
        conn.close()
        return rows

    def run(self, sql: str) -> Dict[str, Any]:
        t0 = time.perf_counter()
        is_valid, reason, normalized = self.validator.validate(sql)
        if not is_valid:
            return {
                "status": "rejected",
                "error": reason,
                "sql": sql,
                "rows": [],
                "row_count": 0,
                "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }

        pg_rows = self._execute_postgres(normalized)
        if pg_rows is not None:
            return {
                "status": "success",
                "execution_engine": "postgresql_readonly",
                "sql": normalized,
                "rows": pg_rows,
                "row_count": len(pg_rows),
                "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }

        try:
            sq_rows = self._execute_sqlite_mirror(normalized)
            return {
                "status": "success",
                "execution_engine": "sqlite_readonly_mirror",
                "sql": normalized,
                "rows": sq_rows,
                "row_count": len(sq_rows),
                "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }
        except Exception as exc:
            return {
                "status": "error",
                "error": f"Query execution failed: {exc}",
                "sql": normalized,
                "rows": [],
                "row_count": 0,
                "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }
