"""Générateur hiérarchique de charges synthétiques (spec ``specs/c1-socle.md``, H1-H10, T1).

Hiérarchie à 3 niveaux : poste -> bâtiment -> bas (3 sous-compteurs + 1 résidu).
Unités : kW ; pas de 30 min ; une seule seed pilote tout le tirage.

Ce qui est exposé aux modèles
-----------------------------
Seuls ``values``, ``index``, ``S`` et les colonnes ``series_id``, ``level``, ``parent`` et
``poste`` de ``meta`` sont destinés aux modèles (``MODEL_FIELDS`` et ``MODEL_META_COLUMNS``).

**Non exposés aux modèles (diagnostic uniquement)** : ``temperature``, ``holidays`` (le calendrier
est déterministe, mais il n'est pas une covariable de B), ``events`` et les colonnes ``profile`` et
``usage`` de ``meta``. Aucun modèle ne doit les lire.

Constantes (toutes déclarées dans la spec, H2 à H9, décisions P1 à P4)
-------------------------------------------------------------------
- Échelle du bâtiment (moyenne sur la première année) : résidentiel U(10, 40) kW, tertiaire
  U(20, 80) kW ; parts des usages ~ Dirichlet(2, 2, 2) ; part du résidu U(0,05 ; 0,15).
- Chauffage : (0,25 + a_b * max(0, 15 - T_poste)) * f_occ, avec a_b ~ U(0,5 ; 1,5) et f_occ = 1 en
  période occupée, 0,6 sinon (résidentiel : occupé de 6 h à 23 h ; tertiaire : heures ouvrées 8 h à
  18 h, jours ouvrés). a_b règle la *forme* : le chauffage est renormalisé (P1).
- Éclairage : durée du jour L = 12 - 4 cos(2 pi (jour - 354) / 365,25) h (8 h en décembre, 16 h
  en juin), lever et coucher symétriques autour de 13 h. Résidentiel : de 6 h 30 à 8 h tant qu'il
  fait nuit, et du coucher du soleil à 23 h, si occupé. Tertiaire : heures ouvrées 8 h à 18 h,
  sans condition « sombre », intensité (1 - L/24) (P2).
- Prises/process : base 0,3 + profil. Résidentiel :
  0,4 exp(-(h - 8)^2 / 4) + 0,8 exp(-(h - 19,5)^2 / 6),
  week-end et fériés x1,15. Tertiaire : plateau de valeur 1 de 8 h à 18 h, x0,3 le week-end et les
  jours fériés (le facteur ne porte que sur le plateau, pas sur la base). Un jour férié est
  un dimanche.
- Résidu : AR(1) journalier lognormal exp(x - 0,3^2 / 2), phi = 0,7, écart-type stationnaire
  0,3 (log).
- Bruit : lognormal iid d'espérance 1, exp(sigma z - sigma^2 / 2), sigma = 0,10, sur les 3
  sous-compteurs et sur le résidu, par pas.
- Température : 12 - 8 cos(2 pi (jour - 14) / 365,25) (minimum le 15 janvier), cycle journalier
  -4 cos(2 pi (h - 5) / 24), AR(1) commun (phi = 0,998, sd 3) et AR(1) local par poste
  (phi = 0,99, sd 1).
- Événements : absences (2 par an, U{1..5} jours, occupation nulle) et pics (6 par an, U{2..8} h,
  multiplicateur U(1,3 ; 2,0) sur les prises/process ; en cas de chevauchement, le plus grand
  multiplicateur s'applique).

Normalisation (P1). Toutes les moyennes (H2, H4, H5) sont calculées sur la **première année**
(``FIRST_YEAR_DAYS`` jours : 2025-05-01 -> 2026-04-30 pour le défaut ; toute la période si elle
est plus courte), jamais sur val ni test. Chaque forme (chauffage, éclairage, prises, résidu),
événements inclus, est divisée par sa moyenne sur la première année, puis multipliée par
part * (1 - r_res) * échelle (résidu : r_res * échelle). Avant bruit, la moyenne du bâtiment sur
la première année vaut donc exactement son échelle, et les parts des usages valent les parts de
Dirichlet. Après bruit (espérance 1), ces moyennes ne sont exactes qu'en espérance : la
vérification exacte se fait avant bruit (``_generate(..., noise=False)``).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd

STEPS_PER_DAY = 48
USAGES = ("chauffage", "eclairage", "prises", "residu")
PROFILES = ("residentiel", "tertiaire")

# Attributs destinés aux modèles (tout le reste est réservé au diagnostic).
MODEL_FIELDS = ("values", "index", "S")
MODEL_META_COLUMNS = ("series_id", "level", "parent", "poste")

# Paramètres du générateur (spec H2 à H9, toutes déclarées).
SCALE_RANGE = {"residentiel": (10.0, 40.0), "tertiaire": (20.0, 80.0)}  # kW moyens annuels (H2)
HEAT_THRESHOLD = 15.0  # degC (H3)
HEAT_BASE = 0.25  # base faible du chauffage, en degC-équivalent
HEAT_UNOCC = 0.6  # facteur hors occupation (H3)
PLUG_BASE = 0.3  # base continue des prises/process (plateau tertiaire = 1)
WEEKEND_RES = 1.15  # H3
WEEKEND_TER = 0.3  # H3
RESID_FRAC = (0.05, 0.15)  # H5
RESID_PHI, RESID_SD = 0.7, 0.3  # H5 (P3) : AR(1) journalier du résidu (log)
NOISE_SIGMA = 0.10  # H7
TEMP_MEAN, TEMP_ANN_AMP, TEMP_DAY_AMP = 12.0, 8.0, 4.0  # H6
TEMP_COMMON_PHI, TEMP_COMMON_SD = 0.998, 3.0  # H6
TEMP_LOCAL_PHI, TEMP_LOCAL_SD = 0.99, 1.0  # H6
ABSENCE_RATE, ABSENCE_DAYS = 2.0, (1, 5)  # par an ; durée U{1..5} jours (H9)
PEAK_RATE, PEAK_HOURS, PEAK_MULT = 6.0, (2, 8), (1.3, 2.0)  # par an ; U{2..8} h ; U(1,3 ; 2,0) (H9)
DAYS_PER_YEAR = 365.25
FIRST_YEAR_DAYS = 365  # normalisation sur la première année (2025-05-01 -> 2026-04-30), P1


@dataclass
class HierData:
    """Hiérarchie générée. Voir le docstring du module pour ce qui est exposé aux modèles.

    - ``values`` : float64 [T, N] (ordre : postes, bâtiments, bas) ; ``index`` : DatetimeIndex
      (pas de 30 min) ; ``S`` : [N, n_bas], ses ``n_bas`` dernières lignes valent l'identité.
    - ``meta`` : colonnes ``series_id, level, parent, poste, profile, usage`` (``parent`` vaut ""
      pour un poste ; ``usage`` vaut "" hors niveau bas ; ``profile`` vaut "mixte" pour un poste).
    - ``temperature`` : float64 [T, n_postes] ; ``holidays`` : DatetimeIndex des jours fériés de la
      période ; ``events`` : journal des absences et pics (non exposé aux modèles).
    - ``params`` : tirages par bâtiment (``profile, scale, slope, r_res, share_chauffage,
      share_eclairage, share_prises``), pour le diagnostic et les tests (non exposé aux modèles).
    """

    values: np.ndarray
    index: pd.DatetimeIndex
    S: np.ndarray
    meta: pd.DataFrame
    temperature: np.ndarray
    holidays: pd.DatetimeIndex
    events: pd.DataFrame
    params: pd.DataFrame | None = None


def easter(year: int) -> date:
    """Dimanche de Pâques (calendrier grégorien) : algorithme anonyme de Meeus/Jones/Butcher."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month = (h + ell - 7 * m + 114) // 31
    day = (h + ell - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def french_holidays(start, end) -> pd.DatetimeIndex:
    """Jours fériés (art. L3133-1) dans ``[start, end)``, hors Alsace-Moselle."""
    start, end = pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize()
    days = []
    for year in range(start.year, end.year + 1):
        e = easter(year)
        days += [
            date(year, 1, 1),
            e + timedelta(days=1),  # lundi de Pâques
            date(year, 5, 1),
            date(year, 5, 8),
            e + timedelta(days=39),  # Ascension
            e + timedelta(days=50),  # lundi de Pentecôte
            date(year, 7, 14),
            date(year, 8, 15),
            date(year, 11, 1),
            date(year, 11, 11),
            date(year, 12, 25),
        ]
    out = pd.DatetimeIndex(sorted(pd.Timestamp(d) for d in days))
    return out[(out >= start) & (out < end)]


def _ar1(rng: np.random.Generator, n: int, phi: np.ndarray, sd: np.ndarray) -> np.ndarray:
    """AR(1) stationnaires indépendants en colonnes [n, k] : écart-type stationnaire ``sd``."""
    phi, sd = np.asarray(phi, dtype=float), np.asarray(sd, dtype=float)
    eps = rng.standard_normal((n, phi.size)) * (sd * np.sqrt(1.0 - phi**2))
    out = np.empty_like(eps)
    out[0] = rng.standard_normal(phi.size) * sd
    for t in range(1, n):
        out[t] = phi * out[t - 1] + eps[t]
    return out


def _draw_events(rng, n_bat, n_steps, n_days, steps_per_day=STEPS_PER_DAY):
    """Tire les absences et les pics (Poisson par bâtiment) ; renvoie le journal d'événements."""
    rows = []
    for kind, rate in (("absence", ABSENCE_RATE), ("pic", PEAK_RATE)):
        counts = rng.poisson(rate * n_days / DAYS_PER_YEAR, size=n_bat)
        bld = np.repeat(np.arange(n_bat), counts)
        n = bld.size
        start = rng.integers(0, n_steps, size=n)
        if kind == "absence":
            dur = rng.integers(ABSENCE_DAYS[0], ABSENCE_DAYS[1] + 1, size=n) * steps_per_day
            mult = np.full(n, np.nan)
        else:
            dur = rng.integers(PEAK_HOURS[0], PEAK_HOURS[1] + 1, size=n) * 2
            mult = rng.uniform(PEAK_MULT[0], PEAK_MULT[1], size=n)
        rows.append(pd.DataFrame({"bat": bld, "type": kind, "start_step": start,
                                  "duration_steps": dur, "multiplier": mult}))
    ev = pd.concat(rows, ignore_index=True)
    # fin tronquée à la fin de la période ; duration_steps = end_step - start_step (durée effective)
    ev["end_step"] = np.minimum(ev["start_step"] + ev["duration_steps"], n_steps)
    ev["duration_steps"] = ev["end_step"] - ev["start_step"]
    return ev.sort_values(["type", "bat", "start_step"], kind="stable").reset_index(drop=True)


def make_hierarchy(
    n_postes: int = 12,
    n_batiments: int = 6,
    start: str = "2025-05-01",
    n_days: int = 730,
    seed: int = 0,
) -> HierData:
    """Génère la hiérarchie poste -> bâtiment -> bas (H1 à H9), vectorisée sur le temps."""
    return _generate(n_postes, n_batiments, start, n_days, seed, noise=True)


def _generate(n_postes, n_batiments, start, n_days, seed, noise: bool) -> HierData:
    """Cœur du générateur. ``noise=False`` rend les valeurs avant bruit (vérifications de P1) ;
    le bruit est tiré en dernier, donc les autres tirages sont identiques à ``noise=True``."""
    P, nb = int(n_postes), int(n_batiments)
    B = P * nb
    n_bas = B * 4
    T = int(n_days) * STEPS_PER_DAY
    rng = np.random.default_rng(seed)

    index = pd.date_range(start, periods=T, freq="30min")
    end = index[-1] + pd.Timedelta(minutes=30)
    holidays = french_holidays(index[0], end)

    # --- Calendrier [T] ---
    hour = (index.hour + index.minute / 60.0).to_numpy()
    doyf = (index.dayofyear - 1 + hour / 24.0).to_numpy()
    is_hol = index.normalize().isin(holidays)
    off_day = (index.dayofweek.to_numpy() >= 5) | is_hol  # week-end ou férié = dimanche

    # --- Profils, échelles, paramètres par bâtiment (H2, H4, H3, H5) ---
    p_tert = rng.uniform(0.0, 1.0, size=P)
    poste_of_b = np.repeat(np.arange(P), nb)
    is_tert = rng.uniform(size=B) < p_tert[poste_of_b]
    scale = np.where(is_tert, rng.uniform(*SCALE_RANGE["tertiaire"], size=B),
                     rng.uniform(*SCALE_RANGE["residentiel"], size=B))
    slope = rng.uniform(0.5, 1.5, size=B)
    shares = rng.dirichlet([2.0, 2.0, 2.0], size=B)
    r_res = rng.uniform(*RESID_FRAC, size=B)

    # --- Événements (H9) ---
    ev = _draw_events(rng, B, T, n_days)
    absent = np.zeros((T, B), dtype=bool)
    peak = np.ones((T, B))
    for e in ev.itertuples(index=False):
        if e.type == "absence":
            absent[e.start_step:e.end_step, e.bat] = True
        else:
            seg = peak[e.start_step:e.end_step, e.bat]
            np.maximum(seg, e.multiplier, out=seg)
    present = ~absent

    # --- Température par poste (H6) ---
    # minimum le 15 janvier
    ann = TEMP_MEAN - TEMP_ANN_AMP * np.cos(2 * np.pi * (doyf - 14.0) / DAYS_PER_YEAR)
    dayc = -TEMP_DAY_AMP * np.cos(2 * np.pi * (hour - 5.0) / 24.0)  # min à 5 h
    ar = _ar1(rng, T, np.r_[TEMP_COMMON_PHI, np.full(P, TEMP_LOCAL_PHI)],
              np.r_[TEMP_COMMON_SD, np.full(P, TEMP_LOCAL_SD)])
    temperature = (ann + dayc)[:, None] + ar[:, :1] + ar[:, 1:]
    t_bld = temperature[:, poste_of_b]  # [T, B]

    # --- Occupation [T, B] ---
    occ_res = ((hour >= 6.0) & (hour < 23.0))[:, None]
    occ_ter = ((hour >= 8.0) & (hour < 18.0) & ~off_day)[:, None]
    occ = np.where(is_tert[None, :], occ_ter, occ_res) & present

    # Première année : toutes les moyennes de normalisation (P1) y sont calculées.
    first = np.asarray(index < index[0] + pd.Timedelta(days=FIRST_YEAR_DAYS))

    def unit_mean(x):
        """Divise chaque colonne par sa moyenne sur la première année."""
        return x / x[first].mean(axis=0)

    # --- Chauffage (H3, P1) : (base + a_b max(0, 15 - T)) * f_occ, renormalisé ---
    f_occ = HEAT_UNOCC + (1.0 - HEAT_UNOCC) * occ
    heat = unit_mean((HEAT_BASE + slope * np.maximum(0.0, HEAT_THRESHOLD - t_bld)) * f_occ)

    # --- Éclairage (H3) : durée du jour sinusoïdale, lever/coucher symétriques autour de 13 h ---
    # 8 h en décembre, 16 h en juin
    day_len = 12.0 - 4.0 * np.cos(2 * np.pi * (doyf - 354.0) / DAYS_PER_YEAR)
    sunrise, sunset = 13.0 - day_len / 2, 13.0 + day_len / 2
    light_res = ((hour >= 6.5) & (hour < 8.0) & (hour < sunrise)) | (
        (hour >= sunset) & (hour < 23.0)
    )
    light_ter = (hour >= 8.0) & (hour < 18.0) & ~off_day
    light_ter = light_ter * (1.0 - day_len / 24.0)
    light = np.where(is_tert[None, :], light_ter[:, None], light_res[:, None].astype(float))
    light = light * present
    light = unit_mean(light)

    # --- Prises / process (H3) ---
    daily_res = 0.4 * np.exp(-((hour - 8.0) ** 2) / 4.0) + 0.8 * np.exp(-((hour - 19.5) ** 2) / 6.0)
    prof_res = daily_res * np.where(off_day, WEEKEND_RES, 1.0)
    prof_ter = ((hour >= 8.0) & (hour < 18.0)) * np.where(off_day, WEEKEND_TER, 1.0)
    plug = PLUG_BASE + np.where(is_tert[None, :], prof_ter[:, None], prof_res[:, None]) * present
    plug = plug * peak
    plug = unit_mean(plug)

    # --- Résidu (H5) : AR(1) journalier lognormal propre ---
    xd = _ar1(rng, n_days, np.full(B, RESID_PHI), np.full(B, RESID_SD))
    resid = unit_mean(np.repeat(np.exp(xd - RESID_SD**2 / 2.0), STEPS_PER_DAY, axis=0))

    # --- Assemblage des sous-compteurs, bruit (H7) ---
    bas = np.stack(
        [
            heat * (shares[:, 0] * (1 - r_res) * scale),
            light * (shares[:, 1] * (1 - r_res) * scale),
            plug * (shares[:, 2] * (1 - r_res) * scale),
            resid * (r_res * scale),
        ],
        axis=2,
    )  # [T, B, 4]
    if noise:
        bas *= np.exp(NOISE_SIGMA * rng.standard_normal(bas.shape) - NOISE_SIGMA**2 / 2.0)
    bld_vals = bas.sum(axis=2)
    poste_vals = bld_vals.reshape(T, P, nb).sum(axis=2)
    values = np.concatenate([poste_vals, bld_vals, bas.reshape(T, n_bas)], axis=1)

    # --- Matrice S et métadonnées (H1) ---
    S = np.vstack([
        np.kron(np.eye(P), np.ones((1, nb * 4))),
        np.kron(np.eye(B), np.ones((1, 4))),
        np.eye(n_bas),
    ])
    prof_name = np.where(is_tert, "tertiaire", "residentiel")
    ids_p = [f"P{p:02d}" for p in range(P)]
    ids_b = [f"P{poste_of_b[b]:02d}-B{b % nb}" for b in range(B)]
    ids_u = [f"{ids_b[b]}-{u}" for b in range(B) for u in USAGES]
    meta = pd.DataFrame({
        "series_id": ids_p + ids_b + ids_u,
        "level": ["poste"] * P + ["batiment"] * B + ["bas"] * n_bas,
        "parent": [""] * P + [ids_p[p] for p in poste_of_b]
        + [ids_b[b] for b in range(B) for _ in USAGES],
        "poste": np.r_[np.arange(P), poste_of_b, np.repeat(poste_of_b, 4)],
        "profile": ["mixte"] * P + list(prof_name) + list(np.repeat(prof_name, 4)),
        "usage": [""] * (P + B) + list(USAGES) * B,
    })

    events = ev.assign(
        series_id=[ids_b[b] for b in ev["bat"]],
        poste=poste_of_b[ev["bat"].to_numpy()],
        start=index[ev["start_step"].to_numpy()],
        end=index[0] + pd.to_timedelta(ev["end_step"].to_numpy() * 30, unit="min"),  # fin exclue
    )[["series_id", "poste", "type", "start", "end", "duration_steps", "multiplier"]]

    params = pd.DataFrame({
        "series_id": ids_b, "profile": prof_name, "scale": scale, "slope": slope, "r_res": r_res,
        "share_chauffage": shares[:, 0], "share_eclairage": shares[:, 1],
        "share_prises": shares[:, 2],
    })
    return HierData(values=values, index=index, S=S, meta=meta, temperature=temperature,
                    holidays=holidays, events=events, params=params)
