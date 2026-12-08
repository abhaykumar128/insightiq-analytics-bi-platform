"""PyTorch LSTM Neural Network Forecaster with Early Stopping & Checkpointing."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.preprocessing import MinMaxScaler
from torch.utils.data import DataLoader, TensorDataset


class _LSTMNet(nn.Module):
    def __init__(self, input_size: int, hidden_size: int = 48, num_layers: int = 2, dropout: float = 0.2) -> None:
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(x)
        last_hidden = self.dropout(out[:, -1, :])
        return self.fc(last_hidden).squeeze(-1)


class LSTMForecaster:
    """Sequence-to-one PyTorch LSTM forecaster with MinMax scaling and early stopping."""

    def __init__(
        self,
        lookback: int = 21,
        hidden_size: int = 48,
        num_layers: int = 2,
        dropout: float = 0.2,
        lr: float = 1e-3,
        epochs: int = 35,
        patience: int = 6,
    ) -> None:
        self.lookback = lookback
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.dropout = dropout
        self.lr = lr
        self.epochs = epochs
        self.patience = patience

        self.scaler = MinMaxScaler(feature_range=(0.0, 1.0))
        self.model: Optional[_LSTMNet] = None
        self.train_losses: List[float] = []
        self.val_losses: List[float] = []

    def _build_sequences(self, scaled_vals: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        X, y = [], []
        for i in range(self.lookback, len(scaled_vals)):
            X.append(scaled_vals[i - self.lookback : i])
            y.append(scaled_vals[i, 0])
        return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32)

    def fit(
        self,
        train_series: np.ndarray,
        val_series: np.ndarray,
        checkpoint_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        torch.manual_seed(42)
        np.random.seed(42)

        train_2d = np.asarray(train_series, dtype=float).reshape(-1, 1)
        val_2d = np.asarray(val_series, dtype=float).reshape(-1, 1)

        # Fit scaler strictly on training split to avoid leakage
        scaled_train = self.scaler.fit_transform(train_2d)
        # Prepend lookback tail from train for continuous validation windows
        val_with_context = np.vstack([train_2d[-self.lookback :], val_2d])
        scaled_val = self.scaler.transform(val_with_context)

        X_tr, y_tr = self._build_sequences(scaled_train)
        X_va, y_va = self._build_sequences(scaled_val)

        if len(X_tr) < 10 or len(X_va) < 1:
            raise ValueError("Insufficient sequence samples to train LSTM.")

        self.model = _LSTMNet(
            input_size=1,
            hidden_size=self.hidden_size,
            num_layers=self.num_layers,
            dropout=self.dropout,
        )
        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.lr)
        criterion = nn.MSELoss()

        loader = DataLoader(TensorDataset(torch.from_numpy(X_tr), torch.from_numpy(y_tr)), batch_size=16, shuffle=False)
        X_va_t = torch.from_numpy(X_va)
        y_va_t = torch.from_numpy(y_va)

        best_val_loss = float("inf")
        best_state = None
        wait = 0
        self.train_losses = []
        self.val_losses = []

        for _ in range(self.epochs):
            self.model.train()
            batch_losses = []
            for xb, yb in loader:
                optimizer.zero_grad()
                preds = self.model(xb)
                loss = criterion(preds, yb)
                loss.backward()
                optimizer.step()
                batch_losses.append(float(loss.item()))

            train_loss = float(np.mean(batch_losses))
            self.model.eval()
            with torch.no_grad():
                val_preds = self.model(X_va_t)
                val_loss = float(criterion(val_preds, y_va_t).item())

            self.train_losses.append(round(train_loss, 6))
            self.val_losses.append(round(val_loss, 6))

            if val_loss < best_val_loss - 1e-6:
                best_val_loss = val_loss
                best_state = {k: v.clone() for k, v in self.model.state_dict().items()}
                wait = 0
            else:
                wait += 1
                if wait >= self.patience:
                    break

        if best_state is not None:
            self.model.load_state_dict(best_state)

        if checkpoint_path is not None:
            self.save(checkpoint_path)

        return {
            "epochs_run": len(self.train_losses),
            "best_val_loss": round(best_val_loss, 6),
            "train_losses": self.train_losses,
            "val_losses": self.val_losses,
        }

    def predict_sequence(self, full_series_with_context: np.ndarray, horizon: int) -> np.ndarray:
        """Generates inverse-transformed predictions on the last `horizon` steps of `full_series_with_context`."""
        if self.model is None:
            raise RuntimeError("LSTMForecaster must be trained before predict_sequence().")
        self.model.eval()
        scaled = self.scaler.transform(np.asarray(full_series_with_context, dtype=float).reshape(-1, 1))
        X_seq, _ = self._build_sequences(scaled)
        X_eval = X_seq[-horizon:]
        with torch.no_grad():
            preds_scaled = self.model(torch.from_numpy(X_eval)).numpy().reshape(-1, 1)
        preds = self.scaler.inverse_transform(preds_scaled).flatten()
        return np.maximum(0.0, preds)

    def predict_recursive(self, last_date: pd.Timestamp, history_targets: List[float], horizon: int) -> List[Dict[str, Any]]:
        if self.model is None:
            raise RuntimeError("LSTMForecaster must be trained before predict_recursive().")
        self.model.eval()
        buf = list(history_targets[-self.lookback :])
        results: List[Dict[str, Any]] = []
        for step in range(1, horizon + 1):
            window = np.asarray(buf[-self.lookback :], dtype=float).reshape(-1, 1)
            scaled = self.scaler.transform(window).astype(np.float32)
            x_t = torch.from_numpy(scaled.reshape(1, self.lookback, 1))
            with torch.no_grad():
                pred_scaled = float(self.model(x_t).item())
            pred_val = float(self.scaler.inverse_transform([[pred_scaled]])[0, 0])
            pred_val = max(0.0, pred_val)
            buf.append(pred_val)
            results.append(
                {
                    "forecast_date": (last_date + pd.Timedelta(days=step)).date(),
                    "predicted_value": round(pred_val, 2),
                }
            )
        return results

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "state_dict": self.model.state_dict() if self.model else None,
                "scaler_min": self.scaler.min_,
                "scaler_scale": self.scaler.scale_,
                "scaler_data_min": self.scaler.data_min_,
                "scaler_data_max": self.scaler.data_max_,
                "lookback": self.lookback,
                "hidden_size": self.hidden_size,
                "num_layers": self.num_layers,
                "dropout": self.dropout,
            },
            path,
        )
        return path

    @classmethod
    def load(cls, path: Path) -> "LSTMForecaster":
        ckpt = torch.load(path, weights_only=False)
        inst = cls(
            lookback=ckpt["lookback"],
            hidden_size=ckpt["hidden_size"],
            num_layers=ckpt["num_layers"],
            dropout=ckpt["dropout"],
        )
        inst.scaler.min_ = ckpt["scaler_min"]
        inst.scaler.scale_ = ckpt["scaler_scale"]
        inst.scaler.data_min_ = ckpt["scaler_data_min"]
        inst.scaler.data_max_ = ckpt["scaler_data_max"]
        inst.model = _LSTMNet(1, inst.hidden_size, inst.num_layers, inst.dropout)
        if ckpt["state_dict"] is not None:
            inst.model.load_state_dict(ckpt["state_dict"])
        inst.model.eval()
        return inst
