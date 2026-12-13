"""Découpage temporel train/val/test."""

from __future__ import annotations

import pandas as pd


def temporal_split(
    df: pd.DataFrame | pd.Series, val_frac: float = 0.15, test_frac: float = 0.15
) -> tuple:
    """Découpe en trois blocs contigus dans l'ordre chronologique : train < val < test."""
    if not 0 <= val_frac < 1 or not 0 < test_frac < 1 or val_frac + test_frac >= 1:
        raise ValueError("fractions invalides")
    if not df.index.is_monotonic_increasing:
        raise ValueError("l'index doit être trié chronologiquement")
    n = len(df)
    n_test = int(round(n * test_frac))
    n_val = int(round(n * val_frac))
    n_train = n - n_val - n_test
    return df.iloc[:n_train], df.iloc[n_train : n_train + n_val], df.iloc[n_train + n_val :]
