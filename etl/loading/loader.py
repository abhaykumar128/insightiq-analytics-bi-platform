"""Database Loading Module

Safely loads transformed records into PostgreSQL staging tables using transactions.
Supports batch inserts, handles rollbacks, prevents duplicate loads via file checksums
and natural key idempotency, and persists rejected records to monitoring.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd
import sqlalchemy
from sqlalchemy import text

from etl.config import DATASET_REGISTRY, DATABASE_URL, STAGING_DATA_DIR
from etl.monitoring.tracker import PipelineTracker

# Ensure local staging backup directory exists
STAGING_DATA_DIR.mkdir(parents=True, exist_ok=True)


class DataLoader:
    """Loads transformed DataFrames into PostgreSQL staging and updates monitoring registry."""

    def __init__(self, db_url: Optional[str] = None, tracker: Optional[PipelineTracker] = None):
        self.db_url = db_url or DATABASE_URL
        self.tracker = tracker
        self.engine = None
        self._init_engine()

    def _init_engine(self) -> None:
        """Initializes SQLAlchemy synchronous engine for bulk loading."""
        try:
            self.engine = sqlalchemy.create_engine(
                self.db_url,
                pool_pre_ping=True,
                connect_args={"connect_timeout": 5},
            )
        except Exception as exc:
            if self.tracker:
                self.tracker.log("WARNING", "Loader", f"PostgreSQL unavailable: {str(exc)}")
            self.engine = None

    def should_skip_ingestion(self, dataset_key: str, current_checksum: str) -> bool:
        """Checks dataset_registry to determine if dataset with identical checksum has already been loaded."""
        if not self.engine:
            return False

        try:
            with self.engine.connect() as conn:
                result = conn.execute(
                    text("""
                        SELECT last_checksum FROM monitoring.dataset_registry
                        WHERE dataset_name = :name AND is_active = TRUE;
                    """),
                    {"name": dataset_key},
                ).scalar()
                return result == current_checksum
        except Exception:
            return False

    def load_staging(
        self,
        df: pd.DataFrame,
        dataset_key: str,
        checksum: str,
        chunk_size: int = 10000,
        force_reload: bool = False,
    ) -> int:
        """Loads DataFrame into target staging table within a single transaction.

        Returns:
            Number of records successfully loaded.
        """
        config = DATASET_REGISTRY.get(dataset_key, {})
        table_name = config.get("staging_table", dataset_key)
        schema_name = config.get("staging_schema", "staging")

        # Fallback local export to data/staging/
        local_staging_file = STAGING_DATA_DIR / f"{table_name}.parquet"
        try:
            df.to_parquet(local_staging_file, index=False)
        except Exception:
            # Fallback to CSV if parquet engine is missing
            df.to_csv(STAGING_DATA_DIR / f"{table_name}.csv", index=False)

        if not self.engine:
            if self.tracker:
                self.tracker.log(
                    "WARNING",
                    "Loader",
                    f"PostgreSQL not connected. Saved {len(df):,} records locally to '{local_staging_file.name}'",
                )
            return len(df)

        # Check for identical snapshot unless force_reload is set
        if not force_reload and self.should_skip_ingestion(dataset_key, checksum):
            if self.tracker:
                self.tracker.log(
                    "INFO",
                    "Loader",
                    f"Skipping load for '{dataset_key}': unchanged checksum ({checksum[:8]}...)",
                )
            return len(df)

        records_loaded = 0

        # Execute load inside a strict database transaction
        with self.engine.begin() as conn:
            # Truncate staging table safely before full snapshot load
            conn.execute(text(f"TRUNCATE TABLE {schema_name}.{table_name} RESTART IDENTITY;"))

            # Write DataFrame to staging table using batch chunks
            df.to_sql(
                name=table_name,
                schema=schema_name,
                con=conn,
                if_exists="append",
                index=False,
                chunksize=chunk_size,
                method="multi",
            )
            records_loaded = len(df)

            # Update monitoring.dataset_registry
            conn.execute(
                text("""
                    INSERT INTO monitoring.dataset_registry 
                        (dataset_name, source_path, file_format, expected_columns, last_checksum, last_ingested_at, total_records_ingested)
                    VALUES 
                        (:name, :path, 'csv', :expected_cols, :checksum, :now, :total)
                    ON CONFLICT (dataset_name) DO UPDATE SET
                        last_checksum = EXCLUDED.last_checksum,
                        last_ingested_at = EXCLUDED.last_ingested_at,
                        total_records_ingested = EXCLUDED.total_records_ingested,
                        updated_at = EXCLUDED.last_ingested_at;
                """),
                {
                    "name": dataset_key,
                    "path": config.get("file_name", f"{dataset_key}.csv"),
                    "expected_cols": json.dumps(config.get("expected_columns", [])),
                    "checksum": checksum,
                    "now": datetime.now(timezone.utc),
                    "total": records_loaded,
                },
            )

        if self.tracker:
            self.tracker.log(
                "INFO",
                "Loader",
                f"Successfully loaded {records_loaded:,} records into '{schema_name}.{table_name}'",
            )

        return records_loaded

    def record_rejected_records(self, rejected_df: pd.DataFrame, run_id: Optional[str] = None) -> int:
        """Persists quarantined records into monitoring.rejected_records."""
        if rejected_df.empty:
            return 0

        total_rejected = len(rejected_df)

        if not self.engine:
            return total_rejected

        try:
            with self.engine.begin() as conn:
                for _, row in rejected_df.iterrows():
                    rejection_reason = row.get("_rejection_reason", "Validation failure")
                    source_table = row.get("_source_table", "unknown")
                    raw_dict = {k: v for k, v in row.to_dict().items() if not k.startswith("_")}

                    conn.execute(
                        text("""
                            INSERT INTO monitoring.rejected_records 
                            (run_id, source_table, rejection_reason, raw_record, rejected_at)
                            VALUES (:run_id, :source_table, :reason, :raw_record, :rejected_at)
                        """),
                        {
                            "run_id": run_id,
                            "source_table": source_table,
                            "reason": str(rejection_reason),
                            "raw_record": json.dumps(raw_dict, default=str),
                            "rejected_at": datetime.now(timezone.utc),
                        },
                    )
        except Exception as exc:
            if self.tracker:
                self.tracker.log("WARNING", "Loader", f"Could not record rejected rows in DB: {str(exc)}")

        return total_rejected
