"""Métriques d'erreur de prévision."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _aligned(y_true: pd.Series, y_pred: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    if not y_true.index.equals(y_pred.index):
        raise ValueError("y_true et y_pred doivent avoir le même index")
    return y_true.to_numpy(dtype=float), y_pred.to_numpy(dtype=float)


def mae(y_true: pd.Series, y_pred: pd.Series) -> float:
    t, p = _aligned(y_true, y_pred)
    return float(np.mean(np.abs(t - p)))


def rmse(y_true: pd.Series, y_pred: pd.Series) -> float:
    t, p = _aligned(y_true, y_pred)
    return float(np.sqrt(np.mean((t - p) ** 2)))


def nmae(y_true: pd.Series, y_pred: pd.Series) -> float:
    """MAE normalisée par la moyenne de la vérité terrain."""
    t, _ = _aligned(y_true, y_pred)
    denom = float(np.mean(np.abs(t)))
    if denom == 0:
        raise ValueError("moyenne nulle, nMAE indéfinie")
    return mae(y_true, y_pred) / denom


METRICS = {"MAE": mae, "RMSE": rmse, "nMAE": nmae}
