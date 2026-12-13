"""Modèles de prévision de référence.

Interface commune :
- ``fit(train)`` : apprend sur une série d'entraînement, renvoie ``self``
- ``predict(history, horizon)`` : prévoit ``horizon`` pas après la fin de ``history``
"""

from __future__ import annotations

import pandas as pd

from .data import STEPS_PER_DAY


def _future_index(history: pd.Series, horizon: int) -> pd.DatetimeIndex:
    freq = history.index.freq or pd.infer_freq(history.index)
    return pd.date_range(history.index[-1], periods=horizon + 1, freq=freq)[1:]


class SeasonalNaive:
    """Répète la valeur observée une saison plus tôt (défaut : J-1)."""

    def __init__(self, season: int = STEPS_PER_DAY):
        self.season = season

    def fit(self, train: pd.Series) -> SeasonalNaive:
        return self

    def predict(self, history: pd.Series, horizon: int) -> pd.Series:
        if len(history) < self.season:
            raise ValueError("historique plus court que la saison")
        last = history.to_numpy()[-self.season :]
        values = [last[i % self.season] for i in range(horizon)]
        return pd.Series(values, index=_future_index(history, horizon), name="forecast")


class Persistence(SeasonalNaive):
    """Persistance J-1 (alias explicite de SeasonalNaive journalier)."""

    def __init__(self):
        super().__init__(season=STEPS_PER_DAY)


class WeeklyNaive(SeasonalNaive):
    """Naïf saisonnier hebdomadaire (J-7)."""

    def __init__(self):
        super().__init__(season=7 * STEPS_PER_DAY)


MODELS = {
    "persistence_J-1": Persistence,
    "weekly_naive_J-7": WeeklyNaive,
}
