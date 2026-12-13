"""Génération de séries de charge synthétiques pour un foyer."""

from __future__ import annotations

import numpy as np
import pandas as pd

STEPS_PER_DAY = 48  # pas de 30 minutes


def make_household_load(
    n_days: int = 120,
    start: str = "2025-01-01",
    seed: int = 42,
    dr_events_per_month: int = 4,
    dr_reduction: float = 0.3,
) -> pd.DataFrame:
    """Série de charge (kW) au pas de 30 min avec saisonnalités et événements DR.

    Retourne un DataFrame indexé par le temps avec les colonnes :
    - ``load`` : consommation en kW (>= 0)
    - ``dr`` : 1 pendant un événement d'effacement, 0 sinon
    """
    rng = np.random.default_rng(seed)
    n = n_days * STEPS_PER_DAY
    index = pd.date_range(start, periods=n, freq="30min")

    t = np.arange(n)
    hour = (t % STEPS_PER_DAY) / 2.0
    daily = 0.4 * np.exp(-((hour - 8) ** 2) / 4) + 0.8 * np.exp(-((hour - 19.5) ** 2) / 6)
    weekday = index.dayofweek.to_numpy()
    weekly = np.where(weekday >= 5, 1.15, 1.0)
    base = 0.3 + daily * weekly
    noise = rng.normal(0.0, 0.05, n)

    dr = np.zeros(n, dtype=int)
    n_events = max(0, int(round(n_days / 30 * dr_events_per_month)))
    if n_events:
        days = rng.choice(n_days, size=min(n_events, n_days), replace=False)
        for d in days:
            start_step = d * STEPS_PER_DAY + 36  # 18h00
            dr[start_step : start_step + 4] = 1  # 2 heures

    load = base * (1.0 - dr_reduction * dr) + noise
    load = np.clip(load, 0.0, None)
    return pd.DataFrame({"load": load, "dr": dr}, index=index)
