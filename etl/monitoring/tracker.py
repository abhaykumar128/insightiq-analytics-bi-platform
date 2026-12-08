"""Pipeline Observability and Execution Tracker

Manages unique execution run IDs, runtime metrics, structured logging,
and persists execution audit records to both PostgreSQL and local files.
"""

import json
import logging
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional
import sqlalchemy
from sqlalchemy import text

from etl.config import BASE_DIR, DATABASE_URL

# Set up local logs directory
LOGS_DIR = BASE_DIR / "logs" / "etl"
LOGS_DIR.mkdir(parents=True, exist_ok=True)


class PipelineTracker:
    """Tracks end-to-end execution lifecycle for ETL pipeline runs."""

    def __init__(self, pipeline_name: str = "olist_etl_pipeline", triggered_by: str = "cli"):
        self.run_id = str(uuid.uuid4())
        self.pipeline_name = pipeline_name
        self.triggered_by = triggered_by
        self.start_time = datetime.now(timezone.utc)
        self.end_time: Optional[datetime] = None
        self.status = "PENDING"
        self.records_extracted = 0
        self.records_loaded = 0
        self.records_rejected = 0
        self.error_message: Optional[str] = None
        self.execution_metadata: Dict[str, Any] = {}
        self.engine = None

        self._setup_logging()
        self._init_db_engine()

    def _setup_logging(self) -> None:
        """Configures file and console logging for this pipeline run."""
        self.logger = logging.getLogger(f"etl.run.{self.run_id}")
        self.logger.setLevel(logging.INFO)

        # File handler per run
        log_file = LOGS_DIR / f"run_{self.run_id}.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def _init_db_engine(self) -> None:
        """Initializes database engine for logging directly to monitoring schema."""
        try:
            self.engine = sqlalchemy.create_engine(
                DATABASE_URL,
                pool_pre_ping=True,
                connect_args={"connect_timeout": 5},
            )
        except Exception as exc:
            self.logger.warning("Database logging unavailable (running file-only mode): %s", str(exc))
            self.engine = None

    def log(self, level: str, component: str, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        """Logs a structured message to file/console and PostgreSQL monitoring.pipeline_logs."""
        numeric_level = getattr(logging, level.upper(), logging.INFO)
        self.logger.log(numeric_level, f"[{component}] {message}")

        if self.engine:
            try:
                with self.engine.begin() as conn:
                    conn.execute(
                        text("""
                            INSERT INTO monitoring.pipeline_logs 
                            (run_id, timestamp, log_level, component, message, details)
                            VALUES (:run_id, :timestamp, :log_level, :component, :message, :details)
                        """),
                        {
                            "run_id": self.run_id,
                            "timestamp": datetime.now(timezone.utc),
                            "log_level": level.upper(),
                            "component": component,
                            "message": message,
                            "details": json.dumps(details) if details else None,
                        },
                    )
            except Exception:
                pass  # Gracefully fall back to file logs

    def start_pipeline(self) -> None:
        """Marks pipeline execution as RUNNING."""
        self.status = "RUNNING"
        self.log("INFO", "Orchestrator", f"Started ETL pipeline '{self.pipeline_name}' (Run ID: {self.run_id})")

        if self.engine:
            try:
                with self.engine.begin() as conn:
                    conn.execute(
                        text("""
                            INSERT INTO monitoring.pipeline_runs
                            (run_id, pipeline_name, status, start_time, triggered_by, execution_metadata)
                            VALUES (:run_id, :pipeline_name, :status, :start_time, :triggered_by, :metadata)
                        """),
                        {
                            "run_id": self.run_id,
                            "pipeline_name": self.pipeline_name,
                            "status": self.status,
                            "start_time": self.start_time,
                            "triggered_by": self.triggered_by,
                            "metadata": json.dumps(self.execution_metadata),
                        },
                    )
            except Exception as exc:
                self.logger.warning("Could not persist initial pipeline_run to DB: %s", str(exc))

    def update_counts(self, extracted: int = 0, loaded: int = 0, rejected: int = 0) -> None:
        """Accumulates record throughput counters."""
        self.records_extracted += extracted
        self.records_loaded += loaded
        self.records_rejected += rejected

    def finish_pipeline(self, status: str = "SUCCESS", error_message: Optional[str] = None) -> None:
        """Marks pipeline run as complete and records final summary."""
        self.end_time = datetime.now(timezone.utc)
        self.status = status
        self.error_message = error_message
        duration = round((self.end_time - self.start_time).total_seconds(), 2)

        summary_msg = (
            f"Finished ETL pipeline '{self.pipeline_name}' with status: {self.status} "
            f"in {duration}s | Extracted: {self.records_extracted} | Loaded: {self.records_loaded} | Rejected: {self.records_rejected}"
        )
        if error_message:
            self.log("ERROR", "Orchestrator", f"{summary_msg} | Error: {error_message}")
        else:
            self.log("INFO", "Orchestrator", summary_msg)

        # Save summary JSON file
        summary_file = LOGS_DIR / f"summary_{self.run_id}.json"
        summary_payload = {
            "run_id": self.run_id,
            "pipeline_name": self.pipeline_name,
            "status": self.status,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "duration_seconds": duration,
            "records_extracted": self.records_extracted,
            "records_loaded": self.records_loaded,
            "records_rejected": self.records_rejected,
            "error_message": self.error_message,
            "execution_metadata": self.execution_metadata,
        }
        summary_file.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")

        if self.engine:
            try:
                with self.engine.begin() as conn:
                    conn.execute(
                        text("""
                            UPDATE monitoring.pipeline_runs
                            SET status = :status,
                                end_time = :end_time,
                                duration_seconds = :duration_seconds,
                                records_extracted = :records_extracted,
                                records_loaded = :records_loaded,
                                records_rejected = :records_rejected,
                                error_message = :error_message,
                                execution_metadata = :metadata
                            WHERE run_id = :run_id
                        """),
                        {
                            "run_id": self.run_id,
                            "status": self.status,
                            "end_time": self.end_time,
                            "duration_seconds": duration,
                            "records_extracted": self.records_extracted,
                            "records_loaded": self.records_loaded,
                            "records_rejected": self.records_rejected,
                            "error_message": self.error_message,
                            "metadata": json.dumps(self.execution_metadata),
                        },
                    )
            except Exception as exc:
                self.logger.warning("Could not update final pipeline_run in DB: %s", str(exc))
