"""Configuration settings for the ML Forecasting, Anomaly Detection, and MLOps Engine."""

from functools import lru_cache
from pathlib import Path
from typing import Dict, List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MLSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    PROJECT_ROOT: Path = BASE_DIR.parent
    ARTIFACTS_DIR: Path = BASE_DIR / "artifacts"
    REGISTRY_DIR: Path = BASE_DIR / "registry"
    RAW_DATA_DIR: Path = PROJECT_ROOT / "data" / "raw"

    # PostgreSQL Connection (matches backend/app/core/config.py)
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "analytics_warehouse"
    POSTGRES_USER: str = "analytics_user"
    POSTGRES_PASSWORD: str = "your_secure_password_placeholder"
    DATABASE_URL: str | None = None

    @property
    def sync_database_url(self) -> str:
        if self.DATABASE_URL:
            if self.DATABASE_URL.startswith("postgresql+"):
                return self.DATABASE_URL
            return self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg://")
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # Forecasting Configuration
    SUPPORTED_HORIZONS: List[int] = [7, 14, 30, 90]
    MIN_HISTORY_FOR_90D_FORECAST: int = 240
    MIN_HISTORY_FOR_LSTM: int = 180
    LSTM_LOOKBACK_WINDOW: int = 21
    VALIDATION_DAYS: int = 30
    TEST_DAYS: int = 30
    CONFIDENCE_LEVEL: float = 0.90

    # Anomaly Detection Thresholds (Configurable & Documented)
    ANOMALY_Z_LOW: float = 2.0
    ANOMALY_Z_MEDIUM: float = 2.8
    ANOMALY_Z_HIGH: float = 3.5
    ANOMALY_Z_CRITICAL: float = 4.5
    ISOLATION_FOREST_CONTAMINATION: float = 0.04
    ROLLING_WINDOW_DAYS: int = 28

    # Drift Thresholds (Population Stability Index / KS)
    DRIFT_PSI_THRESHOLD: float = 0.20

    # Model Promotion Gate
    MAX_ALLOWED_WAPE_DEGRADATION: float = 0.02


@lru_cache()
def get_ml_settings() -> MLSettings:
    settings = MLSettings()
    settings.ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    settings.REGISTRY_DIR.mkdir(parents=True, exist_ok=True)
    return settings
