"""Tests du générateur hiérarchique (spec c1-socle, T1-CA1 à T1-CA9)."""

import time
from datetime import date

import numpy as np
import pandas as pd
import pytest

from toyforecast.hier_data import (
    ABSENCE_DAYS,
    ABSENCE_RATE,
    MODEL_FIELDS,
    MODEL_META_COLUMNS,
    PEAK_HOURS,
    PEAK_MULT,
    PEAK_RATE,
    USAGES,
    easter,
    make_hierarchy,
)

N_POSTES, N_BAT, N_DAYS = 12, 6, 730
N_BAS = N_POSTES * N_BAT * 4
TRAIN_END = pd.Timestamp("2026-10-01")  # train : 2025-05-01 -> 2026-09-30 inclus

H8_HOLIDAYS = [
    "2025-05-01", "2025-05-08", "2025-05-29", "2025-06-09", "2025-07-14", "2025-08-15",
    "2025-11-01", "2025-11-11", "2025-12-25",
    "2026-01-01", "2026-04-06", "2026-05-01", "2026-05-08", "2026-05-14", "2026-05-25",
    "2026-07-14", "2026-08-15", "2026-11-01", "2026-11-11", "2026-12-25",
    "2027-01-01", "2027-03-29",
]


@pytest.fixture(scope="module")
def hd():
    """Hiérarchie complète 12 x 6, 730 jours, seed 0, générée une seule fois."""
    return make_hierarchy(N_POSTES, N_BAT, "2025-05-01", N_DAYS, seed=0)


@pytest.fixture(scope="module")
def train(hd):
    return hd.index < TRAIN_END


def _rows(hd, usage):
    m = hd.meta
    return np.flatnonzero((m.level == "bas") & (m.usage == usage)).astype(int)


def _bat_rows(hd):
    return np.flatnonzero(hd.meta.level == "batiment")


def test_shape(hd):
    assert hd.values.shape == (35040, 372)
    assert hd.values.dtype == np.float64
    assert hd.S.shape == (372, N_BAS)
    assert len(hd.index) == 35040 and hd.index.freq is not None
    assert (hd.index[1] - hd.index[0]) == pd.Timedelta("30min")
    assert str(hd.index[0]) == "2025-05-01 00:00:00"
    np.testing.assert_array_equal(hd.S[-N_BAS:], np.eye(N_BAS))
    assert hd.temperature.shape == (35040, N_POSTES)
    m = hd.meta
    assert list(m.level.value_counts().reindex(["poste", "batiment", "bas"])) == [12, 72, 288]
    assert m.series_id.is_unique and len(m) == 372
    # colonnes exposées / non exposées documentées
    assert set(MODEL_FIELDS) == {"values", "index", "S"}
    assert set(MODEL_META_COLUMNS) <= set(m.columns)
    assert {"profile", "usage"}.isdisjoint(MODEL_META_COLUMNS)
    # ordre : postes, puis bâtiments, puis bas ; chaque niveau trié par parent
    assert list(m.level[:12]) == ["poste"] * 12
    par = m.parent[m.level == "bas"].tolist()
    assert par == sorted(par, key=m.series_id[m.level == "batiment"].tolist().index)
    assert list(m.usage[m.level == "bas"][:4]) == list(USAGES)


def test_sums(hd):
    bas = hd.values[:, -N_BAS:]
    err = np.abs(bas @ hd.S.T - hd.values).max()
    assert err <= 1e-9, err
    # relations parent-enfant directes via meta
    sid = {s: i for i, s in enumerate(hd.meta.series_id)}
    for level in ("bas", "batiment"):
        rows = np.flatnonzero(hd.meta.level == level)
        parent = hd.meta.parent.to_numpy()[rows]
        sums = np.zeros((hd.values.shape[0], len(hd.meta)))
        for r, p in zip(rows, parent, strict=True):
            sums[:, sid[p]] += hd.values[:, r]
        prow = np.flatnonzero(hd.meta.level == ("batiment" if level == "bas" else "poste"))
        assert np.abs(sums[:, prow] - hd.values[:, prow]).max() <= 1e-9


def test_nonneg(hd):
    assert np.isfinite(hd.values).all()
    assert (hd.values >= 0).all()
    resid = hd.values[:, _rows(hd, "residu")]
    assert (resid >= 0).all() and (resid > 0).all()
    assert np.isfinite(hd.temperature).all()


def test_reproducible(hd):
    again = make_hierarchy(N_POSTES, N_BAT, "2025-05-01", N_DAYS, seed=0)
    np.testing.assert_array_equal(again.values, hd.values)
    np.testing.assert_array_equal(again.temperature, hd.temperature)
    pd.testing.assert_frame_equal(again.events, hd.events)
    pd.testing.assert_frame_equal(again.meta, hd.meta)
    other = make_hierarchy(N_POSTES, N_BAT, "2025-05-01", N_DAYS, seed=1)
    assert not np.array_equal(other.values, hd.values)
    assert not np.array_equal(other.temperature, hd.temperature)
    # dimensions réduites (smoke hiérarchique) : même propriété
    a = make_hierarchy(2, 2, "2025-05-01", 30, seed=3)
    b = make_hierarchy(2, 2, "2025-05-01", 30, seed=3)
    c = make_hierarchy(2, 2, "2025-05-01", 30, seed=4)
    np.testing.assert_array_equal(a.values, b.values)
    assert not np.array_equal(a.values, c.values)
    assert a.values.shape == (30 * 48, 2 + 4 + 16)


def test_nondegenerate(hd, train):
    """H10 sur le train : corrélation des profils < 0,9 ; CV du rapport enfant/parent > 0,10."""
    v = hd.values[train]
    bat = _bat_rows(hd)
    heat, light = _rows(hd, "chauffage"), _rows(hd, "eclairage")
    corr = []
    for b in range(len(bat)):
        ph = v[:, heat[b]].reshape(-1, 48).mean(axis=0)
        pl = v[:, light[b]].reshape(-1, 48).mean(axis=0)
        ph, pl = ph / ph.mean(), pl / pl.mean()
        corr.append(np.corrcoef(ph, pl)[0, 1])
    corr = np.array(corr)
    frac_corr = (corr < 0.9).mean()
    print(f"H10 corr(profils chauffage, éclairage) < 0.9 : {frac_corr:.3f} (max {corr.max():.3f})")
    assert frac_corr >= 0.9

    bas = np.flatnonzero(hd.meta.level == "bas")
    parent_row = {s: i for i, s in enumerate(hd.meta.series_id)}
    daily = v.reshape(-1, 48, v.shape[1]).mean(axis=1)  # moyennes journalières [jours, N]
    par = np.array([parent_row[p] for p in hd.meta.parent.to_numpy()[bas]])
    ratio = daily[:, bas] / daily[:, par]
    cv = ratio.std(axis=0) / ratio.mean(axis=0)
    frac_cv = (cv > 0.10).mean()
    print(f"H10 CV(enfant/parent) > 0.10 : {frac_cv:.3f} (min {cv.min():.3f})")
    assert frac_cv >= 0.9


def test_holidays(hd):
    assert easter(2025) == date(2025, 4, 20)
    assert easter(2026) == date(2026, 4, 5)
    assert easter(2027) == date(2027, 3, 28)
    got = [d.strftime("%Y-%m-%d") for d in hd.holidays]
    assert got == H8_HOLIDAYS and len(got) == 22
    # un jour férié est traité comme un dimanche : tertiaire inoccupé (prises basses)
    ter = np.flatnonzero((hd.meta.level == "batiment") & (hd.meta.profile == "tertiaire"))
    plugs = _rows(hd, "prises")
    bat_idx = np.searchsorted(_bat_rows(hd), ter)
    p = hd.values[:, plugs[bat_idx]].sum(axis=1).reshape(-1, 48).mean(axis=1)
    days = hd.index[::48].normalize()
    hol = days.isin(hd.holidays) & (days.dayofweek < 5)
    ref = (~days.isin(hd.holidays)) & (days.dayofweek < 5)
    assert p[hol].mean() < 0.6 * p[ref].mean()


def test_usages(hd, train):
    """CA7 : thermosensibilité du chauffage ; éclairage de comportement thermique différent."""
    v, t = hd.values[train], hd.temperature[train]
    bat = _bat_rows(hd)
    poste = hd.meta.poste.to_numpy()[bat]
    heat, light = _rows(hd, "chauffage"), _rows(hd, "eclairage")
    c_heat, c_light_t, c_heat_t = [], [], []
    for b in range(len(bat)):
        x = t[:, poste[b]]
        c_heat.append(np.corrcoef(v[:, heat[b]], np.maximum(0.0, 15.0 - x))[0, 1])
        c_heat_t.append(np.corrcoef(v[:, heat[b]], x)[0, 1])
        c_light_t.append(np.corrcoef(v[:, light[b]], x)[0, 1])
    c_heat, c_light_t, c_heat_t = map(np.array, (c_heat, c_light_t, c_heat_t))
    frac = (c_heat > 0.5).mean()
    gap = np.abs(c_light_t - c_heat_t)
    print(f"CA7 corr(chauffage, max(0,15-T)) > 0.5 : {frac:.3f} (min {c_heat.min():.3f}, "
          f"médiane {np.median(c_heat):.3f})")
    print(f"CA7 corr(éclairage, T) médiane {np.median(c_light_t):.3f} ; corr(chauffage, T) médiane "
          f"{np.median(c_heat_t):.3f} ; écart minimal {gap.min():.3f}")
    assert frac >= 0.9
    # « différente » : écart de corrélation d'au moins 0,2 pour au moins 90 % des bâtiments
    assert (gap > 0.2).mean() >= 0.9


def test_events(hd):
    ev = hd.events
    assert set(ev.type) == {"absence", "pic"}
    years = 72 * N_DAYS / 365.25
    for kind, rate in (("absence", ABSENCE_RATE), ("pic", PEAK_RATE)):
        emp = (ev.type == kind).sum() / years
        print(f"CA8 taux empirique {kind} : {emp:.3f} /an/bâtiment (H9 : {rate})")
        assert 0.5 * rate <= emp <= 1.5 * rate
    ab, pk = ev[ev.type == "absence"], ev[ev.type == "pic"]
    full = ab[ab.end < hd.index[-1] + pd.Timedelta("30min")]
    days = (full.end - full.start) / pd.Timedelta("1D")
    assert days.between(ABSENCE_DAYS[0], ABSENCE_DAYS[1]).all()
    pk_full = pk[pk.end < hd.index[-1] + pd.Timedelta("30min")]
    hours = (pk_full.end - pk_full.start) / pd.Timedelta("1h")
    assert hours.between(PEAK_HOURS[0], PEAK_HOURS[1]).all()
    assert pk.multiplier.between(*PEAK_MULT).all() and ab.multiplier.isna().all()
    # effet visible : durant une absence, le bâtiment consomme moins qu'en moyenne
    sid = {s: i for i, s in enumerate(hd.meta.series_id)}
    long = full[full.start.dt.normalize() == full.start].head(20)
    assert len(long) > 0
    ratios = []
    for e in long.itertuples():
        sl = (hd.index >= e.start) & (hd.index < e.end)
        col = hd.values[:, sid[e.series_id]]
        ratios.append(col[sl].mean() / col.mean())
    assert np.median(ratios) < 0.9


def test_timing():
    t0 = time.perf_counter()
    make_hierarchy(N_POSTES, N_BAT, "2025-05-01", N_DAYS, seed=0)
    dt = time.perf_counter() - t0
    print(f"CA9 génération complète 12x6, 730 j : {dt:.2f} s")
    assert dt < 10.0
