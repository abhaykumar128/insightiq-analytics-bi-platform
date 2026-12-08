"""Durable SQLite + PostgreSQL-Sync Workspace & Dataset Metadata Repository.

Stored inside `data/workspace_registry.db` (mounted persistently in Docker via `./data:/app/data`),
so datasets, discovery reports, roadmaps, saved analyses/charts, onboarding state, and activity
history survive tab switches, browser closes, backend restarts, and container restarts.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


class WorkspaceRepository:
    """Thread-safe persistent workspace & dataset registry with owner/workspace isolation."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        root_dir = Path(__file__).resolve().parent.parent.parent.parent
        data_dir = root_dir / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path or (data_dir / "workspace_registry.db")
        self.uploads_root = data_dir / "workspaces"
        self.uploads_root.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        with self._conn() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS workspaces (
                    workspace_id TEXT PRIMARY KEY,
                    owner_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS datasets (
                    dataset_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    owner_id TEXT NOT NULL,
                    original_filename TEXT NOT NULL,
                    stored_file_ref TEXT NOT NULL,
                    file_format TEXT NOT NULL,
                    file_classification TEXT NOT NULL,
                    file_size_bytes INTEGER NOT NULL,
                    checksum_sha256 TEXT NOT NULL,
                    dataset_name TEXT NOT NULL,
                    dataset_description TEXT DEFAULT '',
                    row_count INTEGER NOT NULL DEFAULT 0,
                    column_count INTEGER NOT NULL DEFAULT 0,
                    sheet_names_json TEXT NOT NULL DEFAULT '[]',
                    selected_sheet TEXT,
                    detected_domain TEXT NOT NULL DEFAULT 'unknown',
                    domain_confidence REAL NOT NULL DEFAULT 0.0,
                    processing_status TEXT NOT NULL DEFAULT 'uploaded',
                    data_quality_score REAL,
                    dataset_version INTEGER NOT NULL DEFAULT 1,
                    parent_dataset_id TEXT,
                    processing_errors_json TEXT NOT NULL DEFAULT '[]',
                    related_pipeline_run_ids_json TEXT NOT NULL DEFAULT '[]',
                    ai_analysis_status TEXT NOT NULL DEFAULT 'pending',
                    is_archived INTEGER NOT NULL DEFAULT 0,
                    is_sample INTEGER NOT NULL DEFAULT 0,
                    upload_timestamp TEXT NOT NULL,
                    last_accessed_timestamp TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_ds_owner_ws ON datasets(workspace_id, owner_id, is_archived);
                CREATE INDEX IF NOT EXISTS idx_ds_checksum ON datasets(workspace_id, owner_id, checksum_sha256);

                CREATE TABLE IF NOT EXISTS dataset_history (
                    history_id TEXT PRIMARY KEY,
                    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
                    event_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    details_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS dataset_discovery (
                    dataset_id TEXT PRIMARY KEY REFERENCES datasets(dataset_id) ON DELETE CASCADE,
                    discovery_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS analytics_roadmaps (
                    roadmap_id TEXT PRIMARY KEY,
                    dataset_id TEXT NOT NULL UNIQUE REFERENCES datasets(dataset_id) ON DELETE CASCADE,
                    workspace_id TEXT NOT NULL,
                    steps_json TEXT NOT NULL,
                    current_step_number INTEGER NOT NULL DEFAULT 1,
                    completion_pct REAL NOT NULL DEFAULT 0.0,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS user_preferences (
                    user_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    experience_level TEXT NOT NULL DEFAULT 'beginner',
                    last_active_dataset_id TEXT,
                    external_ai_enabled INTEGER NOT NULL DEFAULT 1,
                    preferences_json TEXT NOT NULL DEFAULT '{}',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS onboarding_progress (
                    user_id TEXT PRIMARY KEY,
                    welcome_completed INTEGER NOT NULL DEFAULT 0,
                    sidebar_tour_completed INTEGER NOT NULL DEFAULT 0,
                    completed_page_tours_json TEXT NOT NULL DEFAULT '[]',
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS saved_analyses (
                    analysis_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    owner_id TEXT NOT NULL,
                    dataset_id TEXT,
                    title TEXT NOT NULL,
                    analysis_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS saved_charts (
                    chart_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    owner_id TEXT NOT NULL,
                    dataset_id TEXT,
                    title TEXT NOT NULL,
                    chart_spec_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS activity_history (
                    activity_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    owner_id TEXT NOT NULL,
                    dataset_id TEXT,
                    event_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL
                );
                """
            )

    def ensure_workspace(self, workspace_id: str, owner_id: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO workspaces (workspace_id, owner_id, name, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (workspace_id, owner_id, "My Analytics Workspace", now, now),
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO user_preferences (user_id, workspace_id, experience_level, updated_at)
                VALUES (?, ?, 'beginner', ?)
                """,
                (owner_id, workspace_id, now),
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO onboarding_progress (user_id, updated_at)
                VALUES (?, ?)
                """,
                (owner_id, now),
            )

    def _row_to_dataset(self, r: sqlite3.Row) -> Dict[str, Any]:
        return {
            "dataset_id": r["dataset_id"],
            "workspace_id": r["workspace_id"],
            "owner_id": r["owner_id"],
            "original_filename": r["original_filename"],
            "stored_file_ref": r["stored_file_ref"],
            "file_format": r["file_format"],
            "file_classification": r["file_classification"],
            "file_size_bytes": r["file_size_bytes"],
            "checksum_sha256": r["checksum_sha256"],
            "dataset_name": r["dataset_name"],
            "dataset_description": r["dataset_description"],
            "row_count": r["row_count"],
            "column_count": r["column_count"],
            "sheet_names": json.loads(r["sheet_names_json"]),
            "selected_sheet": r["selected_sheet"],
            "detected_domain": r["detected_domain"],
            "domain_confidence": r["domain_confidence"],
            "processing_status": r["processing_status"],
            "data_quality_score": r["data_quality_score"],
            "dataset_version": r["dataset_version"],
            "parent_dataset_id": r["parent_dataset_id"],
            "processing_errors": json.loads(r["processing_errors_json"]),
            "related_pipeline_run_ids": json.loads(r["related_pipeline_run_ids_json"]),
            "ai_analysis_status": r["ai_analysis_status"],
            "is_archived": bool(r["is_archived"]),
            "is_sample": bool(r["is_sample"]),
            "upload_timestamp": r["upload_timestamp"],
            "last_accessed_timestamp": r["last_accessed_timestamp"],
            "updated_at": r["updated_at"],
        }

    def find_duplicate(self, workspace_id: str, owner_id: str, checksum: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT * FROM datasets
                WHERE workspace_id = ? AND owner_id = ? AND checksum_sha256 = ? AND is_archived = 0
                ORDER BY dataset_version DESC LIMIT 1
                """,
                (workspace_id, owner_id, checksum),
            ).fetchone()
            return self._row_to_dataset(row) if row else None

    def create_dataset(self, record: Dict[str, Any]) -> Dict[str, Any]:
        self.ensure_workspace(record["workspace_id"], record["owner_id"])
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO datasets (
                    dataset_id, workspace_id, owner_id, original_filename, stored_file_ref,
                    file_format, file_classification, file_size_bytes, checksum_sha256,
                    dataset_name, dataset_description, row_count, column_count,
                    sheet_names_json, selected_sheet, detected_domain, domain_confidence,
                    processing_status, data_quality_score, dataset_version, parent_dataset_id,
                    processing_errors_json, related_pipeline_run_ids_json, ai_analysis_status,
                    is_archived, is_sample, upload_timestamp, last_accessed_timestamp, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["dataset_id"],
                    record["workspace_id"],
                    record["owner_id"],
                    record["original_filename"],
                    record["stored_file_ref"],
                    record["file_format"],
                    record["file_classification"],
                    record["file_size_bytes"],
                    record["checksum_sha256"],
                    record["dataset_name"],
                    record.get("dataset_description", ""),
                    record.get("row_count", 0),
                    record.get("column_count", 0),
                    json.dumps(record.get("sheet_names", [])),
                    record.get("selected_sheet"),
                    record.get("detected_domain", "unknown"),
                    record.get("domain_confidence", 0.0),
                    record.get("processing_status", "uploaded"),
                    record.get("data_quality_score"),
                    record.get("dataset_version", 1),
                    record.get("parent_dataset_id"),
                    json.dumps(record.get("processing_errors", [])),
                    json.dumps(record.get("related_pipeline_run_ids", [])),
                    record.get("ai_analysis_status", "pending"),
                    int(bool(record.get("is_archived", False))),
                    int(bool(record.get("is_sample", False))),
                    now,
                    now,
                    now,
                ),
            )
        self.add_history(record["dataset_id"], "dataset_uploaded", record.get("processing_status", "uploaded"), {"filename": record["original_filename"]})
        self.log_activity(
            record["workspace_id"],
            record["owner_id"],
            record["dataset_id"],
            "dataset_uploaded",
            f"Uploaded {record['dataset_name']}",
            f"{record['original_filename']} ({record['file_format']}, {record.get('row_count', 0)} rows)",
        )
        return self.get_dataset(record["dataset_id"], record["workspace_id"], record["owner_id"])  # type: ignore[return-value]

    def list_datasets(
        self,
        workspace_id: str,
        owner_id: str,
        include_archived: bool = False,
        only_archived: bool = False,
    ) -> List[Dict[str, Any]]:
        self.ensure_workspace(workspace_id, owner_id)
        with self._conn() as conn:
            if only_archived:
                rows = conn.execute(
                    "SELECT * FROM datasets WHERE workspace_id = ? AND owner_id = ? AND is_archived = 1 ORDER BY updated_at DESC",
                    (workspace_id, owner_id),
                ).fetchall()
            elif include_archived:
                rows = conn.execute(
                    "SELECT * FROM datasets WHERE workspace_id = ? AND owner_id = ? ORDER BY upload_timestamp DESC",
                    (workspace_id, owner_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM datasets WHERE workspace_id = ? AND owner_id = ? AND is_archived = 0 ORDER BY upload_timestamp DESC",
                    (workspace_id, owner_id),
                ).fetchall()
        return [self._row_to_dataset(r) for r in rows]

    def get_dataset(
        self,
        dataset_id: str,
        workspace_id: str,
        owner_id: str,
        touch_access: bool = False,
    ) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM datasets WHERE dataset_id = ? AND workspace_id = ? AND owner_id = ?",
                (dataset_id, workspace_id, owner_id),
            ).fetchone()
            if not row:
                return None
            if touch_access:
                now = datetime.now(timezone.utc).isoformat()
                conn.execute("UPDATE datasets SET last_accessed_timestamp = ? WHERE dataset_id = ?", (now, dataset_id))
            return self._row_to_dataset(row)

    def update_dataset(self, dataset_id: str, workspace_id: str, owner_id: str, fields: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        ds = self.get_dataset(dataset_id, workspace_id, owner_id)
        if not ds:
            return None
        allowed = {
            "dataset_name",
            "dataset_description",
            "selected_sheet",
            "row_count",
            "column_count",
            "detected_domain",
            "domain_confidence",
            "processing_status",
            "data_quality_score",
            "ai_analysis_status",
            "is_archived",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if "processing_errors" in fields:
            updates["processing_errors_json"] = json.dumps(fields["processing_errors"])
        if "is_archived" in updates:
            updates["is_archived"] = int(bool(updates["is_archived"]))
        if not updates:
            return ds
        updates["updated_at"] = datetime.now(timezone.utc).isoformat()

        set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
        params = list(updates.values()) + [dataset_id, workspace_id, owner_id]
        with self._conn() as conn:
            conn.execute(f"UPDATE datasets SET {set_clause} WHERE dataset_id = ? AND workspace_id = ? AND owner_id = ?", params)
        return self.get_dataset(dataset_id, workspace_id, owner_id)

    def delete_dataset(self, dataset_id: str, workspace_id: str, owner_id: str) -> Optional[Dict[str, Any]]:
        ds = self.get_dataset(dataset_id, workspace_id, owner_id)
        if not ds:
            return None
        with self._conn() as conn:
            conn.execute("DELETE FROM datasets WHERE dataset_id = ? AND workspace_id = ? AND owner_id = ?", (dataset_id, workspace_id, owner_id))
        self.log_activity(workspace_id, owner_id, dataset_id, "dataset_deleted", f"Deleted {ds['dataset_name']}", ds["original_filename"])
        return ds

    def add_history(self, dataset_id: str, event_type: str, status: str, details: Optional[Dict[str, Any]] = None) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO dataset_history (history_id, dataset_id, event_type, status, details_json, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (f"hist-{uuid.uuid4().hex[:10]}", dataset_id, event_type, status, json.dumps(details or {}), now),
            )

    def get_history(self, dataset_id: str) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM dataset_history WHERE dataset_id = ? ORDER BY created_at DESC",
                (dataset_id,),
            ).fetchall()
        return [
            {
                "history_id": r["history_id"],
                "dataset_id": r["dataset_id"],
                "event_type": r["event_type"],
                "status": r["status"],
                "details": json.loads(r["details_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def save_discovery(self, dataset_id: str, discovery: Dict[str, Any]) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO dataset_discovery (dataset_id, discovery_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(dataset_id) DO UPDATE SET discovery_json = excluded.discovery_json, updated_at = excluded.updated_at
                """,
                (dataset_id, json.dumps(discovery, default=str), now),
            )

    def get_discovery(self, dataset_id: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT discovery_json FROM dataset_discovery WHERE dataset_id = ?", (dataset_id,)).fetchone()
            return json.loads(row["discovery_json"]) if row else None

    def save_roadmap(self, dataset_id: str, workspace_id: str, steps: List[Dict[str, Any]], current_step: int = 1) -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        done_count = sum(1 for s in steps if s.get("status") in ("completed", "skipped"))
        pct = round((done_count / max(1, len(steps))) * 100.0, 2)
        with self._conn() as conn:
            existing = conn.execute("SELECT roadmap_id FROM analytics_roadmaps WHERE dataset_id = ?", (dataset_id,)).fetchone()
            rid = existing["roadmap_id"] if existing else f"rm-{uuid.uuid4().hex[:10]}"
            conn.execute(
                """
                INSERT INTO analytics_roadmaps (roadmap_id, dataset_id, workspace_id, steps_json, current_step_number, completion_pct, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(dataset_id) DO UPDATE SET steps_json = excluded.steps_json, current_step_number = excluded.current_step_number, completion_pct = excluded.completion_pct, updated_at = excluded.updated_at
                """,
                (rid, dataset_id, workspace_id, json.dumps(steps), current_step, pct, now),
            )
        return self.get_roadmap(dataset_id)  # type: ignore[return-value]

    def get_roadmap(self, dataset_id: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            r = conn.execute("SELECT * FROM analytics_roadmaps WHERE dataset_id = ?", (dataset_id,)).fetchone()
            if not r:
                return None
            return {
                "roadmap_id": r["roadmap_id"],
                "dataset_id": r["dataset_id"],
                "workspace_id": r["workspace_id"],
                "steps": json.loads(r["steps_json"]),
                "current_step_number": r["current_step_number"],
                "completion_pct": r["completion_pct"],
                "updated_at": r["updated_at"],
            }

    def list_roadmaps(self, workspace_id: str, owner_id: str) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                """
                SELECT ar.*, d.dataset_name, d.detected_domain
                FROM analytics_roadmaps ar
                JOIN datasets d ON ar.dataset_id = d.dataset_id
                WHERE d.workspace_id = ? AND d.owner_id = ? AND d.is_archived = 0
                ORDER BY ar.updated_at DESC
                """,
                (workspace_id, owner_id),
            ).fetchall()
        return [
            {
                "roadmap_id": r["roadmap_id"],
                "dataset_id": r["dataset_id"],
                "dataset_name": r["dataset_name"],
                "detected_domain": r["detected_domain"],
                "steps": json.loads(r["steps_json"]),
                "current_step_number": r["current_step_number"],
                "completion_pct": r["completion_pct"],
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]

    def get_preferences(self, user_id: str, workspace_id: str) -> Dict[str, Any]:
        self.ensure_workspace(workspace_id, user_id)
        with self._conn() as conn:
            r = conn.execute("SELECT * FROM user_preferences WHERE user_id = ?", (user_id,)).fetchone()
            return {
                "user_id": r["user_id"],
                "workspace_id": r["workspace_id"],
                "experience_level": r["experience_level"],
                "last_active_dataset_id": r["last_active_dataset_id"],
                "external_ai_enabled": bool(r["external_ai_enabled"]),
                "preferences": json.loads(r["preferences_json"]),
                "updated_at": r["updated_at"],
            }

    def update_preferences(self, user_id: str, workspace_id: str, patch: Dict[str, Any]) -> Dict[str, Any]:
        self.ensure_workspace(workspace_id, user_id)
        curr = self.get_preferences(user_id, workspace_id)
        now = datetime.now(timezone.utc).isoformat()
        exp = patch.get("experience_level", curr["experience_level"])
        last_ds = patch.get("last_active_dataset_id", curr["last_active_dataset_id"])
        ext_ai = int(bool(patch.get("external_ai_enabled", curr["external_ai_enabled"])))
        prefs = {**curr["preferences"], **patch.get("preferences", {})}
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE user_preferences
                SET experience_level = ?, last_active_dataset_id = ?, external_ai_enabled = ?, preferences_json = ?, updated_at = ?
                WHERE user_id = ?
                """,
                (exp, last_ds, ext_ai, json.dumps(prefs), now, user_id),
            )
        return self.get_preferences(user_id, workspace_id)

    def get_onboarding(self, user_id: str, workspace_id: str) -> Dict[str, Any]:
        self.ensure_workspace(workspace_id, user_id)
        with self._conn() as conn:
            r = conn.execute("SELECT * FROM onboarding_progress WHERE user_id = ?", (user_id,)).fetchone()
            return {
                "user_id": r["user_id"],
                "welcome_completed": bool(r["welcome_completed"]),
                "sidebar_tour_completed": bool(r["sidebar_tour_completed"]),
                "completed_page_tours": json.loads(r["completed_page_tours_json"]),
                "updated_at": r["updated_at"],
            }

    def update_onboarding(self, user_id: str, workspace_id: str, patch: Dict[str, Any]) -> Dict[str, Any]:
        curr = self.get_onboarding(user_id, workspace_id)
        now = datetime.now(timezone.utc).isoformat()
        wc = int(bool(patch.get("welcome_completed", curr["welcome_completed"])))
        st = int(bool(patch.get("sidebar_tour_completed", curr["sidebar_tour_completed"])))
        tours = list(dict.fromkeys(patch.get("completed_page_tours", curr["completed_page_tours"])))
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE onboarding_progress
                SET welcome_completed = ?, sidebar_tour_completed = ?, completed_page_tours_json = ?, updated_at = ?
                WHERE user_id = ?
                """,
                (wc, st, json.dumps(tours), now, user_id),
            )
        return self.get_onboarding(user_id, workspace_id)

    def save_chart(self, workspace_id: str, owner_id: str, dataset_id: Optional[str], title: str, spec: Dict[str, Any]) -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        cid = f"chart-{uuid.uuid4().hex[:10]}"
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO saved_charts (chart_id, workspace_id, owner_id, dataset_id, title, chart_spec_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (cid, workspace_id, owner_id, dataset_id, title, json.dumps(spec), now),
            )
        self.log_activity(workspace_id, owner_id, dataset_id, "chart_saved", f"Saved chart: {title}")
        return {"chart_id": cid, "dataset_id": dataset_id, "title": title, "chart_spec": spec, "created_at": now}

    def list_saved_charts(self, workspace_id: str, owner_id: str) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM saved_charts WHERE workspace_id = ? AND owner_id = ? ORDER BY created_at DESC",
                (workspace_id, owner_id),
            ).fetchall()
        return [
            {
                "chart_id": r["chart_id"],
                "dataset_id": r["dataset_id"],
                "title": r["title"],
                "chart_spec": json.loads(r["chart_spec_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def save_analysis(self, workspace_id: str, owner_id: str, dataset_id: Optional[str], title: str, analysis_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        aid = f"ana-{uuid.uuid4().hex[:10]}"
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO saved_analyses (analysis_id, workspace_id, owner_id, dataset_id, title, analysis_type, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (aid, workspace_id, owner_id, dataset_id, title, analysis_type, json.dumps(payload), now),
            )
        self.log_activity(workspace_id, owner_id, dataset_id, "analysis_saved", f"Saved analysis: {title}")
        return {"analysis_id": aid, "dataset_id": dataset_id, "title": title, "analysis_type": analysis_type, "payload": payload, "created_at": now}

    def list_saved_analyses(self, workspace_id: str, owner_id: str) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM saved_analyses WHERE workspace_id = ? AND owner_id = ? ORDER BY created_at DESC",
                (workspace_id, owner_id),
            ).fetchall()
        return [
            {
                "analysis_id": r["analysis_id"],
                "dataset_id": r["dataset_id"],
                "title": r["title"],
                "analysis_type": r["analysis_type"],
                "payload": json.loads(r["payload_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def log_activity(
        self,
        workspace_id: str,
        owner_id: str,
        dataset_id: Optional[str],
        event_type: str,
        title: str,
        description: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO activity_history (activity_id, workspace_id, owner_id, dataset_id, event_type, title, description, metadata_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (f"act-{uuid.uuid4().hex[:10]}", workspace_id, owner_id, dataset_id, event_type, title, description, json.dumps(metadata or {}), now),
            )

    def list_activity(self, workspace_id: str, owner_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM activity_history WHERE workspace_id = ? AND owner_id = ? ORDER BY created_at DESC LIMIT ?",
                (workspace_id, owner_id, limit),
            ).fetchall()
        return [
            {
                "activity_id": r["activity_id"],
                "dataset_id": r["dataset_id"],
                "event_type": r["event_type"],
                "title": r["title"],
                "description": r["description"],
                "metadata": json.loads(r["metadata_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]
