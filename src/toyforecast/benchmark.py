"""Benchmark : prévision J+1 glissante sur le split test, mêmes instants pour tous les modèles."""

from __future__ import annotations

import pandas as pd

from .data import STEPS_PER_DAY, make_household_load
from .metrics import METRICS
from .models import MODELS
from .split import temporal_split


def rolling_day_ahead(model, series: pd.Series, test_start: int) -> pd.Series:
    """Prévoit chaque jour du test à partir des seules données antérieures."""
    preds = []
    for start in range(test_start, len(series) - STEPS_PER_DAY + 1, STEPS_PER_DAY):
        history = series.iloc[:start]
        preds.append(model.predict(history, STEPS_PER_DAY))
    return pd.concat(preds)


def run(
    seed: int = 42,
    n_days: int = 120,
    models: list[str] | None = None,
    val_frac: float = 0.15,
    test_frac: float = 0.15,
) -> pd.DataFrame:
    """Évalue les modèles demandés (tous par défaut) sur le split test d'une série synthétique."""
    unknown = set(models or []) - set(MODELS)
    if unknown:
        raise ValueError(f"modèles inconnus : {sorted(unknown)}")
    df = make_household_load(n_days=n_days, seed=seed)
    series = df["load"]
    train, val, _ = temporal_split(series, val_frac=val_frac, test_frac=test_frac)
    test_start = len(train) + len(val)

    rows = []
    for name in models or list(MODELS):
        cls = MODELS[name]
        model = cls().fit(pd.concat([train, val]))
        pred = rolling_day_ahead(model, series, test_start)
        truth = series.loc[pred.index]
        rows.append({"model": name, **{m: f(truth, pred) for m, f in METRICS.items()}})
    return pd.DataFrame(rows).set_index("model").round(4)


if __name__ == "__main__":
    print(run())
