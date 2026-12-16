"""Tests du générateur hiérarchique (spec c1-socle, T1-CA1 à T1-CA13, générateur v2).

Les valeurs attendues des tests de propriétés sont **écrites en dur** d'après la spec (constantes
``SPEC_*`` ci-dessous), et non importées du module : ainsi, modifier une constante du générateur
fait échouer le test correspondant (T1-CA10). Les tolérances sont justifiées en commentaire, avec la
valeur observée à la seed 0.
"""

import itertools
import re
import time
from dataclasses import fields
from datetime import date

import numpy as np
import pandas as pd
import pytest

from toyforecast.hier_data import (
    MODEL_META_COLUMNS,
    USAGES,
    _draw_events,
    _generate,
    _resolve_peaks,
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
H10_SEASONS = {"hiver": ("2025-12-01", "2026-03-01"), "ete": ("2025-06-01", "2025-09-01")}
H10_CORR, H10_SHARE_MAX, H10_CV_MIN, H10_CV_SHARE_MIN = 0.95, 0.10, 0.10, 0.90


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


def _rows(hd, usage):
    m = hd.meta
    return np.flatnonzero((m.level == "bas") & (m.usage == usage))


def _bat_rows(hd):
    return np.flatnonzero(hd.meta.level == "batiment")


def _cols(a, b):
    """Corrélation de Pearson colonne à colonne de deux tableaux [t, k]."""
    a, b = a - a.mean(axis=0), b - b.mean(axis=0)
    return (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))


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
    assert list(m.usage[m.level == "bas"][:4]) == list(USAGES)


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
def _h10(hd):
    """Mesures de H10 par saison (pas de 30 min, séries normalisées par leur moyenne du train)."""
    m = hd.meta
    bat = _bat_rows(hd)
    rows = {u: _rows(hd, u) for u in USAGES}
    mean = hd.values[hd.index < TRAIN_END].mean(axis=0)
    out = {}
    for season, (a, b) in H10_SEASONS.items():
        v = hd.values[(hd.index >= a) & (hd.index < b)] / mean
        par = v[:, bat]
        for u in USAGES:
            c = _cols(v[:, rows[u]], par)
            r = v[:, rows[u]] / par
            cv = r.std(axis=0) / r.mean(axis=0)
            out[(season, "diag_parent", u)] = float((c > H10_CORR).mean())  # diagnostic, sans seuil
            out[(season, "diag_parent_max", u)] = float(c.max())
            out[(season, "cv", u)] = float((cv > H10_CV_MIN).mean())
        for u1, u2 in itertools.combinations(USAGES, 2):
            out[(season, "a", f"{u1}/{u2}")] = float(
                (_cols(v[:, rows[u1]], v[:, rows[u2]]) > H10_CORR).mean())
    sel = (hd.index >= H10_SEASONS["hiver"][0]) & (hd.index < H10_SEASONS["hiver"][1])
    daily = hd.values[sel][:, rows["chauffage"]].reshape(-1, 48, len(bat)).mean(axis=1)
    prof, poste = m.profile.to_numpy()[bat], m.poste.to_numpy()[bat]
    cs = []
    for p, pr in itertools.product(np.unique(poste), ("residentiel", "tertiaire")):
        idx = np.flatnonzero((poste == p) & (prof == pr))
        cs += [np.corrcoef(daily[:, i], daily[:, j])[0, 1]
               for i, j in itertools.combinations(idx, 2)]
    out[("hiver", "d_med")], out[("hiver", "d_max")] = float(np.median(cs)), float(np.max(cs))
    out[("hiver", "d_n")] = len(cs)
    first = hd.index < hd.index[0] + pd.Timedelta(days=365)
    share_l = hd.values[first][:, rows["eclairage"]].mean(axis=0) / hd.values[first][:, bat].mean(
        axis=0)
    for pr in ("residentiel", "tertiaire"):
        out[("annee1", "part_eclairage_" + pr)] = float(share_l[prof == pr].mean())
    return out


@pytest.mark.parametrize("seed", [0, 1])
def test_nondegenerate(seed, hd, hd1, record_property):
    h = (hd, hd1)[seed]
    out = _h10(h)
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
    dt = timed[1]
    record_property("CA9 génération complète 12x6, 730 j (s)", f"{dt:.2f}")
    assert dt < 10.0


# ---------------------------------------------------------------------------------------------
# CA10 : tests de propriétés statistiques (sensibles aux constantes)
# ---------------------------------------------------------------------------------------------
def _plug_excess_ratio(c, profile, days_num, days_den):
    """Rapport, par bâtiment, de la médiane de l'excès journalier des prises au-dessus de la base
    (valeurs avant bruit). Le facteur d'échelle K_b est lu sur le minimum de la série, égal à
    K_b x base (nuit ou absence) ; l'excès journalier vaut moyenne(v)/K_b - base. Médiane
    robuste aux pics et aux absences."""
    pr = c.params["batiment"]
    sel = np.flatnonzero((pr.profile == profile).to_numpy())
    v = c.values[:, _rows(c, "prises")[sel]]
    base = SPEC_PLUG_BASE[profile]
    k = v.min(axis=0) / base
    exc = v.reshape(-1, 48, len(sel)).mean(axis=1) / k - base
    return np.median(exc[days_num], axis=0) / np.median(exc[days_den], axis=0)


def _calendar(c):
    d = _days(c)
    hol = d.isin(c.holidays)
    wk = d.dayofweek.to_numpy()
    return {"weekday": (wk < 5) & ~hol, "weekend": (wk >= 5) & ~hol, "holiday_wd": hol & (wk < 5)}


def test_properties_noise(hd, clean, record_property):
    """H7bis : le bruit est multiplicatif, d'espérance 1 ; log-écart-type = sqrt(0,15² + 0,10²).
    Même ``params`` et ``events`` avec ou sans bruit."""
    pd.testing.assert_frame_equal(hd.events, clean.events)
    pd.testing.assert_frame_equal(hd.params["batiment"], clean.params["batiment"])
    np.testing.assert_array_equal(hd.params["t_bat"], clean.params["t_bat"])
    np.testing.assert_array_equal(hd.temperature, clean.temperature)
    # tous les usages : depuis H3ter, l'éclairage est au moins à son plancher, donc strictement > 0
    rows = np.concatenate([_rows(hd, u) for u in USAGES])
    ratio = hd.values[:, rows] / clean.values[:, rows]
    logr = np.log(ratio)
    sd_expected = np.hypot(SPEC_NOISE_DAY_SD, SPEC_NOISE_STEP_SD)
    mean, sd = float(ratio.mean()), float(logr.std())
    record_property("H7bis moyenne du rapport bruité/non bruité", f"{mean:.4f}")
    record_property("H7bis écart-type du log (attendu 0.1803)", f"{sd:.4f}")
    # observé seed 0 : voir mesures ; tolérance 0,005 sur la moyenne, 0,006 sur l'écart-type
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
    # 0,706 et 0,157 ; observé seed 0 : 0,711 et 0,159
    assert abs(ac_day - 0.706) < 0.03
    assert abs(sd_day - 0.157) < 0.008
    # composante au pas de 30 min : autocorrélation lag 1 des écarts intra-journaliers
    dev = logr.reshape(-1, 48, logr.shape[1])
    dev = dev - dev.mean(axis=1, keepdims=True)
    ac_step = float((dev[:, 1:] * dev[:, :-1]).sum() / (dev * dev).sum())
    record_property("H7bis autocorr lag 1 intra-journalière", f"{ac_step:.3f}")
    # attendu par simulation d'un AR(1) 0,9 dont on retire la moyenne de chaque jour : 0,830 ;
    # observé seed 0 : 0,829
    assert abs(ac_step - 0.83) < 0.02


def test_properties_resid(clean, record_property):
    """H5 : AR(1) journalier lognormal phi = 0,7, sd 0,3 ; interpolé (pas de marche à minuit)."""
    v = clean.values[:, _rows(clean, "residu")]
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


def test_properties_temperature(hd, record_property):
    """H6 : sinusoïde annuelle (min mi-janvier, moyenne 12 °C, amplitude 8 °C), cycle journalier
    (min à 5 h, amplitude 4 °C), AR(1) commun (sd 3) et local (sd 1) ; H6bis : sd de T_b - T_poste
    = 0,5."""
    t = hd.temperature  # seed 0
    mean_poste = t.mean(axis=1).reshape(-1, 48).mean(axis=1)  # moyennes journalières, 12 postes
    doy = _days(hd).dayofyear.to_numpy() - 1 + 0.5
    w = 2 * np.pi / 365.25
    X = np.c_[np.ones(len(doy)), np.cos(w * doy), np.sin(w * doy)]
    c0, ac, as_ = np.linalg.lstsq(X, mean_poste, rcond=None)[0]
    amp = float(np.hypot(ac, as_))
    day_min = float(((np.arctan2(as_, ac) / w) + 365.25 / 2) % 365.25)  # jour 0-indexé de l'an
    record_property("H6 moyenne ajustée (attendu 12) / amplitude (attendu 8)",
                    f"{c0:.2f} / {amp:.2f}")
    record_property("H6 jour du minimum annuel (0-indexé, attendu 14)", f"{day_min:.1f}")
    # Une seule réalisation est trop bruitée pour tester la moyenne et l'amplitude : le AR(1) commun
    # (sd 3, 1/(1-phi) = 10 j) donne sd(moyenne) ~ 0,5 °C sur 730 j (observé seed 0 : 11,66).
    # On ajuste donc aussi 8 autres seeds (1 poste, 1 bâtiment) et on moyenne les coefficients :
    # sd ~ 0,5/sqrt(8) = 0,19 °C sur la moyenne, ~ 0,62/sqrt(8) = 0,22 °C sur chaque coefficient
    # annuel. Tolérances ~ 3 sd : 0,6 °C (moyenne), 0,8 °C (amplitude), 12 jours (phase).
    coefs = [np.array([c0, ac, as_])]
    for sd_ in range(100, 108):
        ts = make_hierarchy(1, 1, "2025-05-01", N_DAYS, seed=sd_).temperature
        coefs.append(np.linalg.lstsq(X, ts.mean(axis=1).reshape(-1, 48).mean(axis=1),
                                     rcond=None)[0])
    m0, mc, ms = np.mean(coefs, axis=0)
    amp9 = float(np.hypot(mc, ms))
    min9 = float(((np.arctan2(ms, mc) / w) + 365.25 / 2) % 365.25)
    record_property("H6 sur 9 seeds : moyenne (12) / amplitude (8) / jour du minimum (14)",
                    f"{m0:.2f} / {amp9:.2f} / {min9:.1f}")
    assert abs(m0 - 12.0) < 0.6
    assert abs(amp9 - 8.0) < 0.8
    assert abs(((min9 - 14.0 + 182.6) % 365.25) - 182.6) < 12.0
    hourly = (t - t.mean(axis=0)).mean(axis=1).reshape(-1, 48).mean(axis=0)
    assert int(np.argmin(hourly)) == 10  # pas de 5 h 00
    half = float((hourly.max() - hourly.min()) / 2)
    record_property("H6 amplitude du cycle journalier (attendu 4)", f"{half:.2f}")
    assert abs(half - 4.0) < 0.5
    # écart-type local par poste : écart à la moyenne des 12 postes, sd attendu sqrt(11/12) x 1
    loc = float((t - t.mean(axis=1, keepdims=True)).std())
    record_property("H6 sd local des postes (attendu 0.957)", f"{loc:.3f}")
    assert abs(loc - np.sqrt(11 / 12)) < 0.15
    # écart-type de la composante commune : un seul tirage de 730 jours, donc large (~12 %)
    comm = float((mean_poste - X @ [c0, ac, as_]).std())
    record_property("H6 sd de la composante commune résiduelle (attendu ~3)", f"{comm:.3f}")
    assert 2.0 < comm < 4.0
    # H6bis : sd de T_b - T_poste
    poste = hd.meta.poste.to_numpy()[_bat_rows(hd)]
    sd_b = float((hd.params["t_bat"] - t[:, poste]).std())
    record_property("H6bis sd de T_b - T_poste (attendu 0.5)", f"{sd_b:.3f}")
    assert abs(sd_b - 0.5) < 0.04
    # autocorrélation lag 1 au pas de 30 min de T_b - T_poste : phi = 0,99
    o = hd.params["t_bat"] - t[:, poste]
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
    résidentielles entre 14 h et 24 h ; dispersion robuste 1,4826 x MAD. Pour une loi uniforme sur
    ±0,5 h, MAD = 0,25 h donc 1,4826 x MAD = 0,371 h (et non l'écart-type 0,289 h). Le barycentre
    suit epsilon avec une pente <= 1 (troncature à 24 h) : observé seed 0, 0,354 h."""
    pr = clean.params["batiment"]
    sel = np.flatnonzero((pr.profile == "residentiel").to_numpy())
    cal = _calendar(clean)
    v = clean.values[:, _rows(clean, "prises")[sel]]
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
    pendant une absence, le chauffage est en mode inoccupé."""
    pr = clean.params["batiment"]
    gap = np.maximum(0.0, pr.threshold.to_numpy() - clean.params["t_filtree"])
    drive = pr.slope.to_numpy() * gap
    q = clean.values[:, _rows(clean, "chauffage")] / (0.25 + drive)
    ratio = q.min(axis=0) / q.max(axis=0)
    record_property("H3 min/max de chauffage/(base+a max(0,seuil-T)) (attendu 0.6)",
                    f"{ratio.mean():.4f} [{ratio.min():.4f}, {ratio.max():.4f}]")
    assert np.all(np.abs(ratio - SPEC_HEAT_UNOCC) < 0.005)
    ev = clean.events[clean.events.type == "absence"]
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
    tertiaires 0,3 (plateau) ; un jour férié se comporte comme un dimanche."""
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
    # série) ;
    # l'éclairage résidentiel monte au-dessus de son plancher (hors absence)
    pr = clean.params["batiment"]
    li = clean.values[:, _rows(clean, "eclairage")]
    ter = (pr.profile == "tertiaire").to_numpy()
    lo = li.min(axis=0)
    hol = li.reshape(-1, 48, len(pr))[cal["holiday_wd"]]
    assert np.allclose(hol[:, :, ter], lo[ter], rtol=1e-12)
    assert (hol[:, :, ~ter].max(axis=(0, 1)) > 2.0 * lo[~ter]).mean() > 0.9


def _light_window(c):
    """Fenêtre w(t) = (L/min x F - F)/(1 - F) reconstruite avant bruit ; F = plancher de la spec."""
    pr = c.params["batiment"]
    f = np.where(pr.profile == "tertiaire", SPEC_LIGHT_FLOOR["tertiaire"],
                 SPEC_LIGHT_FLOOR["residentiel"])
    li = c.values[:, _rows(c, "eclairage")]
    return (li / li.min(axis=0) * f - f) / (1.0 - f), li, f


def test_properties_lighting(clean, record_property):
    """H3ter : éclairage = F + (1 - F) w(t). Plancher F = 0,10 (résidentiel) et 0,15 (tertiaire) :
    max/min vaut (F + (1 - F) w_max) / F. Résidentiel : w_max = 1, donc 10. Tertiaire : w_max =
    (1 - L/24) x mult <= 0,667, soit environ 4,8 (observé seed 0 ci-dessous). H3 : éclairage
    résidentiel au plancher en pleine journée d'été ; tertiaire ∝ (1 - L/24) hors plancher."""
    w, li, f = _light_window(clean)
    pr = clean.params["batiment"]
    d = _days(clean)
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
    # tertiaire : au plancher la nuit et le week-end
    sat = d.dayofweek.to_numpy() == 5
    assert np.abs(w3[sat][:, :, ter]).max() < 1e-9


def test_properties_shares_and_bases(clean, record_property):
    """H4 révisé (H3ter) : moyennes des parts par profil ; base des prises tertiaires 0,45."""
    pr = clean.params["batiment"]
    for prof, mean in SPEC_SHARE_MEAN.items():
        sub = pr[pr.profile == prof]
        got = sub[["share_chauffage", "share_eclairage", "share_prises"]].mean().to_numpy()
        record_property(f"H4 parts moyennes {prof} (attendu {mean})", np.round(got, 3).tolist())
        # écart-type d'une part ~ 0,06 à 0,09 (Dirichlet, kappa = 30), n = 32 à 40 bâtiments :
        # écart-type de la moyenne <= 0,016 ; tolérance 0,05 (3 sigma)
        assert np.all(np.abs(got - np.array(mean)) < 0.05)
        assert np.allclose(sub[["share_chauffage", "share_eclairage", "share_prises"]].sum(axis=1),
                           1)
    # base des prises : minimum de la série (K x base) rapporté à la valeur de la moyenne annuelle
    # sur la première année : base/(base + moyenne du profil) ; on teste ici le rapport min/moyenne
    plugs = clean.values[:365 * 48][:, _rows(clean, "prises")]
    ratio = plugs.min(axis=0) / plugs.mean(axis=0)
    ter = (pr.profile == "tertiaire").to_numpy()
    # tertiaire : moyenne du plateau = 10/24 x (5 + 2 x 0,3)/7 ~ 0,333 (hors pics) -> 0,45/0,78
    # résidentiel : moyenne du profil ~ 0,204 x 1,04 -> 0,3/0,51 ~ 0,59 ; on vérifie la valeur
    # séparée de chaque profil (observé seed 0 ci-dessous)
    record_property("H3ter min/moyenne des prises : tertiaire / résidentiel",
                    f"{np.median(ratio[ter]):.3f} / {np.median(ratio[~ter]):.3f}")
    assert 0.55 < np.median(ratio[ter]) < 0.65
    assert 0.50 < np.median(ratio[~ter]) < 0.66


def test_properties_plug_base(clean, record_property):
    """H3ter : base des prises tertiaires 0,45 (plateau = 1). Avant bruit, le minimum de la série
    vaut K x base et la valeur de plateau (13 h, jour ouvré hors férié) K x (base + 1) : rapport
    (1 + 0,45)/0,45 = 3,2222, exact (médiane robuste aux pics et absences)."""
    pr = clean.params["batiment"]
    ter = np.flatnonzero((pr.profile == "tertiaire").to_numpy())
    v = clean.values[:, _rows(clean, "prises")[ter]]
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
    décembre, w / (1 - L/24) = multiplicateur : moyenne 0,8, minimum ~ 0,6."""
    w, li, f = _light_window(clean)
    pr = clean.params["batiment"]
    ter = (pr.profile == "tertiaire").to_numpy()
    d = _days(clean)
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
    """H2 et H4 : avant bruit, la moyenne du bâtiment sur la première année (365 j) égale son
    échelle (relatif 1e-9) ; chaque usage vaut part x (1 - r) x échelle, le résidu r x échelle. Les
    échelles suivent U(10, 40) (résidentiel) et U(20, 80) (tertiaire) : bornes et étendue."""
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


def test_properties_share_dispersion(clean, record_property):
    """H4 (kappa = 30) : variance d'une part = m (1 - m) / (kappa + 1). Rapport variance
    observée / attendue, moyenné sur les 6 couples (profil, usage) : ~ 1 (observé seed 0 : 0,92) ;
    kappa = 10 donnerait ~ 2,8."""
    pr = clean.params["batiment"]
    ratios = []
    for prof, mean in SPEC_SHARE_MEAN.items():
        sub = pr[pr.profile == prof]
        cols = ("share_chauffage", "share_eclairage", "share_prises")
        for col, m in zip(cols, mean, strict=True):
            ratios.append(sub[col].var() / (m * (1 - m) / 31.0))
    r = float(np.mean(ratios))
    record_property("H4 variance des parts observée / attendue (kappa = 30)", f"{r:.3f}")
    assert 0.7 < r < 1.4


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
    """H9 + H3ter : pendant une absence, éclairage au plancher, prises à leur base."""
    pr = clean.params["batiment"]
    sid = {s: i for i, s in enumerate(pr.series_id)}
    li, pl = (clean.values[:, _rows(clean, u)] for u in ("eclairage", "prises"))
    n = 0
    for e in clean.events[clean.events.type == "absence"].head(60).itertuples():
        b, sl = sid[e.series_id], slice(e.start_step, e.end_step)
        assert np.allclose(li[sl, b], li[:, b].min(), rtol=1e-12)  # plancher (H3ter)
        assert np.allclose(pl[sl, b], pl[:, b].min(), rtol=1e-12)  # = K_b x base
        n += 1
    record_property("H9 absences vérifiées", str(n))
    assert n >= 40
    pk = clean.events[clean.events.type == "pic"]
    assert len(pk) > 100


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
    ids = hd.meta.series_id
    assert all(re.fullmatch(r"P\d{2}(-B\d+(-U[0-3])?)?", s) for s in ids)
    low = " ".join(ids).lower()
    for name in (*USAGES, "residentiel", "tertiaire", "chauff", "eclair", "prise"):
        assert name not in low
    # le diagnostic reste disponible côté données
    assert set(hd.meta.usage[hd.meta.level == "bas"]) == set(USAGES)


@pytest.mark.parametrize("kwargs", [
    {"n_postes": 0}, {"n_postes": -1}, {"n_postes": 1.5}, {"n_postes": "2"}, {"n_postes": True},
    {"n_postes": None}, {"n_batiments": 0}, {"n_batiments": 2.0}, {"n_days": 0}, {"n_days": 6},
    {"n_days": 7.0}, {"n_days": -30}, {"start": "2025-05-01 12:00"}, {"start": "2025-05-01 00:30"},
    {"start": "pas une date"}, {"start": None},
])
def test_invalid(kwargs):
    with pytest.raises(ValueError):
        make_hierarchy(**{"n_postes": 1, "n_batiments": 1, "n_days": 7, **kwargs})


def test_invalid_accepts_numpy_ints():
    h = make_hierarchy(np.int64(1), np.int32(2), "2025-05-01", np.int64(7), seed=0)
    assert h.values.shape == (7 * 48, 1 + 2 + 8)
