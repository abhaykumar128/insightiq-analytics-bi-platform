"""Pipeline Orchestration & Background Execution Service

Manages background worker execution, concurrency locks, run retries,
and pipeline observability logs.
"""

import asyncio
import json
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import sqlalchemy
from sqlalchemy import text

# Ensure root analytics-bi-platform is on sys.path
root_dir = Path(__file__).resolve().parent.parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from app.core.config import settings
from app.core.exceptions import AppException, EntityNotFoundException
from app.schemas.pipeline import PipelineLogEntry, PipelineRunResponse
from etl.config import BASE_DIR, DATABASE_URL
from etl.monitoring.tracker import PipelineTracker
from etl.pipeline import ETLPipeline


class PipelineService:
    """Manages asynchronous ETL executions and prevents concurrent race conditions."""

    # Thread lock to prevent concurrent full pipeline runs
    _global_lock = threading.Lock()
    _active_dataset_locks: Dict[str, threading.Lock] = {}

    # In-memory store of recent runs for rapid API responses
    _recent_runs: Dict[str, Dict[str, Any]] = {}

    def __init__(self):
        self.logs_dir = BASE_DIR / "logs" / "etl"
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.engine = None
        self._init_db()

    def _init_db(self) -> None:
        try:
            self.engine = sqlalchemy.create_engine(
                DATABASE_URL,
                pool_pre_ping=True,
                connect_args={"connect_timeout": 5},
            )
        except Exception:
            self.engine = None

    def _get_dataset_lock(self, dataset: Optional[str]) -> threading.Lock:
        if not dataset:
            return self._global_lock
        if dataset not in self._active_dataset_locks:
            self._active_dataset_locks[dataset] = threading.Lock()
        return self._active_dataset_locks[dataset]

    def trigger_pipeline_run(
        self,
        mode: str = "full",
        dataset: Optional[str] = None,
        force: bool = False,
        background_tasks: Optional[Any] = None,
    ) -> PipelineRunResponse:
        """Schedules an ETL pipeline run in a background worker."""
        lock = self._get_dataset_lock(dataset)
        if not lock.acquire(blocking=False):
            target = f"dataset '{dataset}'" if dataset else "full pipeline"
            raise AppException(f"An ETL execution for {target} is currently in progress. Concurrent execution is locked.")

        # Create tracker and register initial run state
        tracker = PipelineTracker(pipeline_name=f"olist_etl_{mode}", triggered_by="api")
        run_id = tracker.run_id

        initial_state = {
            "run_id": run_id,
            "pipeline_name": tracker.pipeline_name,
            "status": "RUNNING",
            "start_time": tracker.start_time,
            "end_time": None,
            "duration_seconds": None,
            "records_extracted": 0,
            "records_loaded": 0,
            "records_rejected": 0,
            "error_message": None,
            "triggered_by": "api",
            "execution_metadata": {"mode": mode, "dataset": dataset, "force": force},
        }
        self._recent_runs[run_id] = initial_state

        # Define background task worker
        def run_worker():
            try:
                pipeline = ETLPipeline(mode=mode, tracker=tracker)
                if mode == "dataset" and dataset:
                    tracker.start_pipeline()
                    res = pipeline.process_dataset(dataset, force_reload=force)
                    status = res.get("status", "SUCCESS")
                    tracker.finish_pipeline(status=status)
                elif mode == "validate":
                    pipeline.run_all(validate_only=True)
                elif mode == "reprocess":
                    pipeline.run_all(force_reload=True)
                else:  # full
                    pipeline.run_all(force_reload=force)

                initial_state["status"] = tracker.status
                initial_state["end_time"] = tracker.end_time
                initial_state["records_extracted"] = tracker.records_extracted
                initial_state["records_loaded"] = tracker.records_loaded
                initial_state["records_rejected"] = tracker.records_rejected
                initial_state["error_message"] = tracker.error_message
                if tracker.end_time and tracker.start_time:
                    initial_state["duration_seconds"] = round((tracker.end_time - tracker.start_time).total_seconds(), 2)

            except Exception as exc:
                initial_state["status"] = "FAILED"
                initial_state["error_message"] = str(exc)
                tracker.finish_pipeline(status="FAILED", error_message=str(exc))
            finally:
                lock.release()

        # Run via BackgroundTasks or standard background thread
        if background_tasks:
            background_tasks.add_task(run_worker)
        else:
            thread = threading.Thread(target=run_worker, daemon=True)
            thread.start()

        return PipelineRunResponse(**initial_state)

    def list_pipeline_runs(self, limit: int = 50, offset: int = 0) -> List[PipelineRunResponse]:
        """Lists historical pipeline execution runs from database or memory cache."""
        runs = []

        if self.engine:
            try:
                with self.engine.connect() as conn:
                    result = conn.execute(
                        text("""
                            SELECT run_id, pipeline_name, status, start_time, end_time, 
                                   duration_seconds, records_extracted, records_loaded, 
                                   records_rejected, error_message, triggered_by, execution_metadata
                            FROM monitoring.pipeline_runs
                            ORDER BY start_time DESC
                            LIMIT :limit OFFSET :offset;
                        """),
                        {"limit": limit, "offset": offset},
                    )
                    for row in result.mappings().all():
                        runs.append(
                            PipelineRunResponse(
                                run_id=str(row["run_id"]),
                                pipeline_name=row["pipeline_name"],
                                status=row["status"],
                                start_time=row["start_time"],
                                end_time=row["end_time"],
                                duration_seconds=float(row["duration_seconds"]) if row["duration_seconds"] else None,
                                records_extracted=int(row["records_extracted"] or 0),
                                records_loaded=int(row["records_loaded"] or 0),
                                records_rejected=int(row["records_rejected"] or 0),
                                error_message=row["error_message"],
                                triggered_by=row["triggered_by"] or "api",
                                execution_metadata=row["execution_metadata"] if isinstance(row["execution_metadata"], dict) else None,
                            )
                        )
                    if runs:
                        return runs
            except Exception:
                pass

        # Fallback to in-memory list
        sorted_runs = sorted(self._recent_runs.values(), key=lambda r: r["start_time"], reverse=True)
        return [PipelineRunResponse(**r) for r in sorted_runs[offset : offset + limit]]

    def get_pipeline_run(self, run_id: str) -> PipelineRunResponse:
        """Retrieves details of a single pipeline run."""
        if run_id in self._recent_runs:
            return PipelineRunResponse(**self._recent_runs[run_id])

        if self.engine:
            try:
                with self.engine.connect() as conn:
                    result = conn.execute(
                        text("SELECT * FROM monitoring.pipeline_runs WHERE run_id = :run_id;"),
                        {"run_id": run_id},
                    ).mappings().first()
                    if result:
                        return PipelineRunResponse(
                            run_id=str(result["run_id"]),
                            pipeline_name=result["pipeline_name"],
                            status=result["status"],
                            start_time=result["start_time"],
                            end_time=result["end_time"],
                            duration_seconds=float(result["duration_seconds"]) if result["duration_seconds"] else None,
                            records_extracted=int(result["records_extracted"] or 0),
                            records_loaded=int(result["records_loaded"] or 0),
                            records_rejected=int(result["records_rejected"] or 0),
                            error_message=result["error_message"],
                            triggered_by=result["triggered_by"] or "api",
                            execution_metadata=result["execution_metadata"] if isinstance(result["execution_metadata"], dict) else None,
                        )
            except Exception:
                pass

        raise EntityNotFoundException("PipelineRun", run_id)

    def get_pipeline_logs(self, run_id: Optional[str] = None, limit: int = 100) -> List[PipelineLogEntry]:
        """Retrieves log events for a specific run or latest system events."""
        logs = []

        if self.engine and run_id:
            try:
                with self.engine.connect() as conn:
                    result = conn.execute(
                        text("""
                            SELECT log_id, run_id, timestamp, log_level, component, message, details
                            FROM monitoring.pipeline_logs
                            WHERE run_id = :run_id
                            ORDER BY timestamp ASC
                            LIMIT :limit;
                        """),
                        {"run_id": run_id, "limit": limit},
                    )
                    for row in result.mappings().all():
                        logs.append(
                            PipelineLogEntry(
                                log_id=row["log_id"],
                                run_id=str(row["run_id"]),
                                timestamp=row["timestamp"],
                                log_level=row["log_level"],
                                component=row["component"],
                                message=row["message"],
                                details=row["details"] if isinstance(row["details"], dict) else None,
                            )
                        )
                    if logs:
                        return logs
            except Exception:
                pass

        # Fallback to local run log file
        if run_id:
            log_file = self.logs_dir / f"run_{run_id}.log"
            if log_file.exists():
                lines = log_file.read_text(encoding="utf-8").splitlines()[-limit:]
                for line in lines:
                    logs.append(
                        PipelineLogEntry(
                            run_id=run_id,
                            timestamp=datetime.now(timezone.utc),
                            log_level="INFO",
                            component="LogFile",
                            message=line,
                        )
                    )

        return logs
