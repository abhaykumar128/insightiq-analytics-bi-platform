"""Lightweight MLOps Model Registry with Promotion Gates, Rollback, and Job Tracking."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from machine_learning.config import get_ml_settings


class ModelRegistry:
    """Manages versioned ML model metadata, metrics, active promotion, and rollback."""

    def __init__(self, store_path: Optional[Path] = None) -> None:
        settings = get_ml_settings()
        self.store_path = store_path or (settings.REGISTRY_DIR / "registry_store.json")
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.store_path.exists():
            self._write_store(
                {
                    "models": {},
                    "active_models": {},
                    "training_runs": {},
                    "forecasts_cache": {},
                    "anomalies_cache": {},
                    "drift_reports": [],
                    "prediction_explanations": {},
                }
            )

    def _read_store(self) -> Dict[str, Any]:
        with open(self.store_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write_store(self, data: Dict[str, Any]) -> None:
        with open(self.store_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def get_latest_fingerprint(self, target_metric: str) -> Optional[str]:
        store = self._read_store()
        active_id = store.get("active_models", {}).get(target_metric)
        if active_id and active_id in store.get("models", {}):
            return store["models"][active_id].get("dataset_fingerprint")
        return None

    def record_training_run(self, job_id: str, payload: Dict[str, Any]) -> None:
        store = self._read_store()
        store.setdefault("training_runs", {})[job_id] = payload
        self._write_store(store)

    def get_training_run(self, job_id: str) -> Optional[Dict[str, Any]]:
        store = self._read_store()
        return store.get("training_runs", {}).get(job_id)

    def list_training_runs(self, limit: int = 20) -> List[Dict[str, Any]]:
        store = self._read_store()
        runs = list(store.get("training_runs", {}).values())
        runs.sort(key=lambda r: r.get("started_at", ""), reverse=True)
        return runs[:limit]

    def register_and_maybe_promote(
        self,
        training_result: Dict[str, Any],
        force_promote: bool = False,
    ) -> Dict[str, Any]:
        """Registers all candidate models and promotes the best model only if it passes evaluation."""
        store = self._read_store()
        target_metric = training_result["target_metric"]
        best_id = training_result["best_model_id"]
        now_iso = datetime.now(timezone.utc).isoformat()

        for m in training_result["models"]:
            mid = m["model_id"]
            store["models"][mid] = {
                **m,
                "task_type": "forecasting",
                "target_metric": target_metric,
                "dataset_fingerprint": training_result["dataset_fingerprint"],
                "data_source": training_result["data_source"],
                "history_days": training_result["history_days"],
                "registered_at": now_iso,
                "is_active": False,
                "status": "registered",
            }

        # Promotion gate: compare new best model's validation WAPE against currently active model
        current_active_id = store.get("active_models", {}).get(target_metric)
        new_best = store["models"][best_id]
        promoted = False

        if force_promote or current_active_id is None or current_active_id not in store["models"]:
            promoted = True
        else:
            prev_wape = store["models"][current_active_id].get("val_metrics", {}).get("wape", float("inf"))
            new_wape = new_best.get("val_metrics", {}).get("wape", float("inf"))
            # Promote if new model improves or stays within 2% tolerance
            if new_wape <= prev_wape + 2.0:
                promoted = True

        if promoted:
            if current_active_id and current_active_id in store["models"]:
                store["models"][current_active_id]["is_active"] = False
                store["models"][current_active_id]["status"] = "archived"
            store["models"][best_id]["is_active"] = True
            store["models"][best_id]["status"] = "active"
            store["models"][best_id]["promoted_at"] = now_iso
            store.setdefault("active_models", {})[target_metric] = best_id

        self._write_store(store)
        return {"promoted": promoted, "active_model_id": store["active_models"].get(target_metric)}

    def rollback_model(self, target_metric: str, target_model_id: str) -> Dict[str, Any]:
        store = self._read_store()
        if target_model_id not in store.get("models", {}):
            raise ValueError(f"Model {target_model_id} not found in registry.")
        curr_id = store.get("active_models", {}).get(target_metric)
        if curr_id and curr_id in store["models"]:
            store["models"][curr_id]["is_active"] = False
            store["models"][curr_id]["status"] = "rolled_back"
        store["models"][target_model_id]["is_active"] = True
        store["models"][target_model_id]["status"] = "active"
        store["active_models"][target_metric] = target_model_id
        self._write_store(store)
        return store["models"][target_model_id]

    def list_models(self) -> List[Dict[str, Any]]:
        store = self._read_store()
        models = list(store.get("models", {}).values())
        models.sort(key=lambda m: (m.get("is_active", False), m.get("registered_at", "")), reverse=True)
        return models

    def get_model(self, model_id: str) -> Optional[Dict[str, Any]]:
        return self._read_store().get("models", {}).get(model_id)

    def get_active_model(self, target_metric: str = "revenue") -> Optional[Dict[str, Any]]:
        store = self._read_store()
        mid = store.get("active_models", {}).get(target_metric)
        return store.get("models", {}).get(mid) if mid else None

    def save_forecasts(self, key: str, payload: Dict[str, Any]) -> None:
        store = self._read_store()
        store.setdefault("forecasts_cache", {})[key] = payload
        # Also index individual prediction explanations for /explainability/{prediction_id}
        for pred_id, exp in payload.get("explanations", {}).items():
            store.setdefault("prediction_explanations", {})[pred_id] = exp
        self._write_store(store)

    def get_forecasts(self, key: str) -> Optional[Dict[str, Any]]:
        return self._read_store().get("forecasts_cache", {}).get(key)

    def get_prediction_explanation(self, prediction_id: str) -> Optional[Dict[str, Any]]:
        return self._read_store().get("prediction_explanations", {}).get(prediction_id)

    def save_anomalies(self, payload: Dict[str, Any]) -> None:
        store = self._read_store()
        store["anomalies_cache"] = payload
        self._write_store(store)

    def get_anomalies(self) -> Dict[str, Any]:
        return self._read_store().get("anomalies_cache", {})

    def save_drift_report(self, report: Dict[str, Any]) -> None:
        store = self._read_store()
        reports = store.setdefault("drift_reports", [])
        reports.insert(0, report)
        store["drift_reports"] = reports[:25]
        self._write_store(store)

    def get_drift_reports(self) -> List[Dict[str, Any]]:
        return self._read_store().get("drift_reports", [])
