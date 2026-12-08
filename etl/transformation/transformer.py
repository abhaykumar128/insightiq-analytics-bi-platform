"""Data Transformation Module

Prepares cleaned DataFrames for insertion into PostgreSQL staging tables.
Normalizes categorical attributes, standardizes timestamps to UTC,
and enriches rows with ingestion audit metadata.
"""

from datetime import datetime, timezone
from typing import Any, Dict, Optional
import pandas as pd

from etl.config import DATASET_REGISTRY
from etl.monitoring.tracker import PipelineTracker


class DataTransformer:
    """Transforms cleaned records into database staging format."""

    def __init__(self, tracker: Optional[PipelineTracker] = None):
        self.tracker = tracker

    def transform(self, clean_df: pd.DataFrame, dataset_key: str) -> pd.DataFrame:
        """Transforms and enriches DataFrame for target staging table."""
        config = DATASET_REGISTRY.get(dataset_key, {})
        file_name = config.get("file_name", f"{dataset_key}.csv")
        staging_df = clean_df.copy()

        # 1. Normalize Geographic Attributes (Uppercase 2-letter state abbreviations)
        for state_col in ["customer_state", "seller_state", "geolocation_state"]:
            if state_col in staging_df.columns:
                staging_df[state_col] = (
                    staging_df[state_col].astype(str).str.upper().str.strip().str[:2]
                )

        # 2. Normalize City Names (Title Case)
        for city_col in ["customer_city", "seller_city", "geolocation_city"]:
            if city_col in staging_df.columns:
                staging_df[city_col] = (
                    staging_df[city_col].astype(str).str.title().str.strip()
                )

        # 3. Normalize Payment Type Strings (Lowercase and underscore)
        if "payment_type" in staging_df.columns:
            staging_df["payment_type"] = (
                staging_df["payment_type"].astype(str).str.lower().str.replace(" ", "_").str.strip()
            )

        # 4. Normalize Order Status (Lowercase)
        if "order_status" in staging_df.columns:
            staging_df["order_status"] = (
                staging_df["order_status"].astype(str).str.lower().str.strip()
            )

        # 5. Enrich with Pipeline Audit Metadata
        staging_df["ingested_at"] = datetime.now(timezone.utc)
        staging_df["source_file"] = file_name

        if self.tracker:
            self.tracker.log(
                "INFO",
                "Transformer",
                f"Transformed {len(staging_df):,} records for staging table '{config.get('staging_table', dataset_key)}'",
            )

        return staging_df
