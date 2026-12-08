"""Durable Multi-Format Dataset & Discovery Service.

Handles persistent file storage on mounted disk volumes, SQLite/PostgreSQL metadata
persistence, SHA-256 duplicate detection, ownership & workspace isolation, safe parsing,
and AI Data Discovery + Roadmap generation.
"""

from __future__ import annotations

import hashlib
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import BackgroundTasks, HTTPException, UploadFile, status

root_dir = Path(__file__).resolve().parent.parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from app.core.exceptions import AppException, EntityNotFoundException
from app.repositories.workspace_repository import WorkspaceRepository
from app.services.file_parser import classify_and_parse_file
from etl.config import DATASET_REGISTRY, RAW_DATA_DIR
from generative_ai.data_discovery import run_full_data_discovery


class DatasetService:
    """Authoritative backend dataset persistence, parsing, and AI discovery service."""

    MAX_UPLOAD_BYTES = 200 * 1024 * 1024  # 200 MB

    def __init__(self, repo: Optional[WorkspaceRepository] = None, raw_dir: Optional[Path] = None) -> None:
        self.repo = repo or WorkspaceRepository()
        self.raw_dir = raw_dir or RAW_DATA_DIR
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        val = float(size_bytes)
        for unit in ["B", "KB", "MB", "GB"]:
            if val < 1024.0:
                return f"{val:.1f} {unit}"
            val /= 1024.0
        return f"{val:.1f} TB"

    def _get_owned_or_404(self, dataset_id: str, workspace_id: str, owner_id: str, touch_access: bool = False) -> Dict[str, Any]:
        ds = self.repo.get_dataset(dataset_id, workspace_id=workspace_id, owner_id=owner_id, touch_access=touch_access)
        if not ds:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset '{dataset_id}' not found or not accessible in this workspace.",
            )
        return ds

    def list_datasets(
        self,
        workspace_id: str = "default_workspace",
        owner_id: str = "default_analyst",
        include_archived: bool = False,
        only_archived: bool = False,
    ) -> List[Dict[str, Any]]:
        rows = self.repo.list_datasets(
            workspace_id=workspace_id,
            owner_id=owner_id,
            include_archived=include_archived,
            only_archived=only_archived,
        )
        for r in rows:
            r["size_formatted"] = self._format_size(r["file_size_bytes"])
            r["exists_on_disk"] = Path(r["stored_file_ref"]).exists()
        return rows

    def list_system_olist_datasets(self) -> List[Dict[str, Any]]:
        """Preserves compatibility for ETL registry inspection."""
        out: List[Dict[str, Any]] = []
        for key, conf in DATASET_REGISTRY.items():
            fp = self.raw_dir / conf["file_name"]
            exists = fp.exists()
            size = fp.stat().st_size if exists else 0
            out.append(
                {
                    "id": key,
                    "file_name": conf["file_name"],
                    "exists_on_disk": exists,
                    "size_bytes": size,
                    "size_formatted": self._format_size(size) if exists else "0 B",
                    "expected_columns": conf["expected_columns"],
                    "staging_table": conf["staging_table"],
                    "primary_key": conf["primary_key"],
                }
            )
        return out

    async def save_uploaded_file(
        self,
        file: UploadFile,
        workspace_id: str = "default_workspace",
        owner_id: str = "default_analyst",
        conflict_strategy: str = "prompt",  # prompt | new_copy | new_version
        dataset_name: Optional[str] = None,
        selected_sheet: Optional[str] = None,
        background_tasks: Optional[BackgroundTasks] = None,
    ) -> Dict[str, Any]:
        """Stores uploaded file durably using a safe UUID name, checks duplicates, parses, and runs discovery."""
        raw_filename = Path(file.filename or "").name.strip()
        if not raw_filename:
            raise AppException("Missing filename on upload.")

        ext = Path(raw_filename).suffix.lower()
        safe_storage_dir = (self.repo.uploads_root / workspace_id / "uploads").resolve()
        safe_storage_dir.mkdir(parents=True, exist_ok=True)

        temp_id = uuid.uuid4().hex[:12]
        safe_stored_name = f"ds_{temp_id}{ext}"
        stored_path = (safe_storage_dir / safe_stored_name).resolve()

        # Path traversal guard
        if not stored_path.is_relative_to(safe_storage_dir):
            raise AppException("Invalid storage path: Path traversal blocked.")

        sha = hashlib.sha256()
        size_bytes = 0
        with open(stored_path, "wb") as buf:
            while chunk := await file.read(16384):
                size_bytes += len(chunk)
                if size_bytes > self.MAX_UPLOAD_BYTES:
                    buf.close()
                    stored_path.unlink(missing_ok=True)
                    raise AppException("Uploaded file exceeds 200 MB size limit.")
                buf.write(chunk)
                sha.update(chunk)

        checksum = sha.hexdigest()
        if size_bytes == 0:
            stored_path.unlink(missing_ok=True)
            raise AppException("Uploaded file is empty (0 bytes).")

        # Duplicate detection check
        existing_dup = self.repo.find_duplicate(workspace_id, owner_id, checksum)
        parent_id = None
        version = 1
        if existing_dup:
            if conflict_strategy == "prompt":
                stored_path.unlink(missing_ok=True)
                return {
                    "duplicate_detected": True,
                    "existing_dataset": existing_dup,
                    "checksum": checksum,
                    "message": f"An identical file ('{existing_dup['original_filename']}') already exists in your workspace.",
                }
            elif conflict_strategy == "new_version":
                parent_id = existing_dup["dataset_id"]
                version = int(existing_dup["dataset_version"]) + 1

        # Parse and validate content safely before finalizing
        try:
            parsed = classify_and_parse_file(stored_path, raw_filename, selected_sheet=selected_sheet, preview_limit=20)
        except ValueError as exc:
            stored_path.unlink(missing_ok=True)
            raise AppException(str(exc)) from exc

        dataset_id = f"ds-{temp_id}"
        clean_title = (dataset_name or Path(raw_filename).stem.replace("_", " ").replace("-", " ").title()).strip()

        created = self.repo.create_dataset(
            {
                "dataset_id": dataset_id,
                "workspace_id": workspace_id,
                "owner_id": owner_id,
                "original_filename": raw_filename,
                "stored_file_ref": str(stored_path),
                "file_format": parsed["file_format"],
                "file_classification": parsed["file_classification"],
                "file_size_bytes": size_bytes,
                "checksum_sha256": checksum,
                "dataset_name": clean_title,
                "row_count": parsed["row_count"],
                "column_count": parsed["column_count"],
                "sheet_names": parsed["sheet_names"],
                "selected_sheet": parsed["selected_sheet"],
                "processing_status": "profiling",
                "dataset_version": version,
                "parent_dataset_id": parent_id,
            }
        )

        # Update user's last active dataset automatically
        self.repo.update_preferences(owner_id, workspace_id, {"last_active_dataset_id": dataset_id})

        # Run AI Data Discovery immediately (or in background when requested)
        discovery_res = self._run_discovery_internal(created, parsed)

        return {
            "duplicate_detected": False,
            "dataset": self.get_dataset(dataset_id, workspace_id, owner_id),
            "preview": {
                "dataset_id": dataset_id,
                "columns": parsed["columns"],
                "total_preview_rows": len(parsed["preview_rows"]),
                "rows": parsed["preview_rows"],
            },
            "discovery": discovery_res,
            "message": f"'{raw_filename}' permanently saved & analyzed ({self._format_size(size_bytes)}).",
        }

    def _run_discovery_internal(self, ds: Dict[str, Any], parsed: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        dataset_id = ds["dataset_id"]
        self.repo.update_dataset(dataset_id, ds["workspace_id"], ds["owner_id"], {"processing_status": "validating"})
        if parsed is None:
            parsed = classify_and_parse_file(
                Path(ds["stored_file_ref"]),
                ds["original_filename"],
                selected_sheet=ds.get("selected_sheet"),
                preview_limit=20,
            )

        discovery = run_full_data_discovery(
            dataset_name=ds["dataset_name"],
            original_filename=ds["original_filename"],
            file_classification=parsed["file_classification"],
            df=parsed.get("dataframe"),
            document_data=parsed.get("document_data"),
        )
        self.repo.save_discovery(dataset_id, discovery)
        self.repo.save_roadmap(dataset_id, ds["workspace_id"], discovery["roadmap_steps"], current_step=2)
        self.repo.update_dataset(
            dataset_id,
            ds["workspace_id"],
            ds["owner_id"],
            {
                "processing_status": "ready",
                "ai_analysis_status": "completed",
                "row_count": parsed["row_count"],
                "column_count": parsed["column_count"],
                "detected_domain": discovery["domain_analysis"]["detected_domain"],
                "domain_confidence": discovery["domain_analysis"]["confidence"],
                "data_quality_score": discovery["profile"].get("data_quality_score", 100.0),
            },
        )
        self.repo.add_history(dataset_id, "ai_discovery_completed", "ready", {"domain": discovery["domain_analysis"]["detected_domain"]})
        self.repo.log_activity(
            ds["workspace_id"],
            ds["owner_id"],
            dataset_id,
            "ai_discovery_completed",
            f"AI Discovery completed for {ds['dataset_name']}",
            f"Detected domain: {discovery['domain_analysis']['detected_domain']} | {len(discovery['use_cases'])} use cases recommended",
        )
        return discovery

    def get_dataset(self, dataset_id: str, workspace_id: str = "default_workspace", owner_id: str = "default_analyst") -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id, touch_access=True)
        ds["size_formatted"] = self._format_size(ds["file_size_bytes"])
        ds["exists_on_disk"] = Path(ds["stored_file_ref"]).exists()
        return ds

    def preview_dataset(self, dataset_id: str, workspace_id: str, owner_id: str, limit: int = 20) -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id, touch_access=True)
        fpath = Path(ds["stored_file_ref"])
        if not fpath.exists():
            raise AppException("Stored dataset file is missing on disk.")
        parsed = classify_and_parse_file(fpath, ds["original_filename"], selected_sheet=ds.get("selected_sheet"), preview_limit=limit)
        return {
            "dataset_id": dataset_id,
            "columns": parsed["columns"],
            "total_preview_rows": len(parsed["preview_rows"]),
            "rows": parsed["preview_rows"],
            "sheet_names": parsed["sheet_names"],
            "selected_sheet": parsed["selected_sheet"],
        }

    def get_status(self, dataset_id: str, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        return {
            "dataset_id": ds["dataset_id"],
            "processing_status": ds["processing_status"],
            "ai_analysis_status": ds["ai_analysis_status"],
            "data_quality_score": ds["data_quality_score"],
            "processing_errors": ds["processing_errors"],
            "updated_at": ds["updated_at"],
        }

    def get_profile(self, dataset_id: str, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        disc = self.repo.get_discovery(dataset_id)
        if not disc:
            disc = self._run_discovery_internal(ds)
        return {"dataset_id": dataset_id, **disc["profile"]}

    def get_discovery(self, dataset_id: str, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id, touch_access=True)
        disc = self.repo.get_discovery(dataset_id)
        if not disc:
            disc = self._run_discovery_internal(ds)
        roadmap = self.repo.get_roadmap(dataset_id)
        return {"dataset": self.get_dataset(dataset_id, workspace_id, owner_id), "discovery": disc, "roadmap": roadmap}

    def run_discovery(self, dataset_id: str, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        disc = self._run_discovery_internal(ds)
        roadmap = self.repo.get_roadmap(dataset_id)
        return {"dataset": self.get_dataset(dataset_id, workspace_id, owner_id), "discovery": disc, "roadmap": roadmap}

    def get_history(self, dataset_id: str, workspace_id: str, owner_id: str) -> List[Dict[str, Any]]:
        self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        return self.repo.get_history(dataset_id)

    def patch_dataset(self, dataset_id: str, workspace_id: str, owner_id: str, patch: Dict[str, Any]) -> Dict[str, Any]:
        self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        updated = self.repo.update_dataset(dataset_id, workspace_id, owner_id, patch)
        if not updated:
            raise EntityNotFoundException("Dataset", dataset_id)
        if "selected_sheet" in patch:
            self._run_discovery_internal(updated)
        if "detected_domain" in patch:
            disc = self.repo.get_discovery(dataset_id)
            if disc:
                disc["domain_analysis"]["detected_domain"] = patch["detected_domain"]
                disc["domain_analysis"]["evidence"] = ["Manually confirmed by user."]
                self.repo.save_discovery(dataset_id, disc)
        return self.get_dataset(dataset_id, workspace_id, owner_id)

    def reprocess_dataset(self, dataset_id: str, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        self.repo.add_history(dataset_id, "dataset_reprocessed", "processing", {})
        self._run_discovery_internal(ds)
        return self.get_dataset(dataset_id, workspace_id, owner_id)

    def archive_dataset(self, dataset_id: str, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        self.repo.update_dataset(dataset_id, workspace_id, owner_id, {"is_archived": True, "processing_status": "archived"})
        self.repo.add_history(dataset_id, "dataset_archived", "archived", {})
        return self.get_dataset(dataset_id, workspace_id, owner_id)

    def restore_dataset(self, dataset_id: str, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        self.repo.update_dataset(dataset_id, workspace_id, owner_id, {"is_archived": False, "processing_status": "ready"})
        self.repo.add_history(dataset_id, "dataset_restored", "ready", {})
        return self.get_dataset(dataset_id, workspace_id, owner_id)

    def delete_dataset_file(self, dataset_id: str, workspace_id: str = "default_workspace", owner_id: str = "default_analyst") -> Dict[str, Any]:
        ds = self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        fpath = Path(ds["stored_file_ref"])
        if fpath.exists():
            fpath.unlink(missing_ok=True)
        self.repo.delete_dataset(dataset_id, workspace_id, owner_id)
        return {"message": f"Deleted dataset '{ds['dataset_name']}'.", "success": True}

    def update_roadmap_step(
        self,
        dataset_id: str,
        workspace_id: str,
        owner_id: str,
        step_number: int,
        new_status: str,
    ) -> Dict[str, Any]:
        self._get_owned_or_404(dataset_id, workspace_id, owner_id)
        rm = self.repo.get_roadmap(dataset_id)
        if not rm:
            raise EntityNotFoundException("Roadmap", dataset_id)
        steps = rm["steps"]
        next_step = rm["current_step_number"]
        for s in steps:
            if s["step_number"] == step_number:
                s["status"] = new_status
                if new_status in ("completed", "skipped"):
                    next_step = min(len(steps), step_number + 1)
        return self.repo.save_roadmap(dataset_id, workspace_id, steps, current_step=next_step)

    def seed_sample_dataset(self, workspace_id: str, owner_id: str) -> Dict[str, Any]:
        """Creates a clearly labeled sample retail CSV inside the user's workspace for instant demo."""
        sample_dir = (self.repo.uploads_root / workspace_id / "uploads").resolve()
        sample_dir.mkdir(parents=True, exist_ok=True)
        sample_path = sample_dir / "sample_retail_demo.csv"
        from machine_learning.data_access.olist_reference_loader import load_deterministic_category_daily

        cat_df = load_deterministic_category_daily().head(360)
        cat_df.to_csv(sample_path, index=False)
        checksum = hashlib.sha256(sample_path.read_bytes()).hexdigest()
        existing = self.repo.find_duplicate(workspace_id, owner_id, checksum)
        if existing:
            self.repo.update_preferences(owner_id, workspace_id, {"last_active_dataset_id": existing["dataset_id"]})
            return {"dataset": self.get_dataset(existing["dataset_id"], workspace_id, owner_id), "already_exists": True}

        ds_id = f"ds-sample-{uuid.uuid4().hex[:6]}"
        created = self.repo.create_dataset(
            {
                "dataset_id": ds_id,
                "workspace_id": workspace_id,
                "owner_id": owner_id,
                "original_filename": "sample_retail_ecommerce.csv",
                "stored_file_ref": str(sample_path),
                "file_format": "CSV",
                "file_classification": "structured_tabular",
                "file_size_bytes": sample_path.stat().st_size,
                "checksum_sha256": checksum,
                "dataset_name": "Sample E-Commerce Retail Dataset",
                "dataset_description": "Clearly labeled sample retail dataset for interactive guided exploration.",
                "row_count": int(len(cat_df)),
                "column_count": int(len(cat_df.columns)),
                "is_sample": True,
                "processing_status": "profiling",
            }
        )
        self._run_discovery_internal(created)
        self.repo.update_preferences(owner_id, workspace_id, {"last_active_dataset_id": ds_id})
        return {"dataset": self.get_dataset(ds_id, workspace_id, owner_id), "already_exists": False}
