"""Data Cleaning Module

Standardizes columns, normalizes text, strips whitespace, converts types,
deduplicates natural keys, and isolates rejected records.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from etl.config import DATASET_REGISTRY
from etl.monitoring.tracker import PipelineTracker


class DataCleaner:
    """Cleans, casts, and sanitizes extracted DataFrames according to dataset contracts."""

    def __init__(self, tracker: Optional[PipelineTracker] = None):
        self.tracker = tracker

    def clean(self, df: pd.DataFrame, dataset_key: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Performs comprehensive cleaning on the DataFrame.

        Returns:
            Tuple of (cleaned_df, rejected_df)
        """
        config = DATASET_REGISTRY.get(dataset_key, {})
        primary_keys = config.get("primary_key", [])
        column_renames = config.get("column_renames", {})
        date_columns = config.get("date_columns", [])
        numeric_columns = config.get("numeric_columns", [])

        clean_df = df.copy()
        initial_count = len(clean_df)

        # 1. Standardize column names (lowercase, strip whitespace)
        clean_df.columns = [col.strip().lower() for col in clean_df.columns]

        # Apply specific spelling corrections (e.g. product_name_lenght -> product_name_length)
        if column_renames:
            clean_df = clean_df.rename(columns=column_renames)

        # 2. Strip whitespace and replace empty strings with None across all text columns
        for col in clean_df.columns:
            if clean_df[col].dtype == "object":
                clean_df[col] = clean_df[col].astype(str).str.strip()
                clean_df[col] = clean_df[col].replace({"": None, "nan": None, "None": None, "null": None})

        # 3. Identify and isolate records with null primary keys into rejected dataframe
        rejected_records: List[Dict[str, Any]] = []

        if primary_keys:
            # Check which PK columns are missing/null
            pk_mask = pd.Series(True, index=clean_df.index)
            for pk_col in primary_keys:
                if pk_col in clean_df.columns:
                    col_valid = clean_df[pk_col].notna() & (clean_df[pk_col] != "")
                    pk_mask = pk_mask & col_valid

            # Isolate invalid records
            invalid_indices = clean_df[~pk_mask].index
            for idx in invalid_indices:
                record = clean_df.loc[idx].to_dict()
                record["_rejection_reason"] = f"Null or empty primary key in {primary_keys}"
                record["_source_table"] = config.get("staging_table", dataset_key)
                rejected_records.append(record)

            # Keep only records with valid primary keys
            clean_df = clean_df[pk_mask].copy()

        # 4. Deduplicate records based on primary key (keep first occurrence)
        duplicate_count = 0
        if primary_keys:
            valid_pks = [pk for pk in primary_keys if pk in clean_df.columns]
            if valid_pks:
                duplicates_mask = clean_df.duplicated(subset=valid_pks, keep="first")
                duplicate_count = int(duplicates_mask.sum())
                if duplicate_count > 0:
                    dup_indices = clean_df[duplicates_mask].index
                    for idx in dup_indices:
                        record = clean_df.loc[idx].to_dict()
                        record["_rejection_reason"] = f"Duplicate primary key on {valid_pks}"
                        record["_source_table"] = config.get("staging_table", dataset_key)
                        rejected_records.append(record)

                    clean_df = clean_df.drop_duplicates(subset=valid_pks, keep="first").copy()

        # 5. Type Conversions: Numerical Columns
        for num_col in numeric_columns:
            if num_col in clean_df.columns:
                clean_df[num_col] = pd.to_numeric(clean_df[num_col], errors="coerce")

        # 6. Type Conversions: Date / Timestamp Columns
        for date_col in date_columns:
            if date_col in clean_df.columns:
                clean_df[date_col] = pd.to_datetime(clean_df[date_col], errors="coerce", utc=True)

        rejected_df = pd.DataFrame(rejected_records) if rejected_records else pd.DataFrame()

        if self.tracker:
            self.tracker.log(
                "INFO",
                "Cleaner",
                f"Cleaned '{dataset_key}': {initial_count:,} -> {len(clean_df):,} valid "
                f"({len(rejected_df)} rejected, {duplicate_count} duplicates dropped)",
            )

        return clean_df, rejected_df
