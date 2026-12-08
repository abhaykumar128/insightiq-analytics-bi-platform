"""Anomaly Retrieval & Automated Investigation Tool."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from machine_learning.anomaly_detection import detect_business_anomalies
from machine_learning.registry import ModelRegistry


class AnomalyTool:
    """Retrieves detected business anomalies and dimensional investigation reports."""

    def __init__(self) -> None:
        self.registry = ModelRegistry()

    def get_anomalies_and_investigations(self, severity: Optional[str] = None, limit: int = 10) -> Dict[str, Any]:
        cached = self.registry.get_anomalies()
        if not cached or not cached.get("anomalies"):
            cached = detect_business_anomalies(limit=25)
            self.registry.save_anomalies(cached)

        anomalies: List[Dict[str, Any]] = cached.get("anomalies", [])
        if severity:
            anomalies = [a for a in anomalies if a.get("severity", "").lower() == severity.lower()]
        anomalies = anomalies[:limit]

        investigations = {
            a["anomaly_id"]: cached.get("investigations", {}).get(a["anomaly_id"])
            for a in anomalies
            if a["anomaly_id"] in cached.get("investigations", {})
        }
        return {
            "total_anomalies": len(anomalies),
            "severity_counts": cached.get("severity_counts", {}),
            "anomalies": anomalies,
            "investigations": investigations,
        }
