"""Configuration settings for the Agentic AI BI Copilot & Autonomous Insight Engine."""

from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Set
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


_CONFIG_BASE = Path(__file__).resolve().parent.parent
_PROJECT_ROOT = _CONFIG_BASE.parent


class AISettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            str(_PROJECT_ROOT / ".env"),
            str(_PROJECT_ROOT / "backend" / ".env"),
            str(_PROJECT_ROOT / "frontend" / ".env"),
            ".env",
        ),
        extra="ignore",
    )

    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    PROJECT_ROOT: Path = BASE_DIR.parent
    DOCS_DIR: Path = PROJECT_ROOT / "docs"
    DATABASE_DIR: Path = PROJECT_ROOT / "database"
    VECTOR_INDEX_DIR: Path = BASE_DIR / "rag" / "faiss_index"
    STORE_PATH: Path = BASE_DIR / "memory" / "ai_store.json"

    # LLM Configuration (Server-side only; never exposed to frontend)
    LLM_PROVIDER: str = Field(default="gemini")
    LLM_MODEL: str = Field(default="gemini-3.8-flash")
    GEMINI_API_KEY: str = Field(default="")
    VITE_GEMINI_API_KEY: str = Field(default="")  # Optional fallback if user placed key in frontend/.env
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 2048

    @property
    def effective_gemini_key(self) -> str:
        return self.GEMINI_API_KEY or self.VITE_GEMINI_API_KEY

    # RAG Configuration
    RAG_CHUNK_SIZE: int = 800
    RAG_CHUNK_OVERLAP: int = 120
    RAG_TOP_K: int = 5
    RAG_DOC_VERSION: str = "1.0.0"

    # Agent Execution Bounds
    MAX_AGENT_STEPS: int = 8
    MAX_TOOL_CALLS: int = 12
    AGENT_TIMEOUT_SECONDS: int = 45
    MAX_CONVERSATION_TURNS: int = 12
    SQL_STATEMENT_TIMEOUT_MS: int = 5000
    SQL_MAX_ROWS: int = 200

    # PostgreSQL Connection (Read-Only AI Account supported via AI_READONLY_DATABASE_URL)
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "analytics_warehouse"
    POSTGRES_USER: str = "analytics_user"
    POSTGRES_PASSWORD: str = "your_secure_password_placeholder"
    DATABASE_URL: str | None = None
    AI_READONLY_DATABASE_URL: str | None = None

    @property
    def readonly_database_url(self) -> str:
        url = self.AI_READONLY_DATABASE_URL or self.DATABASE_URL
        if url:
            if url.startswith("postgresql+"):
                return url
            return url.replace("postgresql://", "postgresql+psycopg://")
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # Approved Read-Only SQL Whitelists
    APPROVED_SCHEMAS: Set[str] = {"analytics", "warehouse", "ml"}
    APPROVED_TABLES: Set[str] = {
        "analytics.v_order_summary",
        "analytics.v_daily_sales",
        "analytics.v_product_category_performance",
        "analytics.v_customer_rfm",
        "analytics.v_delivery_performance",
        "analytics.kpi_executive_summary",
        "analytics.kpi_sales_daily",
        "analytics.kpi_sales_monthly",
        "analytics.v_ml_forecasted_sales",
        "analytics.v_ml_historical_vs_predicted_revenue",
        "analytics.v_ml_detected_anomalies",
        "analytics.v_ml_model_evaluation_metrics",
        "analytics.v_ml_regional_forecasts",
        "analytics.v_ml_category_forecasts",
        "warehouse.fact_orders",
        "warehouse.fact_order_items",
        "warehouse.fact_payments",
        "warehouse.fact_reviews",
        "warehouse.dim_customer",
        "warehouse.dim_product",
        "warehouse.dim_seller",
        "warehouse.dim_date",
        "warehouse.dim_geography",
        "warehouse.dim_payment_type",
        "ml.model_registry",
        "ml.model_metrics",
        "ml.forecasts",
        "ml.anomalies",
        "ml.drift_reports",
    }
    BLOCKED_SENSITIVE_COLUMNS: Set[str] = {
        "customer_zip_code_prefix",
        "seller_zip_code_prefix",
        "review_comment_message",
    }


@lru_cache()
def get_ai_settings() -> AISettings:
    settings = AISettings()
    settings.VECTOR_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    settings.STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return settings
