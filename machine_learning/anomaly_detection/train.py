"""Training Pipeline for Unsupervised Anomaly Detection Models."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict
import uuid

from machine_learning.anomaly_detection.autoencoder import AutoencoderDetector
from machine_learning.anomaly_detection.isolation_forest import IsolationForestDetector
from machine_learning.config import get_ml_settings
from machine_learning.data_access import WarehouseReader
from machine_learning.preprocessing import compute_dataset_fingerprint, prepare_continuous_daily_series


def train_anomaly_detectors() -> Dict[str, Any]:
    """Trains Isolation Forest and optional PyTorch Autoencoder on validated daily KPIs."""
    settings = get_ml_settings()
    version_tag = datetime.now(timezone.utc).strftime("v%Y%m%d.%H%M%S")
    reader = WarehouseReader()
    raw_df, data_source = reader.load_daily_business_metrics()
    clean_df = prepare_continuous_daily_series(raw_df, date_col="metric_date")
    fp = compute_dataset_fingerprint(clean_df)

    # 1. Isolation Forest
    if_det = IsolationForestDetector(contamination=settings.ISOLATION_FOREST_CONTAMINATION)
    if_det.fit(clean_df)
    if_path = settings.ARTIFACTS_DIR / f"isolation_forest_{version_tag}.joblib"
    if_det.save(if_path)
    if_scored = if_det.score(clean_df)
    if_flagged = int(if_scored["is_anomaly"].sum())

    models = [
        {
            "model_id": f"isolation_forest_{version_tag}",
            "model_name": "Isolation Forest (Multivariate KPI)",
            "model_type": "isolation_forest",
            "model_version": version_tag,
            "artifact_path": str(if_path),
            "flagged_days": if_flagged,
            "contamination": settings.ISOLATION_FOREST_CONTAMINATION,
        }
    ]

    # 2. Optional PyTorch Autoencoder when sufficient history exists
    if len(clean_df) >= settings.MIN_HISTORY_FOR_LSTM:
        ae = AutoencoderDetector(epochs=40)
        ae_meta = ae.fit(clean_df)
        ae_path = settings.ARTIFACTS_DIR / f"autoencoder_{version_tag}.pt"
        ae.save(ae_path)
        ae_scored = ae.score(clean_df)
        models.append(
            {
                "model_id": f"autoencoder_{version_tag}",
                "model_name": "PyTorch KPI Autoencoder",
                "model_type": "autoencoder",
                "model_version": version_tag,
                "artifact_path": str(ae_path),
                "flagged_days": int(ae_scored["ae_is_anomaly"].sum()),
                "threshold": ae_meta["threshold"],
                "final_reconstruction_loss": ae_meta["final_reconstruction_loss"],
            }
        )

    return {
        "run_id": f"anom-run-{uuid.uuid4().hex[:8]}",
        "data_source": data_source,
        "dataset_fingerprint": fp,
        "history_days": int(len(clean_df)),
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "models": models,
    }
