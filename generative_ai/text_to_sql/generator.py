"""Text-to-SQL Generator combining RAG Schema Context, Gemini LLM (optional), and Verified Templates."""

from __future__ import annotations

import logging
import re
import time
from typing import Dict, List, Optional, Tuple

from generative_ai.config import get_ai_settings
from generative_ai.prompts import TEXT_TO_SQL_SYSTEM_PROMPT
from generative_ai.rag import KnowledgeRetriever
from generative_ai.text_to_sql.validator import SQLSecurityValidator

logger = logging.getLogger(__name__)
_SQL_LLM_COOLDOWN_UNTIL: float = 0.0


class TextToSQLGenerator:
    """Generates and AST-validates PostgreSQL SELECT queries from natural language questions."""

    def __init__(self) -> None:
        self.settings = get_ai_settings()
        self.validator = SQLSecurityValidator()
        self.retriever = KnowledgeRetriever()

    def _rule_based_sql(self, question: str) -> Optional[Tuple[str, str]]:
        """Deterministic high-precision SQL mapper for common analytical questions."""
        q = question.lower()

        if any(k in q for k in ("top", "highest", "best")) and "categor" in q:
            return (
                "SELECT category_name, unique_orders, total_units_sold, "
                "ROUND(total_category_revenue, 2) AS total_revenue "
                "FROM analytics.v_product_category_performance "
                "ORDER BY total_category_revenue DESC LIMIT 5;",
                "Top 5 product categories by cumulative net merchandise revenue.",
            )

        if "monthly" in q and ("categor" in q or "compare" in q or "sales" in q or "revenue" in q):
            return (
                "SELECT year, month, COUNT(*) AS active_days, SUM(total_orders) AS total_orders, "
                "ROUND(SUM(total_product_revenue), 2) AS total_revenue, "
                "ROUND(AVG(average_order_value), 2) AS avg_order_value "
                "FROM analytics.v_daily_sales "
                "GROUP BY year, month ORDER BY year ASC, month ASC LIMIT 24;",
                "Monthly aggregated sales revenue, order volume, and average order value.",
            )

        if ("cancel" in q or "delivery" in q or "delay" in q or "late" in q) and ("region" in q or "state" in q or "seller" in q):
            return (
                "SELECT customer_state, total_orders, on_time_deliveries, late_deliveries, "
                "on_time_delivery_rate_pct, avg_delivery_duration_days "
                "FROM analytics.v_delivery_performance "
                "ORDER BY late_deliveries DESC LIMIT 10;",
                "Regional delivery performance, late deliveries, and SLA durations by state.",
            )

        if "last month" in q or "recent month" in q or "revenue decrease" in q or "sales decrease" in q:
            return (
                "SELECT year, month, SUM(total_orders) AS total_orders, "
                "ROUND(SUM(total_product_revenue), 2) AS total_revenue, "
                "ROUND(AVG(average_order_value), 2) AS avg_order_value "
                "FROM analytics.v_daily_sales "
                "GROUP BY year, month ORDER BY year DESC, month DESC LIMIT 6;",
                "Most recent 6 months of revenue, orders, and AOV for period-over-period comparison.",
            )

        if "revenue" in q or "sales" in q or "orders" in q or "aov" in q:
            return (
                "SELECT full_date, total_orders, ROUND(total_product_revenue, 2) AS total_revenue, "
                "ROUND(total_freight_revenue, 2) AS total_freight, average_order_value "
                "FROM analytics.v_daily_sales "
                "ORDER BY full_date DESC LIMIT 30;",
                "Most recent 30 days of daily revenue, freight, and order metrics.",
            )

        if "customer" in q or "repeat" in q or "rfm" in q:
            return (
                "SELECT customer_state, SUM(total_orders) AS total_orders, "
                "ROUND(AVG(avg_delivery_duration_days), 2) AS avg_delivery_days "
                "FROM analytics.v_delivery_performance "
                "GROUP BY customer_state ORDER BY total_orders DESC LIMIT 10;",
                "Customer geographic order distribution across top states.",
            )

        return None

    def _try_llm_sql(self, question: str, schema_context: str) -> Optional[str]:
        global _SQL_LLM_COOLDOWN_UNTIL
        api_key = self.settings.effective_gemini_key
        if not api_key or time.time() < _SQL_LLM_COOLDOWN_UNTIL:
            return None
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.messages import HumanMessage, SystemMessage

            llm = ChatGoogleGenerativeAI(
                model=self.settings.LLM_MODEL,
                google_api_key=api_key,
                temperature=0.0,
                max_output_tokens=1024,
                thinking_budget=0,
                timeout=6,
                max_retries=0,
            )
            prompt = (
                f"{TEXT_TO_SQL_SYSTEM_PROMPT}\n\n"
                f"Approved Views:\n"
                f"- analytics.v_daily_sales (full_date, year, month, quarter, total_orders, total_product_revenue, total_freight_revenue, average_order_value)\n"
                f"- analytics.v_product_category_performance (category_name, unique_orders, total_units_sold, total_category_revenue, average_unit_price)\n"
                f"- analytics.v_delivery_performance (customer_state, total_orders, on_time_deliveries, late_deliveries, on_time_delivery_rate_pct, avg_delivery_duration_days)\n\n"
                f"Schema Context:\n{schema_context}\n\n"
                f"Return ONLY raw SQL without markdown fences."
            )
            resp = llm.invoke([SystemMessage(content=prompt), HumanMessage(content=question)])
            raw_content = resp.content
            if isinstance(raw_content, list):
                sql_text = "\n".join(
                    str(part.get("text", ""))
                    for part in raw_content
                    if isinstance(part, dict) and part.get("type") == "text"
                ).strip()
            else:
                sql_text = str(raw_content).strip()
            sql_text = re.sub(r"^```sql\s*|\s*```$", "", sql_text, flags=re.IGNORECASE | re.MULTILINE).strip()
            return sql_text or None
        except Exception as exc:
            _SQL_LLM_COOLDOWN_UNTIL = time.time() + 60.0
            logger.info("Gemini Text-to-SQL unavailable (%s); cooling down 60s and using verified SQL template.", exc)
            return None

    def generate_and_validate(self, question: str) -> Dict[str, object]:
        schema_docs = self.retriever.retrieve(question, top_k=3, category_filter="database_schema")
        schema_context = "\n---\n".join(d["text"][:400] for d in schema_docs)

        candidate = self._rule_based_sql(question)
        rationale = candidate[1] if candidate else "LLM-generated warehouse analytical query."
        raw_sql = candidate[0] if candidate else self._try_llm_sql(question, schema_context)

        if not raw_sql:
            return {
                "success": False,
                "error": "Insufficient schema match or unsupported metric for SQL generation.",
                "sql": "",
                "rationale": "",
                "schema_citations": [d["metadata"]["source"] for d in schema_docs],
            }

        is_valid, reason, normalized_sql = self.validator.validate(raw_sql)
        if not is_valid:
            return {
                "success": False,
                "error": reason,
                "sql": raw_sql,
                "rationale": rationale,
                "schema_citations": [d["metadata"]["source"] for d in schema_docs],
            }

        return {
            "success": True,
            "sql": normalized_sql,
            "rationale": rationale,
            "schema_citations": [d["metadata"]["source"] for d in schema_docs],
        }
