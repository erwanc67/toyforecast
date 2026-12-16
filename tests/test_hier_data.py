"""Tests du générateur hiérarchique (spec c1-socle, T1-CA1 à T1-CA13, générateur v2).

Les valeurs attendues des tests de propriétés sont **écrites en dur** d'après la spec (constantes
``SPEC_*`` ci-dessous), et non importées du module : ainsi, modifier une constante du générateur
fait échouer le test correspondant (T1-CA10). Les tolérances sont justifiées en commentaire, avec la
valeur observée à la seed 0.
"""

import re
import time
from dataclasses import fields
from datetime import date

import numpy as np
import pandas as pd
import pytest
from helpers_h10 import (
    H10_CV_SHARE_MIN,
    H10_SEASONS,
    H10_SHARE_MAX,
    TRAIN_END,
    building_rows,
    col_corr,
    h10_measures,
    usage_rows,
)

from toyforecast.hier_data import (
    MODEL_META_COLUMNS,
    USAGES,
    _ar1,
    _draw_events,
    _event_masks,
    _generate,
    _resolve_peaks,
    easter,
    make_hierarchy,
)

N_POSTES, N_BAT, N_DAYS = 12, 6, 730
N_BAS = N_POSTES * N_BAT * 4
D_TR = 518  # jours du train : 2025-05-01 -> 2026-09-30
NTR = D_TR * 48  # pas du train

H8_HOLIDAYS = [
    "2025-05-01", "2025-05-08", "2025-05-29", "2025-06-09", "2025-07-14", "2025-08-15",
    "2025-11-01", "2025-11-11", "2025-12-25",
    "2026-01-01", "2026-04-06", "2026-05-01", "2026-05-08", "2026-05-14", "2026-05-25",
    "2026-07-14", "2026-08-15", "2026-11-01", "2026-11-11", "2026-12-25",
    "2027-01-01", "2027-03-29",
]

# Valeurs de la spec, écrites en dur (H3, H5, H6, H7bis, H10).
SPEC_HEAT_UNOCC = 0.6
SPEC_WEEKEND_RES = 1.15
SPEC_WEEKEND_TER = 0.3
SPEC_PLUG_BASE = {"residentiel": 0.3, "tertiaire": 0.45}  # H3ter
SPEC_LIGHT_FLOOR = {"residentiel": 0.10, "tertiaire": 0.15}  # H3ter
# H4 révisé : moyennes des parts (chauffage, éclairage, prises) par profil
SPEC_SHARE_MEAN = {"residentiel": (0.45, 0.13, 0.42), "tertiaire": (0.35, 0.19, 0.46)}
SPEC_NOISE_DAY_SD, SPEC_NOISE_STEP_SD = 0.15, 0.10
SPEC_RESID_PHI, SPEC_RESID_SD = 0.7, 0.3
# H9 : taux par an et par bâtiment, durées (jours / heures), multiplicateur des pics
SPEC_ABSENCE_RATE, SPEC_PEAK_RATE = 2.0, 6.0
SPEC_ABSENCE_DAYS, SPEC_PEAK_HOURS, SPEC_PEAK_MULT = (1, 5), (2, 8), (1.3, 2.0)


# ---------------------------------------------------------------------------------------------
# Fixtures (modules) : chaque génération complète coûte environ 1 s.
# ---------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def timed():
    t0 = time.perf_counter()
    hd = make_hierarchy(N_POSTES, N_BAT, "2025-05-01", N_DAYS, seed=0)
    return hd, time.perf_counter() - t0


@pytest.fixture(scope="module")
def hd(timed):
    return timed[0]


@pytest.fixture(scope="module")
def hd1():
    return make_hierarchy(N_POSTES, N_BAT, "2025-05-01", N_DAYS, seed=1)


@pytest.fixture(scope="module")
def clean():
    """Même tirage que ``hd`` (seed 0), sans les deux bruits de H7bis."""
    return _generate(N_POSTES, N_BAT, "2025-05-01", N_DAYS, 0, noise=False)


@pytest.fixture(scope="module")
def big():
    """480 bâtiments sur 7 jours : les tirages par bâtiment (parts, échelles) ne dépendent pas de
    la durée : sert aux tests de moyennes et de dispersion de H4."""
    return make_hierarchy(24, 20, "2025-05-01", 7, seed=3)


@pytest.fixture(scope="module")
def temps():
    """Température (1 poste) de 10 seeds, 730 jours : réduit l'erreur d'échantillonnage du AR(1)
    commun (un seul tirage de 730 jours donne sd(moyenne) ~ 0,5 °C)."""
    return [make_hierarchy(1, 1, "2025-05-01", N_DAYS, seed=s).temperature[:, 0]
            for s in range(100, 110)]


_rows = usage_rows
_bat_rows = building_rows
_cols = col_corr


def _days(hd):
    return hd.index[::48]


# ---------------------------------------------------------------------------------------------
# CA1 à CA4
# ---------------------------------------------------------------------------------------------
SMALL = [(1, 1, 7, "2024-02-20"), (2, 3, 30, "2024-02-20"), (1, 5, 10, "2024-02-20")]


def test_shape(hd):
    assert hd.values.shape == (35040, 372)
    assert hd.values.dtype == np.float64
    assert hd.S.shape == (372, N_BAS)
    assert len(hd.index) == 35040 and (hd.index[1] - hd.index[0]) == pd.Timedelta("30min")
    assert str(hd.index[0]) == "2025-05-01 00:00:00"
    np.testing.assert_array_equal(hd.S[-N_BAS:], np.eye(N_BAS))
    assert hd.temperature.shape == (35040, N_POSTES)
    m = hd.meta
    assert list(m.level.value_counts().reindex(["poste", "batiment", "bas"])) == [12, 72, 288]
    assert m.series_id.is_unique and len(m) == 372
    assert list(m.level[:12]) == ["poste"] * 12
    par = m.parent[m.level == "bas"].tolist()
    assert par == sorted(par, key=m.series_id[m.level == "batiment"].tolist().index)
    # chaque bâtiment a exactement les 4 usages (dans un ordre permuté, voir test_usage_order)
    usage = m.usage[m.level == "bas"].to_numpy().reshape(-1, 4)
    assert all(sorted(row) == sorted(USAGES) for row in usage)


@pytest.mark.parametrize(("p", "nb", "d", "start"), SMALL)
def test_shape_small(p, nb, d, start):
    h = make_hierarchy(p, nb, start, d, seed=2)
    n_bas = p * nb * 4
    assert h.values.shape == (d * 48, p + p * nb + n_bas)
    assert h.S.shape == (p + p * nb + n_bas, n_bas)
    np.testing.assert_array_equal(h.S[-n_bas:], np.eye(n_bas))
    assert h.temperature.shape == (d * 48, p)
    assert len(h.index) == d * 48 and str(h.index[0]) == f"{start} 00:00:00"
    assert h.index[-1] == pd.Timestamp(start) + pd.Timedelta(minutes=30 * (d * 48 - 1))
    assert list(h.meta.level.value_counts().reindex(["poste", "batiment", "bas"])) == [
        p, p * nb, n_bas]


def test_sums(hd):
    bas = hd.values[:, -N_BAS:]
    assert np.abs(bas @ hd.S.T - hd.values).max() <= 1e-9
    sid = {s: i for i, s in enumerate(hd.meta.series_id)}
    for level, parent_level in (("bas", "batiment"), ("batiment", "poste")):
        rows = np.flatnonzero(hd.meta.level == level)
        sums = np.zeros_like(hd.values)
        for r, p in zip(rows, hd.meta.parent.to_numpy()[rows], strict=True):
            sums[:, sid[p]] += hd.values[:, r]
        prow = np.flatnonzero(hd.meta.level == parent_level)
        assert np.abs(sums[:, prow] - hd.values[:, prow]).max() <= 1e-9


@pytest.mark.parametrize(("p", "nb", "d", "start"), SMALL)
def test_sums_small(p, nb, d, start):
    h = make_hierarchy(p, nb, start, d, seed=2)
    n_bas = p * nb * 4
    assert np.abs(h.values[:, -n_bas:] @ h.S.T - h.values).max() <= 1e-9


def test_nonneg(hd):
    assert np.isfinite(hd.values).all() and (hd.values >= 0).all()
    assert (hd.values[:, _rows(hd, "residu")] > 0).all()
    assert np.isfinite(hd.temperature).all()


@pytest.mark.parametrize(("p", "nb", "d", "start"), [*SMALL, (1, 1, 7, "2025-05-03"),
                                                     (3, 4, 7, "2025-05-05"),
                                                     (2, 2, 9, "2026-05-01")])
def test_nonneg_small(p, nb, d, start):
    """Pas de NaN sur les périodes courtes (7 jours) et les week-ends (période du samedi)."""
    h = make_hierarchy(p, nb, start, d, seed=7)
    assert np.isfinite(h.values).all() and (h.values >= 0).all()
    assert (h.values[:, h.meta.usage == "residu"] > 0).all()


def test_reproducible(hd, hd1):
    again = make_hierarchy(N_POSTES, N_BAT, "2025-05-01", N_DAYS, seed=0)
    np.testing.assert_array_equal(again.values, hd.values)
    np.testing.assert_array_equal(again.temperature, hd.temperature)
    pd.testing.assert_frame_equal(again.events, hd.events)
    pd.testing.assert_frame_equal(again.meta, hd.meta)
    assert not np.array_equal(hd1.values, hd.values)
    assert not np.array_equal(hd1.temperature, hd.temperature)
    a = make_hierarchy(2, 2, "2025-05-01", 30, seed=3)
    b = make_hierarchy(2, 2, "2025-05-01", 30, seed=3)
    c = make_hierarchy(2, 2, "2025-05-01", 30, seed=4)
    np.testing.assert_array_equal(a.values, b.values)
    assert not np.array_equal(a.values, c.values)


def test_reproducible_prefix(hd):
    """make_hierarchy(n_days=k) est exactement le préfixe de n_days=730 (k >= 365)."""
    for k in (365, 400):
        pre = make_hierarchy(N_POSTES, N_BAT, "2025-05-01", k, seed=0)
        np.testing.assert_array_equal(pre.values, hd.values[: k * 48])
        np.testing.assert_array_equal(pre.temperature, hd.temperature[: k * 48])
        cut = hd.events[hd.events.start_step < k * 48].reset_index(drop=True)
        got = pre.events.reset_index(drop=True)
        key = ["series_id", "type", "start_step"]
        pd.testing.assert_frame_equal(got[key], cut[key])
        # les événements non tronqués par la fin sont identiques
        whole = cut.end_step <= k * 48
        pd.testing.assert_frame_equal(got[whole], cut[whole])


# ---------------------------------------------------------------------------------------------
# CA5 : H10 (a), (b), (c) sur les seeds 0 et 1 ; (d) rapporté
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", [0, 1])
def test_nondegenerate(seed, hd, hd1, record_property):
    h = (hd, hd1)[seed]
    out = h10_measures(h)
    for key, val in out.items():
        record_property(f"H10 seed{seed} {'/'.join(key)}", f"{val:.3f}")
    bad = []
    for key, val in out.items():
        kind = key[1]
        if kind == "a" and val > H10_SHARE_MAX:  # (a) révisé : paires de frères, sans exemption
            bad.append(f"(a) {key}: {val:.3f} > {H10_SHARE_MAX}")
        # part d'éclairage (attendu 10 à 20 %) : affichée seulement, ce n'est pas un critère
    for season in H10_SEASONS:  # (c) : au moins 90 % des séries du bas, tous usages confondus
        share = np.mean([out[(season, "cv", u)] for u in USAGES])
        record_property(f"H10 seed{seed} {season} cv_tous_usages", f"{share:.3f}")
        if share < H10_CV_SHARE_MIN:
            bad.append(f"(c) {season}: {share:.3f} < {H10_CV_SHARE_MIN}")
    assert not bad, "H10 non satisfait :\n" + "\n".join(bad)


# ---------------------------------------------------------------------------------------------
# CA6
# ---------------------------------------------------------------------------------------------
def test_holidays(hd):
    assert easter(2025) == date(2025, 4, 20)
    assert easter(2026) == date(2026, 4, 5)
    assert easter(2027) == date(2027, 3, 28)
    assert easter(2024) == date(2024, 3, 31)
    got = [d.strftime("%Y-%m-%d") for d in hd.holidays]
    assert got == H8_HOLIDAYS and len(got) == 22


# ---------------------------------------------------------------------------------------------
# CA7
# ---------------------------------------------------------------------------------------------
def test_usages(hd, record_property):
    tr = hd.index < TRAIN_END
    v, t = hd.values[tr], hd.temperature[tr]
    pr = hd.params["batiment"]
    bat = _bat_rows(hd)
    poste = hd.meta.poste.to_numpy()[bat]
    drive = np.maximum(0.0, pr.threshold.to_numpy() - hd.params["t_filtree"][tr])
    c_heat = _cols(v[:, _rows(hd, "chauffage")], drive)
    t_b = t[:, poste]
    c_heat_t = _cols(v[:, _rows(hd, "chauffage")], t_b)
    c_light_t = _cols(v[:, _rows(hd, "eclairage")], t_b)
    gap = np.abs(c_light_t - c_heat_t)
    f1, f2 = float((c_heat > 0.5).mean()), float((gap > 0.2).mean())
    record_property("CA7 part corr(chauffage, seuil-T filtrée) > 0.5", f"{f1:.3f}")
    record_property("CA7 min / médiane de cette corrélation", f"{c_heat.min():.3f} / "
                    f"{np.median(c_heat):.3f}")
    record_property("CA7 part |corr(éclairage,T) - corr(chauffage,T)| > 0.2", f"{f2:.3f}")
    record_property("CA7 médianes corr(éclairage,T) / corr(chauffage,T)",
                    f"{np.median(c_light_t):.3f} / {np.median(c_heat_t):.3f}")
    assert f1 >= 0.9
    assert f2 >= 0.9


# ---------------------------------------------------------------------------------------------
# CA8
# ---------------------------------------------------------------------------------------------
def test_events(hd, record_property):
    # Les événements sont un processus du générateur tiré sur les 730 jours : ce test porte sur le
    # tirage, pas sur une mesure motivant H3ter ou H10 ; il lit donc toute la période.
    ev = hd.events
    years = N_DAYS / 365.25
    for kind, rate in (("absence", SPEC_ABSENCE_RATE), ("pic", SPEC_PEAK_RATE)):
        expected = rate * 72 * years
        n = int((ev.type == kind).sum())
        record_property(f"CA8 {kind} : observé / attendu", f"{n} / {expected:.1f}")
        assert abs(n - expected) <= 4 * np.sqrt(expected)  # ±4 écarts-types de Poisson
    ab, pk = ev[ev.type == "absence"], ev[ev.type == "pic"]
    end = len(hd.index)
    assert (ab.duration_steps <= SPEC_ABSENCE_DAYS[1] * 48).all()
    assert (pk.duration_steps <= SPEC_PEAK_HOURS[1] * 2).all()
    full = ab[ab.end_step < end]
    assert full.duration_steps.between(SPEC_ABSENCE_DAYS[0] * 48, SPEC_ABSENCE_DAYS[1] * 48).all()
    assert pk.multiplier.between(*SPEC_PEAK_MULT).all() and ab.multiplier.isna().all()
    # aucun pic pendant une absence du même bâtiment
    for _, p in pk.iterrows():
        mine = ab[ab.series_id == p.series_id]
        assert not ((mine.start_step < p.end_step) & (mine.end_step > p.start_step)).any()
    # le journal est cohérent avec ses dates
    assert ((ev.end - ev.start) / pd.Timedelta("30min") == ev.duration_steps).all()


def test_events_pooled(record_property):
    """H9 sur 10 seeds (tirage seul, 72 bâtiments, 730 jours) : taux, bornes et durées moyennes.
    Pooling : taux d'absence 2,0/an -> 2878 attendus (sd 54) ; une variation de 20 % (575) est
    détectée. Pics : 8634 tirés, dont ~1,6 % supprimés car commençant pendant une absence ;
    résolution ~ 4 %."""
    n_steps = N_DAYS * 48
    ev = pd.concat([_draw_events(np.random.SeedSequence(sd), N_DAYS, 72).assign(seed=sd)
                    for sd in range(10)], ignore_index=True)
    years = 10 * 72 * N_DAYS / 365.25
    n_ab, n_pk = int((ev.type == "absence").sum()), int((ev.type == "pic").sum())
    e_ab, e_pk = SPEC_ABSENCE_RATE * years, SPEC_PEAK_RATE * years
    record_property("H9 10 seeds : absences observées / attendues", f"{n_ab} / {e_ab:.0f}")
    record_property("H9 10 seeds : pics observés / attendus (avant suppression)",
                    f"{n_pk} / {e_pk:.0f}")
    assert abs(n_ab - e_ab) <= 4 * np.sqrt(e_ab)
    assert e_pk * (1 - 0.0164) - 4 * np.sqrt(e_pk) <= n_pk <= e_pk + 4 * np.sqrt(e_pk)
    ab = ev[(ev.type == "absence") & (ev.end_step < n_steps)]  # non tronquées par la fin
    starts = ev[ev.type == "absence"].groupby(["seed", "bat"]).start_step.apply(set)
    cut_pk = [(e.end_step in starts.get((e.seed, e.bat), ())) for e in ev.itertuples()]
    pk = ev[(ev.type == "pic") & (ev.end_step < n_steps) & ~np.array(cut_pk)]
    record_property("H9 absences non tronquées : min / max / moyenne (pas)",
                    f"{ab.duration_steps.min()} / {ab.duration_steps.max()} / "
                    f"{ab.duration_steps.mean():.1f}")
    record_property("H9 pics non tronqués : min / max / moyenne (pas)",
                    f"{pk.duration_steps.min()} / {pk.duration_steps.max()} / "
                    f"{pk.duration_steps.mean():.2f}")
    assert ab.duration_steps.min() == 48 and ab.duration_steps.max() == 240  # 1 et 5 jours
    assert pk.duration_steps.min() == 4 and pk.duration_steps.max() == 16  # 2 h et 8 h
    assert abs(ab.duration_steps.mean() - 144.0) < 6.0  # sd 68 pas, n ~ 2800 : sd moyenne 1,3
    assert abs(pk.duration_steps.mean() - 10.0) < 0.25  # sd 4 pas, n ~ 8000 : sd moyenne 0,05
    mult = ev.multiplier.dropna()
    assert mult.min() >= 1.3 and mult.max() <= 2.0 and abs(mult.mean() - 1.65) < 0.01


def test_event_masks_overlapping_peaks():
    """Deux pics qui se chevauchent : le plus grand multiplicateur s'applique, quel que soit l'ordre
    d'écriture ; une absence masque ses pas."""
    cols = ["bat", "type", "start_step", "end_step", "multiplier"]
    rows = [(0, "pic", 10, 30, 1.5), (0, "pic", 20, 40, 1.3), (1, "absence", 5, 8, np.nan)]
    for order in (rows, rows[::-1]):
        absent, peak = _event_masks(pd.DataFrame(order, columns=cols), 50, 2)
        assert peak[15, 0] == 1.5 and peak[25, 0] == 1.5 and peak[35, 0] == 1.3
        assert peak[5, 0] == 1.0 and peak[45, 0] == 1.0 and (peak[:, 1] == 1.0).all()
        assert absent[5:8, 1].all() and absent.sum() == 3


def test_ar1_stationary_start():
    """_ar1 : l'état initial est stationnaire (variance sd², sur 20 000 tirages indépendants :
    erreur relative ~ 1 %), et l'autocorrélation lag 1 vaut phi."""
    rng = np.random.default_rng(0)
    x = _ar1(rng, 3, np.full(20000, 0.9), 2.0)
    assert abs(x[0].var() - 4.0) < 0.12 and abs(x[2].var() - 4.0) < 0.12
    assert abs(np.corrcoef(x[1], x[2])[0, 1] - 0.9) < 0.02


def test_thermal_filter_recomputed(hd):
    """t_filtree = filtre exponentiel de T_b : y_t = a y_{t-1} + (1 - a) x_t, a = exp(-0,5/tau)."""
    pr, tb = hd.params["batiment"], hd.params["t_bat"]
    a = np.exp(-0.5 / pr.tau_h.to_numpy())  # 0,5 h = un pas, écrit en dur
    y = np.empty_like(tb)
    y[0] = tb[0]
    for t in range(1, len(tb)):
        y[t] = a * y[t - 1] + (1.0 - a) * tb[t]
    np.testing.assert_allclose(hd.params["t_filtree"], y, rtol=1e-10, atol=1e-10)


def test_events_truncated_duration():
    """duration_steps = end_step - start_step. Valeurs attendues écrites en dur (SeedSequence(5),
    10 jours, 300 bâtiments) : une absence qui commence au pas 471 sur 480 dure 9 pas, une autre
    commençant au pas 474 dure 6 pas."""
    n_steps = 10 * 48
    ev = _draw_events(np.random.SeedSequence(5), 10, 300)
    assert (ev.duration_steps == ev.end_step - ev.start_step).all()
    assert (ev.end_step <= n_steps).all() and (ev.duration_steps >= 1).all()
    row = ev[(ev.type == "absence") & (ev.bat == 112) & (ev.start_step == 471)]
    assert len(row) == 1 and int(row.duration_steps.iloc[0]) == 9
    assert int(row.end_step.iloc[0]) == 480
    row = ev[(ev.type == "absence") & (ev.bat == 225) & (ev.start_step == 474)]
    assert len(row) == 1 and int(row.duration_steps.iloc[0]) == 6
    nominal = {"absence": SPEC_ABSENCE_DAYS[1] * 48, "pic": SPEC_PEAK_HOURS[1] * 2}
    assert (ev.duration_steps <= ev.type.map(nominal)).all()


# ---------------------------------------------------------------------------------------------
# CA9
# ---------------------------------------------------------------------------------------------
def test_timing(timed, record_property):
    """Garde-fou large (T1-CA9) : la durée dépend de la machine ; la spec fixe < 10 s, la mesure
    typique est ~ 1 s."""
    dt = timed[1]
    record_property("CA9 génération complète 12x6, 730 j (s)", f"{dt:.2f}")
    assert dt < 10.0


# ---------------------------------------------------------------------------------------------
# CA10 : tests de propriétés statistiques (sensibles aux constantes)
# ---------------------------------------------------------------------------------------------
def _calendar(c):
    """Masques de jours du train (D_TR jours) : semaine ouvrée, week-end, férié en semaine."""
    d = _days(c)[:D_TR]
    hol = d.isin(c.holidays)
    wk = d.dayofweek.to_numpy()
    return {"weekday": (wk < 5) & ~hol, "weekend": (wk >= 5) & ~hol, "holiday_wd": hol & (wk < 5)}


def _plug_excess_ratio(c, profile, days_num, days_den):
    """Rapport, par bâtiment, de la médiane de l'excès journalier des prises au-dessus de la base
    (valeurs avant bruit, train). Le facteur d'échelle K_b est lu sur le minimum de la série, égal à
    K_b x base (nuit ou absence) ; l'excès journalier vaut moyenne(v)/K_b - base. Médiane
    robuste aux pics et aux absences. La base est celle de la spec, écrite en dur."""
    pr = c.params["batiment"]
    sel = np.flatnonzero((pr.profile == profile).to_numpy())
    v = c.values[:NTR, _rows(c, "prises")[sel]]
    base = SPEC_PLUG_BASE[profile]
    k = v.min(axis=0) / base
    exc = v.reshape(-1, 48, len(sel)).mean(axis=1) / k - base
    return np.median(exc[days_num], axis=0) / np.median(exc[days_den], axis=0)


def test_properties_noise(hd, clean, record_property):
    """H7bis : le bruit est multiplicatif, d'espérance 1 ; log-écart-type = sqrt(0,15² + 0,10²).
    Même ``params`` et ``events`` avec ou sans bruit. Mesures sur le train."""
    pd.testing.assert_frame_equal(hd.events, clean.events)
    pd.testing.assert_frame_equal(hd.params["batiment"], clean.params["batiment"])
    np.testing.assert_array_equal(hd.params["t_bat"], clean.params["t_bat"])
    np.testing.assert_array_equal(hd.temperature, clean.temperature)
    # tous les usages : depuis H3ter, l'éclairage est au moins à son plancher, donc strictement > 0
    rows = np.concatenate([_rows(hd, u) for u in USAGES])
    ratio = hd.values[:NTR, rows] / clean.values[:NTR, rows]
    logr = np.log(ratio)
    sd_expected = np.hypot(SPEC_NOISE_DAY_SD, SPEC_NOISE_STEP_SD)
    mean, sd = float(ratio.mean()), float(logr.std())
    record_property("H7bis moyenne du rapport bruité/non bruité", f"{mean:.4f}")
    record_property("H7bis écart-type du log (attendu 0.1803)", f"{sd:.4f}")
    # tolérance 0,005 sur la moyenne, 0,006 sur l'écart-type (observé seed 0 : voir mesures)
    assert abs(mean - 1.0) < 0.005
    assert abs(sd - sd_expected) < 0.006
    # composante journalière : écart-type des moyennes journalières, autocorrélation lag 1
    dm = logr.reshape(-1, 48, logr.shape[1]).mean(axis=1)
    dm = dm - dm.mean(axis=0)
    ac_day = float((dm[1:] * dm[:-1]).sum() / (dm * dm).sum())
    sd_day = float(dm.std())
    record_property("H7bis autocorr lag 1 des moyennes journalières du log", f"{ac_day:.3f}")
    record_property("H7bis écart-type des moyennes journalières du log", f"{sd_day:.3f}")
    # attendu par simulation (AR(1) 0,8 / sd 0,15 + moyenne journalière de l'AR(1) 0,9 / sd 0,10) :
    # 0,706 et 0,157
    assert abs(ac_day - 0.706) < 0.03
    assert abs(sd_day - 0.157) < 0.008
    # composante au pas de 30 min : autocorrélation lag 1 des écarts intra-journaliers
    dev = logr.reshape(-1, 48, logr.shape[1])
    dev = dev - dev.mean(axis=1, keepdims=True)
    ac_step = float((dev[:, 1:] * dev[:, :-1]).sum() / (dev * dev).sum())
    record_property("H7bis autocorr lag 1 intra-journalière", f"{ac_step:.3f}")
    # attendu par simulation d'un AR(1) 0,9 dont on retire la moyenne de chaque jour : 0,830
    assert abs(ac_step - 0.83) < 0.02


def test_properties_resid(clean, record_property):
    """H5 : AR(1) journalier lognormal phi = 0,7, sd 0,3 ; interpolé (pas de marche à minuit).
    Mesures sur le train."""
    v = clean.values[:NTR, _rows(clean, "residu")]
    mid = 0.5 * (v[23::48] + v[24::48])  # milieu de journée = valeur du facteur du jour
    x = np.log(mid)
    x = x - x.mean(axis=0)
    phi = float((x[1:] * x[:-1]).sum() / (x * x).sum())
    sd = float(np.log(mid).std(axis=0).mean())
    record_property("H5 phi du résidu (attendu 0.7)", f"{phi:.3f}")
    record_property("H5 écart-type log du résidu (attendu 0.3)", f"{sd:.3f}")
    assert abs(phi - SPEC_RESID_PHI) < 0.03  # biais d'estimation de l'ordre de -0,006
    assert abs(sd - SPEC_RESID_SD) < 0.015
    # interpolation : la variation au passage de minuit est du même ordre que partout ailleurs
    dl = np.abs(np.diff(np.log(v), axis=0))
    midnight = dl[47::48].mean()
    other = np.delete(dl, np.arange(47, len(dl), 48), axis=0).mean()
    record_property("H5 |Δlog| à minuit / ailleurs", f"{midnight / other:.3f}")
    assert 0.5 < midnight / other < 2.0
    # la moyenne du résidu sur la première année vaut r_res x échelle (avant bruit)
    pr = clean.params["batiment"]
    first = v[: 365 * 48].mean(axis=0)
    np.testing.assert_allclose(first, (pr.r_res * pr.scale).to_numpy(), rtol=1e-10)


def _annual_fit(daily, days):
    """Ajuste moyenne + harmonique annuelle sur des moyennes journalières ; renvoie (coefficients,
    résidu). Jour de l'année 0-indexé, milieu de journée."""
    w = 2 * np.pi / 365.25
    doy = days.dayofyear.to_numpy() - 1 + 0.5
    X = np.c_[np.ones(len(doy)), np.cos(w * doy), np.sin(w * doy)]
    c = np.linalg.lstsq(X, daily, rcond=None)[0]
    return c, daily - X @ c


def test_properties_temperature(hd, temps, record_property):
    """H6 : sinusoïde annuelle (min mi-janvier, moyenne 12 °C, amplitude 8 °C), cycle journalier
    (min à 5 h, amplitude 4 °C), AR(1) commun (sd 3, phi 0,998) et local (sd 1) ; H6bis : sd de
    T_b - T_poste = 0,5. Propriétés du générateur de température, sans lien avec H3ter/H10 : les
    730 jours sont lus (deux cycles annuels pour l'ajustement), aucune décision n'en dépend."""
    w = 2 * np.pi / 365.25
    days = _days(hd)
    # 10 seeds (1 poste) : le AR(1) commun (sd 3, mémoire 10 j) donne sd(moyenne) ~ 0,5 °C sur 730 j
    # et ~ 0,62 °C sur chaque coefficient annuel pour UNE seed ; moyennées sur 10 seeds : 0,16 et
    # 0,20 °C. Tolérances ~ 3 sd : 0,5 °C (moyenne), 0,7 °C (amplitude), phase : sd ~ 0,20/8 rad
    # = 1,5 jour, tolérance 7 jours.
    fits = [_annual_fit(t.reshape(-1, 48).mean(axis=1), days) for t in temps]
    m0, mc, ms = np.mean([f[0] for f in fits], axis=0)
    amp = float(np.hypot(mc, ms))
    day_min = float(((np.arctan2(ms, mc) / w) + 365.25 / 2) % 365.25)
    record_property("H6 sur 10 seeds : moyenne (12) / amplitude (8) / jour du minimum (14)",
                    f"{m0:.2f} / {amp:.2f} / {day_min:.1f}")
    assert abs(m0 - 12.0) < 0.5
    assert abs(amp - 8.0) < 0.7
    assert abs(((day_min - 14.0 + 182.6) % 365.25) - 182.6) < 7.0
    # cycle journalier : moyenne sur 10 seeds du profil horaire moins la moyenne du jour
    prof = np.mean([(t.reshape(-1, 48) - t.reshape(-1, 48).mean(axis=1, keepdims=True)).mean(axis=0)
                    for t in temps], axis=0)
    assert int(np.argmin(prof)) == 10  # pas de 5 h 00
    half = float((prof.max() - prof.min()) / 2)
    record_property("H6 amplitude du cycle journalier, 10 seeds (attendu 4)", f"{half:.3f}")
    assert abs(half - 4.0) < 0.15  # le AR(1) à 30 min varie peu à l'échelle du jour : sd ~ 0,03
    # composante commune : écart-type et autocorrélation lag 1 (moyennes journalières, résidu de
    # l'ajustement annuel), moyennés sur les 10 seeds. Écart-type : 3,0 (commun) combiné au local 1,
    # moins l'harmonique ajustée : observé 2,96 ; erreur d'échantillonnage ~ 4 % : tolérance 0,35
    # (12 %, résolution déclarée). Autocorrélation journalière d'un AR(1) 0,998 au pas de 30 min :
    # 0,998^48 = 0,908 ; observé 0,913 ; tolérance 0,04 : phi 0,998 -> 0,995 donne ~ 0,79 (détecté),
    # phi 0,997 donne ~ 0,87 (limite de résolution).
    sds = [f[1].std() for f in fits]
    acs = [(f[1][1:] * f[1][:-1]).sum() / (f[1] ** 2).sum() for f in fits]
    record_property("H6 sd de la composante commune (~3.0) / autocorr lag 1 journalière (~0.91)",
                    f"{np.mean(sds):.3f} / {np.mean(acs):.3f}")
    assert abs(np.mean(sds) - 3.0) < 0.35
    assert abs(np.mean(acs) - 0.91) < 0.04
    # seed 0, 12 postes : écart-type local, T_b - T_poste
    t = hd.temperature
    loc = float((t - t.mean(axis=1, keepdims=True)).std())
    record_property("H6 sd local des postes (attendu 0.957)", f"{loc:.3f}")
    assert abs(loc - np.sqrt(11 / 12)) < 0.15
    poste = hd.meta.poste.to_numpy()[_bat_rows(hd)]
    o = hd.params["t_bat"] - t[:, poste]
    sd_b = float(o.std())
    record_property("H6bis sd de T_b - T_poste (attendu 0.5)", f"{sd_b:.3f}")
    assert abs(sd_b - 0.5) < 0.04
    ac1 = float(((o[1:] - o.mean(0)) * (o[:-1] - o.mean(0))).sum() / ((o - o.mean(0)) ** 2).sum())
    record_property("H6bis autocorr lag 1 de T_b - T_poste (attendu 0.99)", f"{ac1:.4f}")
    assert abs(ac1 - 0.99) < 0.003


def test_properties_params(hd, record_property):
    """H3bis, H6bis, H3 : tirages par bâtiment, bornes et étendue (72 tirages uniformes)."""
    pr = hd.params["batiment"]
    spec = {"shift_h": (-1.0, 1.0), "ramp_h": (0.5, 1.0), "threshold": (13.0, 18.0),
            "tau_h": (2.0, 12.0), "light_pre_h": (0.0, 1.0), "light_post_h": (0.0, 2.0),
            "slope": (0.5, 1.5), "r_res": (0.05, 0.15)}
    for col, (lo, hi) in spec.items():
        x = pr[col].to_numpy()
        record_property(f"params {col} min / max", f"{x.min():.3f} / {x.max():.3f}")
        assert x.min() >= lo and x.max() <= hi
        assert x.min() <= lo + 0.1 * (hi - lo) and x.max() >= hi - 0.1 * (hi - lo)
    ter = pr.profile == "tertiaire"
    assert ter.any() and (~ter).any()


def test_properties_daily_shift(clean, record_property):
    """H3bis : décalage journalier epsilon ~ U(-30 min, +30 min). Barycentre de l'excès des prises
    résidentielles entre 14 h et 24 h (train) ; dispersion robuste 1,4826 x MAD. Pour une loi
    uniforme sur ±0,5 h, MAD = 0,25 h donc 1,4826 x MAD = 0,371 h (et non l'écart-type 0,289 h).
    Le barycentre suit epsilon avec une pente <= 1 (troncature à 24 h) : observé seed 0, 0,354 h."""
    pr = clean.params["batiment"]
    sel = np.flatnonzero((pr.profile == "residentiel").to_numpy())
    cal = _calendar(clean)
    v = clean.values[:NTR, _rows(clean, "prises")[sel]]
    k = v.min(axis=0) / SPEC_PLUG_BASE["residentiel"]
    exc = (v / k - SPEC_PLUG_BASE["residentiel"]).reshape(-1, 48, len(sel))
    exc = exc[cal["weekday"]][:, 28:, :]
    h = (np.arange(28, 48) / 2.0)[None, :, None]
    den = exc.sum(axis=1)
    num = (exc * h).sum(axis=1)
    cen = np.divide(num, den, out=np.full_like(num, np.nan), where=den > 1e-9)  # absences exclues
    mad = np.nanmedian(np.abs(cen - np.nanmedian(cen, axis=0)), axis=0) * 1.4826
    sd = float(np.median(mad))
    record_property("H3bis dispersion robuste du barycentre du soir (attendu <= 0.371 h)",
                    f"{sd:.3f}")
    assert 0.31 < sd < 0.40


def test_properties_heating(clean, record_property):
    """H3 : rapport chauffage hors occupation / occupation = 0,6 (valeur du facteur f_occ) ;
    pendant une absence, le chauffage est en mode inoccupé. Train."""
    pr = clean.params["batiment"]
    gap = np.maximum(0.0, pr.threshold.to_numpy() - clean.params["t_filtree"][:NTR])
    drive = pr.slope.to_numpy() * gap
    q = clean.values[:NTR, _rows(clean, "chauffage")] / (0.25 + drive)
    ratio = q.min(axis=0) / q.max(axis=0)
    record_property("H3 min/max de chauffage/(base+a max(0,seuil-T)) (attendu 0.6)",
                    f"{ratio.mean():.4f} [{ratio.min():.4f}, {ratio.max():.4f}]")
    assert np.all(np.abs(ratio - SPEC_HEAT_UNOCC) < 0.005)
    ev = clean.events[(clean.events.type == "absence") & (clean.events.end_step <= NTR)]
    sid = {s: i for i, s in enumerate(pr.series_id)}
    checked = 0
    for e in ev.head(40).itertuples():
        b = sid[e.series_id]
        seg = q[e.start_step:e.end_step, b] / q[:, b].max()
        assert np.allclose(seg, SPEC_HEAT_UNOCC, atol=0.005)
        checked += 1
    assert checked > 10


def test_properties_weekend_holidays(clean, record_property):
    """H3 et H8 : prises résidentielles week-end / semaine = 1,15 (sur le profil, avant bruit) ;
    tertiaires 0,3 (plateau) ; un jour férié se comporte comme un dimanche. Train."""
    cal = _calendar(clean)
    res_we = _plug_excess_ratio(clean, "residentiel", cal["weekend"], cal["weekday"])
    res_hol = _plug_excess_ratio(clean, "residentiel", cal["holiday_wd"], cal["weekday"])
    ter_we = _plug_excess_ratio(clean, "tertiaire", cal["weekend"], cal["weekday"])
    ter_hol = _plug_excess_ratio(clean, "tertiaire", cal["holiday_wd"], cal["weekday"])
    for name, x in (("résidentiel week-end", res_we), ("résidentiel férié", res_hol),
                    ("tertiaire week-end", ter_we), ("tertiaire férié", ter_hol)):
        record_property(f"H3/H8 rapport des prises, {name} / semaine (moyenne sur bâtiments)",
                        f"{x.mean():.3f}")
    # le profil gaussien du soir déborde sur minuit (décalage jusqu'à 1,5 h) : biais ~ +-0,01
    assert abs(res_we.mean() - SPEC_WEEKEND_RES) < 0.03
    assert abs(res_hol.mean() - SPEC_WEEKEND_RES) < 0.03
    assert abs(ter_we.mean() - SPEC_WEEKEND_TER) < 0.01
    assert abs(ter_hol.mean() - SPEC_WEEKEND_TER) < 0.01
    # H3ter : un jour férié en semaine, l'éclairage tertiaire est au plancher (= minimum de la
    # série) ; l'éclairage résidentiel monte au-dessus de son plancher (hors absence)
    pr = clean.params["batiment"]
    li = clean.values[:NTR, _rows(clean, "eclairage")]
    ter = (pr.profile == "tertiaire").to_numpy()
    lo = li.min(axis=0)
    hol = li.reshape(-1, 48, len(pr))[cal["holiday_wd"]]
    assert np.allclose(hol[:, :, ter], lo[ter], rtol=1e-12)
    assert (hol[:, :, ~ter].max(axis=(0, 1)) > 2.0 * lo[~ter]).mean() > 0.9


def _light_window(c):
    """Fenêtre w(t) = (L/min x F - F)/(1 - F) reconstruite avant bruit (train) ; F = plancher de
    la spec, écrit en dur."""
    pr = c.params["batiment"]
    f = np.where(pr.profile == "tertiaire", SPEC_LIGHT_FLOOR["tertiaire"],
                 SPEC_LIGHT_FLOOR["residentiel"])
    li = c.values[:NTR, _rows(c, "eclairage")]
    return (li / li.min(axis=0) * f - f) / (1.0 - f), li, f


def test_properties_lighting(clean, record_property):
    """H3ter : éclairage = F + (1 - F) w(t). Plancher F = 0,10 (résidentiel) et 0,15 (tertiaire) :
    max/min vaut (F + (1 - F) w_max) / F. Résidentiel : w_max = 1, donc 10. Tertiaire : w_max =
    (1 - L/24) x mult <= 0,667, soit environ 4,8 (observé seed 0 ci-dessous). H3 : éclairage
    résidentiel au plancher en pleine journée d'été ; tertiaire ∝ (1 - L/24) hors plancher."""
    w, li, f = _light_window(clean)
    pr = clean.params["batiment"]
    d = _days(clean)[:D_TR]
    ter = (pr.profile == "tertiaire").to_numpy()
    r_res = (li.max(axis=0) / li.min(axis=0))[~ter]
    r_ter = (li.max(axis=0) / li.min(axis=0))[ter]
    record_property("H3ter éclairage max/min, résidentiel (attendu 10) / tertiaire (~4.8)",
                    f"{r_res.mean():.3f} [{r_res.min():.3f}, {r_res.max():.3f}] / "
                    f"{r_ter.mean():.3f} [{r_ter.min():.3f}, {r_ter.max():.3f}]")
    assert np.all(np.abs(r_res - 10.0) < 0.05)
    assert np.all((r_ter > 4.3) & (r_ter < 5.1))
    w3 = w.reshape(-1, 48, len(pr))
    summer = (d >= "2025-06-10") & (d < "2025-07-10")
    assert np.abs(w3[summer][:, 20:32, :][:, :, ~ter]).max() < 1e-9  # 10 h à 16 h : plancher
    dec = (d >= "2025-12-10") & (d < "2026-01-10")
    assert (w3[dec][:, 13:17, :][:, :, ~ter].mean(axis=(0, 1)) > 0.05).all()  # 6 h 30 à 8 h 30
    wk = d.dayofweek.to_numpy() < 5
    hol = d.isin(clean.holidays)
    s_idx = summer & wk & ~hol
    w_idx = (d >= "2025-12-10") & (d < "2025-12-31") & wk & ~hol
    mid = slice(24, 32)  # 12 h à 16 h : au coeur du plateau tertiaire (hors rampes et décalages)
    ratio = w3[s_idx][:, mid, :][:, :, ter].mean() / w3[w_idx][:, mid, :][:, :, ter].mean()
    record_property("H3 fenêtre d'éclairage tertiaire juin/décembre (attendu 0.5)", f"{ratio:.3f}")
    assert abs(ratio - 0.5) < 0.05
    # tertiaire : au plancher le samedi
    sat = d.dayofweek.to_numpy() == 5
    assert np.abs(w3[sat][:, :, ter]).max() < 1e-9


def test_properties_shares_and_means(big, record_property):
    """H4 révisé (H3ter) sur 480 bâtiments : moyennes des parts par profil. Écart-type d'une part
    ~ 0,06 à 0,09 (Dirichlet, kappa = 30), n ~ 240 bâtiments par profil : sd de la moyenne
    <= 0,006 ; tolérance 0,025 (4 sd)."""
    pr = big.params["batiment"]
    cols = ["share_chauffage", "share_eclairage", "share_prises"]
    for prof, mean in SPEC_SHARE_MEAN.items():
        sub = pr[pr.profile == prof]
        got = sub[cols].mean().to_numpy()
        record_property(f"H4 parts moyennes {prof}, n={len(sub)} (attendu {mean})",
                        np.round(got, 3).tolist())
        assert len(sub) > 100
        assert np.all(np.abs(got - np.array(mean)) < 0.025)
        assert np.allclose(sub[cols].sum(axis=1), 1)


def test_properties_share_dispersion(big, record_property):
    """H4 (kappa = 30) : variance d'une part = m (1 - m) / (kappa + 1). Rapport variance observée /
    attendue, moyenné sur les 6 couples (profil, usage), 480 bâtiments : sd du rapport ~ 0,04 ;
    tolérance 0,12 : kappa = 25 donne 1,19, kappa = 20 donne 1,48, kappa = 10 donne 2,8
    (détectés)."""
    pr = big.params["batiment"]
    ratios = []
    for prof, mean in SPEC_SHARE_MEAN.items():
        sub = pr[pr.profile == prof]
        cols = ("share_chauffage", "share_eclairage", "share_prises")
        for col, m in zip(cols, mean, strict=True):
            ratios.append(sub[col].var() / (m * (1 - m) / 31.0))
    r = float(np.mean(ratios))
    record_property("H4 variance des parts observée / attendue (kappa = 30)", f"{r:.3f}")
    assert abs(r - 1.0) < 0.12


def test_properties_plug_base(clean, record_property):
    """H3ter : base des prises tertiaires 0,45 (plateau = 1). Avant bruit, le minimum de la série
    vaut K x base et la valeur de plateau (13 h, jour ouvré hors férié) K x (base + 1) : rapport
    (1 + 0,45)/0,45 = 3,2222, exact (médiane robuste aux pics et absences). Train."""
    pr = clean.params["batiment"]
    ter = np.flatnonzero((pr.profile == "tertiaire").to_numpy())
    v = clean.values[:NTR, _rows(clean, "prises")[ter]]
    cal = _calendar(clean)
    plateau = np.median(v.reshape(-1, 48, len(ter))[cal["weekday"]][:, 26, :], axis=0)
    ratio = plateau / v.min(axis=0)
    record_property("H3ter prises tertiaires : plateau/minimum (attendu 3.2222)",
                    f"{ratio.mean():.6f} [{ratio.min():.6f}, {ratio.max():.6f}]")
    assert np.allclose(ratio, (1 + 0.45) / 0.45, rtol=1e-6)
    # résidentiel : base 0,3 = minimum / (K) ; K tiré de la moyenne : min/moyenne ~ 0,59
    res = np.flatnonzero((pr.profile == "residentiel").to_numpy())
    vr = clean.values[:365 * 48][:, _rows(clean, "prises")[res]]
    mr = float(np.median(vr.min(axis=0) / vr.mean(axis=0)))
    record_property("H3ter prises résidentielles : minimum/moyenne (attendu ~0.59)", f"{mr:.3f}")
    assert 0.55 < mr < 0.63


def test_properties_light_intensity(clean, record_property):
    """H3bis : intensité journalière de l'éclairage tertiaire ~ U(0,6 ; 1,0), en plus de (1 - L/24)
    (L : durée du jour, sinusoïde 12 - 4 cos(2 pi (j - 354)/365,25)). À 14 h un jour ouvré de
    décembre, w / (1 - L/24) = multiplicateur : moyenne 0,8, minimum ~ 0,6. Train."""
    w, li, f = _light_window(clean)
    pr = clean.params["batiment"]
    ter = (pr.profile == "tertiaire").to_numpy()
    d = _days(clean)[:D_TR]
    L = 12.0 - 4.0 * np.cos(2 * np.pi * (d.dayofyear.to_numpy() - 1 + 0.5 - 354.0) / 365.25)
    sel = ((d >= "2025-11-15") & (d < "2026-01-31") & (d.dayofweek.to_numpy() < 5)
           & ~d.isin(clean.holidays))
    mult = w.reshape(-1, 48, len(pr))[sel][:, 28, :][:, ter] / (1.0 - L[sel] / 24.0)[:, None]
    mult = mult[mult > 1e-9]  # hors absences (fenêtre nulle, éclairage au plancher)
    record_property("H3bis multiplicateur d'intensité tertiaire : moyenne (0.8) / min (0.6)",
                    f"{mult.mean():.3f} / {mult.min():.3f}")
    assert abs(mult.mean() - 0.8) < 0.02  # sd U(0,6 ; 1) = 0,115, n ~ 700 : sd moyenne 0,004
    assert 0.6 - 1e-6 <= mult.min() < 0.62
    assert mult.max() <= 1.0 + 1e-6 and mult.max() > 0.98
    # éclairage tertiaire au plancher la nuit en semaine ouvrée (de 0 h à 5 h)
    wk = (d.dayofweek.to_numpy() < 5) & ~d.isin(clean.holidays)
    night = w.reshape(-1, 48, len(pr))[wk][:, :10, :][:, :, ter]
    assert np.abs(night).max() < 1e-9


def test_properties_h2_means(clean, record_property):
    """H2 et H4 : avant bruit, la moyenne du bâtiment sur la première année (365 j, dans le train)
    égale son échelle (relatif 1e-9) ; chaque usage vaut part x (1 - r) x échelle, le résidu
    r x échelle. Les échelles suivent U(10, 40) (résidentiel) et U(20, 80) (tertiaire) : bornes
    et étendue."""
    pr = clean.params["batiment"]
    first = slice(0, 365 * 48)
    bat = clean.values[first][:, _bat_rows(clean)].mean(axis=0)
    np.testing.assert_allclose(bat, pr.scale.to_numpy(), rtol=1e-9)
    for u, col in (("chauffage", "share_chauffage"), ("eclairage", "share_eclairage"),
                   ("prises", "share_prises")):
        got = clean.values[first][:, _rows(clean, u)].mean(axis=0)
        np.testing.assert_allclose(got, pr[col] * (1 - pr.r_res) * pr.scale, rtol=1e-9)
    got = clean.values[first][:, _rows(clean, "residu")].mean(axis=0)
    np.testing.assert_allclose(got, pr.r_res * pr.scale, rtol=1e-9)
    for prof, (lo, hi) in {"residentiel": (10.0, 40.0), "tertiaire": (20.0, 80.0)}.items():
        x = pr.scale[pr.profile == prof].to_numpy()
        record_property(f"H2 échelles {prof} : min / max", f"{x.min():.2f} / {x.max():.2f}")
        assert x.min() >= lo and x.max() <= hi
        assert x.min() <= lo + 0.15 * (hi - lo) and x.max() >= hi - 0.15 * (hi - lo)


def _forms_expected(c):
    """Formes avant bruit sur le train, **recalculées à partir des formules de la spec** (valeurs
    écrites en dur) et des tirages de ``params`` (décalages, rampes, seuils). Renvoie, par usage, un
    tableau [D_TR, 48, B] attendu à un facteur d'échelle K_b près (par bâtiment)."""
    pr = c.params["batiment"]
    B = len(pr)
    d = _days(c)[:D_TR]
    hour = (np.arange(48) * 0.5)[None, :, None]
    s = (pr.shift_h.to_numpy()[None, :] + c.params["shift_day_h"][:D_TR])[:, None, :]
    w = pr.ramp_h.to_numpy()[None, None, :]

    def trap(a, b):
        return np.clip((hour - a) / w, 0, 1) * np.clip((b - hour) / w, 0, 1)

    off = np.asarray((d.dayofweek >= 5) | d.isin(c.holidays))[:, None, None]
    ev = c.events.assign(bat=c.events.series_id.map({s: i for i, s in enumerate(pr.series_id)}))
    absent, peak = _event_masks(ev, len(c.index), B)
    present = (~absent[:NTR]).reshape(D_TR, 48, B).astype(float)
    peak = peak[:NTR].reshape(D_TR, 48, B)
    ter = (pr.profile == "tertiaire").to_numpy()[None, None, :]
    L = (12.0 - 4.0 * np.cos(2 * np.pi * (d.dayofyear.to_numpy() - 1 + 0.5 - 354.0) / 365.25)
         )[:, None, None]
    sunrise, sunset = 13.0 - L / 2, 13.0 + L / 2
    # prises (H3, H3ter, H3bis) : base + profil, multiplié par les pics
    gauss = 0.4 * np.exp(-((hour - 8.0 - s) ** 2) / 4) + 0.8 * np.exp(-((hour - 19.5 - s) ** 2) / 6)
    prof_res = gauss * np.where(off, 1.15, 1.0)
    prof_ter = trap(8.0 + s, 18.0 + s) * np.where(off, 0.3, 1.0)
    base = np.where(ter, 0.45, 0.3)
    plug = (base + np.where(ter, prof_ter, prof_res) * present) * peak
    # éclairage : F + (1 - F) fenêtre
    morning = trap(6.5 + s, np.minimum(8.0, sunrise) + s)
    evening = trap(sunset + s, 23.0 + s)
    win_res = np.maximum(morning, evening)
    pre = pr.light_pre_h.to_numpy()[None, None, :]
    post = pr.light_post_h.to_numpy()[None, None, :]
    mult = c.params["light_mult"][:D_TR][:, None, :]
    win_ter = trap(8.0 + s - pre, 18.0 + s + post) * (~off) * (1.0 - L / 24.0) * mult
    floor = np.where(ter, 0.15, 0.10)
    light = floor + (1.0 - floor) * np.where(ter, win_ter, win_res) * present
    # chauffage : facteur d'occupation f_occ = 0,6 + 0,4 occ
    occ = np.where(ter, trap(8.0 + s, 18.0 + s) * (~off), trap(6.0 + s, 23.0 + s)) * present
    return {"prises": plug, "eclairage": light, "chauffage": 0.6 + 0.4 * occ}


def test_properties_forms(clean, record_property):
    """H3, H3bis, H3ter : les formes avant bruit égalent, à un facteur par bâtiment près, les
    formules de la spec recalculées ici (heures, gaussiennes, bases, planchers, fenêtres,
    occupation). Rend détectables : heures ouvrées (8, 18), occupation résidentielle (6, 23),
    éclairage du soir et du matin, midi solaire, gaussiennes des prises, bases et planchers."""
    exp = _forms_expected(clean)
    pr = clean.params["batiment"]
    B = len(pr)
    obs = {u: clean.values[:NTR, _rows(clean, u)].reshape(D_TR, 48, B) for u in
           ("prises", "eclairage")}
    gap = np.maximum(0.0, pr.threshold.to_numpy() - clean.params["t_filtree"][:NTR])
    q = clean.values[:NTR, _rows(clean, "chauffage")] / (0.25 + pr.slope.to_numpy() * gap)
    obs["chauffage"] = q.reshape(D_TR, 48, B)
    for u, e in exp.items():
        ratio = obs[u] / e  # constant par bâtiment (le facteur K_b)
        spread = float(np.abs(ratio / ratio.mean(axis=(0, 1)) - 1.0).max())
        record_property(f"H3 forme des {u} : écart relatif max à la spec", f"{spread:.2e}")
        assert spread < 1e-9


def test_resolve_peaks_by_hand():
    """Règle causale pic/absence sur un journal construit à la main (bâtiment 0 : absences
    [100, 120) puis [140, 160), dans cet ordre : l'ancienne logique « dernière absence écrite »
    tronquerait le premier pic à 140 au lieu de 100 ; bâtiment 1 : aucune absence)."""
    cols = ["bat", "type", "start_step", "end_step", "multiplier"]
    ev = pd.DataFrame([
        (0, "absence", 100, 120, np.nan),
        (0, "absence", 140, 160, np.nan),
        (0, "pic", 50, 200, 1.5),    # chevauche les deux absences : tronqué à 100
        (0, "pic", 105, 130, 1.4),   # commence pendant l'absence [100, 120) : supprimé
        (0, "pic", 10, 90, 1.6),     # ne chevauche rien : inchangé
        (0, "pic", 125, 150, 1.3),   # chevauche [140, 160) seulement : tronqué à 140
        (1, "pic", 50, 200, 1.5),    # autre bâtiment : inchangé
    ], columns=cols)
    out = _resolve_peaks(ev)
    pk = out[out.type == "pic"].set_index(["bat", "start_step"])
    assert pk.loc[(0, 50), "end_step"] == 100 and pk.loc[(0, 50), "duration_steps"] == 50
    assert (0, 105) not in pk.index
    assert pk.loc[(0, 10), "end_step"] == 90
    assert pk.loc[(0, 125), "end_step"] == 140
    assert pk.loc[(1, 50), "end_step"] == 200
    assert len(out[out.type == "absence"]) == 2


def test_properties_absences(clean, record_property):
    """H9 + H3ter : pendant une absence, éclairage au plancher, prises à leur base (train)."""
    pr = clean.params["batiment"]
    sid = {s: i for i, s in enumerate(pr.series_id)}
    li, pl = (clean.values[:NTR, _rows(clean, u)] for u in ("eclairage", "prises"))
    n = 0
    ab = clean.events[(clean.events.type == "absence") & (clean.events.end_step <= NTR)]
    for e in ab.head(60).itertuples():
        b, sl = sid[e.series_id], slice(e.start_step, e.end_step)
        assert np.allclose(li[sl, b], li[:, b].min(), rtol=1e-12)  # plancher (H3ter)
        assert np.allclose(pl[sl, b], pl[:, b].min(), rtol=1e-12)  # = K_b x base
        n += 1
    record_property("H9 absences vérifiées", str(n))
    assert n >= 40


# ---------------------------------------------------------------------------------------------
# CA11, CA12
# ---------------------------------------------------------------------------------------------
def test_model_view(hd):
    mv = hd.model_view()
    assert {f.name for f in fields(mv)} == {"values", "index", "S", "meta"}
    for attr in ("temperature", "holidays", "events", "params"):
        assert not hasattr(mv, attr)
    assert list(mv.meta.columns) == list(MODEL_META_COLUMNS)
    assert "usage" not in mv.meta.columns and "profile" not in mv.meta.columns
    np.testing.assert_array_equal(mv.values, hd.values)
    np.testing.assert_array_equal(mv.S, hd.S)
    # copies en lecture seule : aucun tampon partagé avec HierData
    assert not np.shares_memory(mv.values, hd.values) and not np.shares_memory(mv.S, hd.S)
    assert not mv.values.flags.writeable and not mv.S.flags.writeable
    with pytest.raises(ValueError):
        mv.values[0, 0] = 0.0
    ids = hd.meta.series_id
    assert all(re.fullmatch(r"P\d{2}(-B\d+(-U[0-3])?)?", s) for s in ids)
    low = " ".join(ids).lower()
    for name in (*USAGES, "residentiel", "tertiaire", "chauff", "eclair", "prise"):
        assert name not in low
    # le diagnostic reste disponible côté données
    assert set(hd.meta.usage[hd.meta.level == "bas"]) == set(USAGES)


def test_usage_order(hd, record_property):
    """D5 : le suffixe U0..U3 ne révèle pas l'usage. Ordre des 4 enfants permuté par bâtiment :
    sur 72 bâtiments, chaque suffixe correspond à au moins 3 usages distincts et la fréquence de
    chaque (suffixe, usage) est dans [0,10 ; 0,40] (attendu 0,25 ; sd 0,05 ; ~ 3 sd)."""
    pr = hd.params["batiment"]
    m = hd.meta[hd.meta.level == "bas"]
    freq = {}
    for k in range(4):
        col = pr[f"usage_U{k}"]
        assert col.nunique() >= 3
        for u in USAGES:
            freq[(k, u)] = float((col == u).mean())
        # cohérence avec meta.usage : le suffixe Uk de chaque bâtiment
        got = m[m.series_id.str.endswith(f"-U{k}")].usage.to_numpy()
        assert (got == col.to_numpy()).all()
    record_property("D5 fréquence (suffixe, usage) : min / max",
                    f"{min(freq.values()):.3f} / {max(freq.values()):.3f}")
    assert all(0.10 <= f <= 0.40 for f in freq.values())
    # chaque bâtiment a bien les 4 usages
    assert all(len({pr[f"usage_U{k}"][b] for k in range(4)}) == 4 for b in range(len(pr)))


@pytest.mark.parametrize("kwargs", [
    {"n_postes": 0}, {"n_postes": -1}, {"n_postes": 1.5}, {"n_postes": "2"}, {"n_postes": True},
    {"n_postes": None}, {"n_batiments": 0}, {"n_batiments": 2.0}, {"n_days": 0}, {"n_days": 6},
    {"n_days": 7.0}, {"n_days": -30}, {"start": "2025-05-01 12:00"}, {"start": "2025-05-01 00:30"},
    {"start": "pas une date"}, {"start": None}, {"seed": -1}, {"seed": 1.5}, {"seed": "0"},
])
def test_invalid(kwargs):
    with pytest.raises(ValueError):
        make_hierarchy(**{"n_postes": 1, "n_batiments": 1, "n_days": 7, **kwargs})


def test_invalid_accepts_numpy_ints():
    h = make_hierarchy(np.int64(1), np.int32(2), "2025-05-01", np.int64(7), seed=0)
    assert h.values.shape == (7 * 48, 1 + 2 + 8)


# ---------------------------------------------------------------------------------------------
# Cas limites : période courte, année bissextile
# ---------------------------------------------------------------------------------------------
HOLIDAYS_2024 = ["2024-01-01", "2024-04-01", "2024-05-01", "2024-05-08", "2024-05-09",
                 "2024-05-20", "2024-07-14", "2024-08-15", "2024-11-01", "2024-11-11",
                 "2024-12-25"]  # Pâques 31/03 : Ascension 09/05, Pentecôte 20/05


def _max_step_jump(temperature):
    """Plus grand écart entre pas consécutifs. Borne attendue : cycle journalier (pente max
    4 x 2 pi / 48 = 0,52 °C par pas) + innovations des AR(1) (sd 3 sqrt(1 - 0,998²) = 0,19 et
    1 sqrt(1 - 0,99²) = 0,14, soit 0,24 en tout ; le maximum de ~ 10^4 pas est ~ 4 sd = 1,0 °C) :
    ~ 1,5 °C ; borne 2,5 °C. Résolution : un saut d'indexation du jour de l'année (0,14 °C par
    jour pour la composante annuelle) n'est PAS détectable par ce test."""
    return float(np.abs(np.diff(temperature, axis=0)).max())


def test_short_period_normalisation():
    """P1 : période < 365 jours = toute la période. Avant bruit, la moyenne de chaque bâtiment sur
    les 30 jours égale son échelle ; jours fériés égaux à une liste écrite en dur."""
    c = _generate(2, 2, "2024-02-20", 30, 5, noise=False)
    pr = c.params["batiment"]
    bat = c.values[:, _bat_rows(c)].mean(axis=0)
    np.testing.assert_allclose(bat, pr.scale.to_numpy(), rtol=1e-9)
    for u, col in (("chauffage", "share_chauffage"), ("eclairage", "share_eclairage"),
                   ("prises", "share_prises")):
        np.testing.assert_allclose(c.values[:, _rows(c, u)].mean(axis=0),
                                   pr[col] * (1 - pr.r_res) * pr.scale, rtol=1e-9)
    assert list(c.holidays) == []  # 20/02 -> 20/03/2024 : aucun férié
    c2 = _generate(2, 2, "2024-03-25", 30, 5, noise=False)
    assert [d.strftime("%Y-%m-%d") for d in c2.holidays] == ["2024-04-01"]  # lundi de Pâques
    np.testing.assert_allclose(c2.values[:, _bat_rows(c2)].mean(axis=0),
                               c2.params["batiment"].scale.to_numpy(), rtol=1e-9)


def test_leap_day_period():
    """Une période qui traverse le 29/02/2024 contient ce jour ; la température est continue."""
    h = make_hierarchy(2, 2, "2024-02-20", 30, seed=5)
    days = pd.DatetimeIndex(h.index.normalize().unique())
    assert pd.Timestamp("2024-02-29") in days and len(days) == 30
    assert h.index.is_unique and h.index.is_monotonic_increasing
    assert len(h.index) == 30 * 48
    assert _max_step_jump(h.temperature) < 2.5


def test_full_leap_year(record_property):
    """Année bissextile complète (366 jours) : index, jours fériés (liste en dur), continuité."""
    h = make_hierarchy(2, 2, "2024-01-01", 366, seed=5)
    assert len(h.index) == 366 * 48 and h.index[-1] == pd.Timestamp("2024-12-31 23:30")
    assert pd.Timestamp("2024-02-29") in h.index
    assert [d.strftime("%Y-%m-%d") for d in h.holidays] == HOLIDAYS_2024
    jump = _max_step_jump(h.temperature)
    record_property("cas limite : plus grand écart entre pas (année bissextile)", f"{jump:.2f}")
    assert jump < 2.5
    assert np.abs(h.values[:, -16:] @ h.S.T - h.values).max() <= 1e-9
