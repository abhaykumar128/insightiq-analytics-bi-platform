"""PyTorch Autoencoder Multivariate Anomaly Detector."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.preprocessing import StandardScaler

from machine_learning.anomaly_detection.isolation_forest import ANOMALY_FEATURES


class _AutoencoderNet(nn.Module):
    def __init__(self, input_dim: int, latent_dim: int = 3) -> None:
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 12),
            nn.ReLU(),
            nn.Linear(12, latent_dim),
            nn.ReLU(),
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 12),
            nn.ReLU(),
            nn.Linear(12, input_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.decoder(self.encoder(x))


class AutoencoderDetector:
    """Deep learning reconstruction-error anomaly detector."""

    def __init__(self, epochs: int = 40, lr: float = 1e-3, quantile_threshold: float = 0.96) -> None:
        self.epochs = epochs
        self.lr = lr
        self.quantile_threshold = quantile_threshold
        self.scaler = StandardScaler()
        self.feature_cols: List[str] = list(ANOMALY_FEATURES)
        self.model: Optional[_AutoencoderNet] = None
        self.threshold: float = 1.0

    def fit(self, df: pd.DataFrame) -> Dict[str, float]:
        torch.manual_seed(42)
        X = df[self.feature_cols].astype(float).fillna(0.0).values
        X_scaled = self.scaler.fit_transform(X).astype(np.float32)

        self.model = _AutoencoderNet(input_dim=len(self.feature_cols), latent_dim=3)
        opt = torch.optim.Adam(self.model.parameters(), lr=self.lr)
        loss_fn = nn.MSELoss()
        X_t = torch.from_numpy(X_scaled)

        final_loss = 0.0
        self.model.train()
        for _ in range(self.epochs):
            opt.zero_grad()
            recon = self.model(X_t)
            loss = loss_fn(recon, X_t)
            loss.backward()
            opt.step()
            final_loss = float(loss.item())

        self.model.eval()
        with torch.no_grad():
            recon = self.model(X_t).numpy()
        errors = np.mean((X_scaled - recon) ** 2, axis=1)
        self.threshold = float(np.quantile(errors, self.quantile_threshold))
        return {"final_reconstruction_loss": round(final_loss, 6), "threshold": round(self.threshold, 6)}

    def score(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.model is None:
            raise RuntimeError("AutoencoderDetector must be trained before score().")
        X = df[self.feature_cols].astype(float).fillna(0.0).values
        X_scaled = self.scaler.transform(X).astype(np.float32)
        self.model.eval()
        with torch.no_grad():
            recon = self.model(torch.from_numpy(X_scaled)).numpy()
        errors = np.mean((X_scaled - recon) ** 2, axis=1)
        out = df[["metric_date"]].copy()
        out["ae_reconstruction_error"] = np.round(errors, 6)
        out["ae_is_anomaly"] = errors > self.threshold
        return out

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "state_dict": self.model.state_dict() if self.model else None,
                "scaler_mean": self.scaler.mean_,
                "scaler_scale": self.scaler.scale_,
                "threshold": self.threshold,
                "features": self.feature_cols,
            },
            path,
        )
        return path
