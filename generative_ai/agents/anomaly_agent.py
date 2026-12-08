"""Agent 5: Anomaly Investigation Specialist Agent."""

from __future__ import annotations

from typing import Any, Dict, Optional

from generative_ai.tools import AnomalyTool, QualityTool


class AnomalyInvestigationAgent:
    """Retrieves anomalies, dimensional investigations, and data quality completeness evidence."""

    def __init__(self) -> None:
        self.anomaly_tool = AnomalyTool()
        self.quality_tool = QualityTool()

    def run(self, severity: Optional[str] = None, limit: int = 8) -> Dict[str, Any]:
        anom_data = self.anomaly_tool.get_anomalies_and_investigations(severity=severity, limit=limit)
        quality_data = self.quality_tool.inspect_data_quality()
        return {
            "agent": "AnomalyInvestigationAgent",
            "status": "success",
            "anomalies": anom_data["anomalies"],
            "investigations": anom_data["investigations"],
            "severity_counts": anom_data["severity_counts"],
            "data_quality": quality_data,
        }
