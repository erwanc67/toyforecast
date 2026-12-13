import numpy as np
import pandas as pd
import pytest

from toyforecast.benchmark import rolling_day_ahead, run
from toyforecast.data import STEPS_PER_DAY, make_household_load
from toyforecast.metrics import mae, nmae, rmse
from toyforecast.models import Persistence, WeeklyNaive
from toyforecast.split import temporal_split


def test_data_reproducible_and_valid():
    a = make_household_load(n_days=20, seed=1)
    b = make_household_load(n_days=20, seed=1)
    pd.testing.assert_frame_equal(a, b)
    assert len(a) == 20 * STEPS_PER_DAY
    assert (a["load"] >= 0).all()
    assert set(a["dr"].unique()) <= {0, 1}


def test_split_is_temporal_and_contiguous():
    df = make_household_load(n_days=30)
    train, val, test = temporal_split(df)
    assert train.index.max() < val.index.min() < val.index.max() < test.index.min()
    assert len(train) + len(val) + len(test) == len(df)


def test_split_rejects_bad_fractions():
    df = make_household_load(n_days=10)
    with pytest.raises(ValueError):
        temporal_split(df, val_frac=0.6, test_frac=0.5)


def test_persistence_repeats_previous_day():
    s = make_household_load(n_days=10)["load"]
    pred = Persistence().predict(s, STEPS_PER_DAY)
    np.testing.assert_allclose(pred.to_numpy(), s.to_numpy()[-STEPS_PER_DAY:])
    assert pred.index[0] == s.index[-1] + pd.Timedelta("30min")


def test_weekly_naive_needs_a_week():
    s = make_household_load(n_days=3)["load"]
    with pytest.raises(ValueError):
        WeeklyNaive().predict(s, STEPS_PER_DAY)


def test_metrics_basic():
    idx = pd.date_range("2025-01-01", periods=4, freq="30min")
    t = pd.Series([1.0, 2.0, 3.0, 4.0], index=idx)
    p = pd.Series([1.0, 2.0, 3.0, 6.0], index=idx)
    assert mae(t, p) == pytest.approx(0.5)
    assert rmse(t, p) == pytest.approx(1.0)
    assert nmae(t, p) == pytest.approx(0.5 / 2.5)


def test_no_future_leakage():
    """Modifier le futur ne doit pas changer une prévision faite avant."""
    s = make_household_load(n_days=30)["load"]
    start = 20 * STEPS_PER_DAY
    p1 = rolling_day_ahead(Persistence(), s, start)
    s2 = s.copy()
    s2.iloc[start:] += 100.0
    p2 = rolling_day_ahead(Persistence(), s2, start)
    np.testing.assert_allclose(p1.iloc[:STEPS_PER_DAY], p2.iloc[:STEPS_PER_DAY])


def test_benchmark_runs():
    res = run(n_days=40)
    assert set(res.columns) == {"MAE", "RMSE", "nMAE"}
    assert len(res) >= 2
