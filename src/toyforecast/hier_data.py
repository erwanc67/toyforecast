"""Générateur hiérarchique de charges synthétiques (spec ``specs/c1-socle.md``, H1-H10, T1, v2).

Hiérarchie à 3 niveaux : poste -> bâtiment -> bas (3 sous-compteurs + 1 résidu).
Unités : kW ; pas de 30 min ; une seule seed pilote tout le tirage (``SeedSequence(seed).spawn``,
une source d'aléa par composante).

Ce que voient les modèles (D5)
------------------------------
``HierData.model_view()`` ne renvoie que ``values``, ``index``, ``S`` et les colonnes
``MODEL_META_COLUMNS`` de ``meta``. Les ``series_id`` sont opaques (``P00``, ``P00-B0``,
``P00-B0-U0`` à ``U3``) : l'usage n'apparaît que dans ``meta.usage``. L'ordre des 4 enfants est
permuté par bâtiment (source ``usage_order``) : le suffixe ne révèle pas l'usage. Température,
jours fériés, événements, ``params``, ``profile`` et ``usage`` sont des données de
**diagnostic** : aucun modèle ne doit les lire.

Constantes
----------
Toutes les constantes du tirage sont des noms en majuscules ci-dessous, avec l'hypothèse de la
spec qui les fixe (H3, H3bis, H3ter, H4, H5, H6, H6bis, H7bis, H9). H3ter : plancher d'éclairage
``LIGHT_FLOOR`` (aussi pendant absences et jours chômés), base des prises ``PLUG_BASE`` par profil,
parts ~ Dirichlet(30 m) avec m par profil (H4 révisé). Les tests les importent.

Normalisation (P1). La « première année » vaut les ``FIRST_YEAR_DAYS`` (365) jours à partir de
``start``, ou toute la période si elle est plus courte. Chaque forme (chauffage, éclairage,
prises/process, résidu), événements inclus, est divisée par sa moyenne sur la première année, puis
multipliée par part * (1 - r_res) * échelle (résidu : r_res * échelle). Avant les deux bruits de
H7bis, la moyenne du bâtiment sur la première année vaut donc exactement son échelle (vérifié avec
``_generate(..., noise=False)``). Si une forme est identiquement nulle sur la première année
(période très courte, bâtiment absent), elle reste nulle : pas de NaN.

Préfixe (D6). Tous les tirages sont faits dans l'ordre du temps, avec une source par composante :
``make_hierarchy(n_days=k)`` est exactement le préfixe de ``make_hierarchy(n_days=730)`` dès que
``k >= FIRST_YEAR_DAYS`` (en dessous, la normalisation porte sur une période plus courte, par la
règle de la première année). Un pic qui chevauche une absence est tronqué à son début (ou supprimé
s'il commence pendant l'absence) : la règle est causale, donc compatible avec le préfixe.
"""

from __future__ import annotations

import numbers
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd

STEPS_PER_DAY = 48
STEP_HOURS = 0.5  # durée d'un pas (30 min)
N_USAGES = 4  # chauffage, éclairage, prises/process, résidu
USAGES = ("chauffage", "eclairage", "prises", "residu")
PROFILES = ("residentiel", "tertiaire")

# Attributs destinés aux modèles (tout le reste est réservé au diagnostic).
MODEL_META_COLUMNS = ("series_id", "level", "parent", "poste")

DAYS_PER_YEAR = 365.25
FIRST_YEAR_DAYS = 365  # normalisation sur la première année (P1)

# --- H2 : profil et échelle (kW moyens sur la première année) ---
SCALE_RANGE = {"residentiel": (10.0, 40.0), "tertiaire": (20.0, 80.0)}
# H4 révisé par H3ter : parts ~ Dirichlet(kappa * m), m = (chauffage, éclairage, prises) par profil
DIRICHLET_KAPPA = 30.0
DIRICHLET_MEAN = {"residentiel": (0.45, 0.13, 0.42), "tertiaire": (0.35, 0.19, 0.46)}

# --- H3 : trois usages à formes distinctes ---
HEAT_BASE = 0.25  # base du chauffage, en degC-équivalent
HEAT_UNOCC = 0.6  # f_occ hors occupation
HEAT_SLOPE_RANGE = (0.5, 1.5)  # a_b ~ U(0,5 ; 1,5)
RES_OCC_HOURS = (6.0, 23.0)  # occupation résidentielle
TER_WORK_HOURS = (8.0, 18.0)  # heures ouvrées tertiaires
# L = 12 - 4 cos(2 pi (j - 354) / 365,25) : 8 h en décembre, 16 h en juin
DAYLEN_MEAN, DAYLEN_AMP, DAYLEN_PHASE_DAY = 12.0, 4.0, 354.0
SOLAR_NOON = 13.0  # lever et coucher symétriques autour de 13 h
LIGHT_RES_MORNING = (6.5, 8.0)  # éclairage résidentiel du matin (tant qu'il fait nuit)
LIGHT_RES_EVENING_END = 23.0  # éclairage résidentiel du soir : de la tombée de la nuit à 23 h
# H3ter : base continue des prises (plateau tertiaire = 1), par profil
PLUG_BASE = {"residentiel": 0.3, "tertiaire": 0.45}
# H3ter : plancher de l'éclairage : F + (1 - F) * fenêtre(t), aussi pendant absences et jours chômés
LIGHT_FLOOR = {"residentiel": 0.10, "tertiaire": 0.15}
PLUG_GAUSS_RES = ((0.4, 8.0, 4.0), (0.8, 19.5, 6.0))  # (amplitude, heure, dénominateur)
WEEKEND_RES = 1.15  # prises résidentielles, week-end et fériés (sur le profil)
WEEKEND_TER = 0.3  # prises tertiaires, week-end et fériés (sur le plateau seulement)

# --- H3bis : désynchronisation des usages ---
SHIFT_BLD_H = 1.0  # delta_b ~ U(-1 h, +1 h) par bâtiment
SHIFT_DAY_H = 0.5  # epsilon_{b,d} ~ U(-30 min, +30 min) par jour
RAMP_RANGE_H = (0.5, 1.0)  # durée des rampes par bâtiment : U(30, 60) min
LIGHT_PRE_MAX_H = 1.0  # tertiaire : l'éclairage commence de 0 à 1 h avant les prises
LIGHT_POST_MAX_H = 2.0  # et finit de 0 à 2 h après
LIGHT_DAY_INTENSITY = (0.6, 1.0)  # multiplicateur journalier de l'éclairage tertiaire

# --- H5 : résidu ---
RESID_FRAC = (0.05, 0.15)
RESID_PHI, RESID_SD = 0.7, 0.3  # AR(1) journalier lognormal (log)

# --- H6 : température par poste ---
TEMP_MEAN, TEMP_ANN_AMP, TEMP_DAY_AMP = 12.0, 8.0, 4.0
TEMP_MIN_DAY = 14.0  # minimum le 15 janvier (jour de l'année 0-indexé)
TEMP_MIN_HOUR = 5.0  # minimum journalier à 5 h
TEMP_COMMON_PHI, TEMP_COMMON_SD = 0.998, 3.0
TEMP_LOCAL_PHI, TEMP_LOCAL_SD = 0.99, 1.0

# --- H6bis : température du bâtiment, inertie, seuil ---
TEMP_BLD_PHI, TEMP_BLD_SD = 0.99, 0.5
TAU_RANGE_H = (2.0, 12.0)  # constante de temps du filtre exponentiel, par bâtiment
HEAT_THRESHOLD_RANGE = (13.0, 18.0)  # seuil de chauffage, par bâtiment

# --- H7bis : bruits ---
NOISE_DAY_PHI, NOISE_DAY_SD = 0.8, 0.15  # AR(1) multiplicatif journalier par série du bas (log)
NOISE_STEP_PHI, NOISE_STEP_SD = 0.9, 0.10  # AR(1) lognormal au pas de 30 min par série du bas

# --- H9 : événements rares ---
ABSENCE_RATE, ABSENCE_DAYS = 2.0, (1, 5)  # par an ; durée U{1..5} jours
PEAK_RATE, PEAK_HOURS, PEAK_MULT = 6.0, (2, 8), (1.3, 2.0)  # par an ; U{2..8} h ; U(1,3 ; 2,0)
MAX_EVENTS_PER_DAY = 3  # Poisson par jour tronqué à 3 (probabilité de dépassement ~ 1e-9)

# Une source d'aléa par composante. Toujours **ajouter en fin** : ``SeedSequence.spawn`` donne au
# i-ème enfant la clé (i,), indépendamment du nombre d'enfants : les flux existants sont inchangés.
_COMPONENTS = ("struct", "events", "temp", "tbat", "shift", "light", "resid", "nday", "nstep",
               "usage_order")


@dataclass
class ModelView:
    """Ce qui est exposé aux modèles : ``values``, ``index``, ``S`` et ``meta`` restreinte."""

    values: np.ndarray
    index: pd.DatetimeIndex
    S: np.ndarray
    meta: pd.DataFrame


@dataclass
class HierData:
    """Hiérarchie générée. Voir le docstring du module pour ce qui est exposé aux modèles.

    - ``values`` : float64 [T, N] (ordre : postes, bâtiments, bas) ; ``index`` : DatetimeIndex
      (pas de 30 min) ; ``S`` : [N, n_bas], ses ``n_bas`` dernières lignes valent l'identité.
    - ``meta`` : colonnes ``series_id, level, parent, poste, profile, usage`` (``parent`` vaut ""
      pour un poste ; ``usage`` vaut "" hors niveau bas ; ``profile`` vaut "mixte" pour un poste).
    - ``temperature`` : float64 [T, n_postes] ; ``holidays`` : DatetimeIndex des jours fériés ;
      ``events`` : journal des absences et pics.
    - ``params`` (diagnostic) : dict ``{"batiment": DataFrame des tirages par bâtiment (dont
      ``usage_U0``..``usage_U3`` : l'usage de chaque suffixe), "t_bat": T_b [T, B], "t_filtree":
      température filtrée du chauffage [T, B], "shift_day_h": décalage journalier [jours, B],
      "light_mult": intensité journalière de l'éclairage tertiaire [jours, B]}``.
    """

    values: np.ndarray
    index: pd.DatetimeIndex
    S: np.ndarray
    meta: pd.DataFrame
    temperature: np.ndarray
    holidays: pd.DatetimeIndex
    events: pd.DataFrame
    params: dict | None = None

    def model_view(self) -> ModelView:
        """Seule vue destinée aux modèles (D5) : aucun champ de diagnostic. ``values`` et ``S`` sont
        des copies en lecture seule : aucun tampon n'est partagé avec ``HierData``."""
        values, S = self.values.copy(), self.S.copy()
        values.setflags(write=False)
        S.setflags(write=False)
        return ModelView(values=values, index=self.index.copy(), S=S,
                         meta=self.meta.loc[:, list(MODEL_META_COLUMNS)].copy())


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
    """Jours fériés (art. L3133-1) dans ``[start, end)``, hors Alsace-Moselle (H8)."""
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


def _ar1(rng: np.random.Generator, n: int, phi, sd) -> np.ndarray:
    """AR(1) stationnaires indépendants en colonnes [n, k] (écart-type stationnaire ``sd``).

    L'état initial est tiré avant les innovations, dans l'ordre du temps : la sortie pour ``n``
    est le préfixe de la sortie pour ``n' > n``."""
    phi = np.atleast_1d(np.asarray(phi, dtype=float))
    sd = np.broadcast_to(np.asarray(sd, dtype=float), phi.shape)
    out = np.empty((n, phi.size))
    out[0] = rng.standard_normal(phi.size) * sd
    eps = rng.standard_normal((n - 1, phi.size)) * (sd * np.sqrt(1.0 - phi**2))
    for t in range(1, n):
        np.multiply(out[t - 1], phi, out=out[t])
        out[t] += eps[t - 1]
    return out


def _check_int(name, value, minimum=1):
    """Valide un entier (``numbers.Integral``, hors booléen) >= ``minimum`` ; ``ValueError`` sinon.
    Renvoie un ``int`` Python (les entiers numpy sont acceptés)."""
    if isinstance(value, bool) or not isinstance(value, numbers.Integral) or value < minimum:
        raise ValueError(f"{name} doit être un entier >= {minimum} (reçu {value!r})")
    return int(value)


def _draw_events(ss: np.random.SeedSequence, n_days: int, n_bat: int) -> pd.DataFrame:
    """Absences et pics (H9). Tirés **par jour** : une source par grandeur, forme [jours, bât, 3],
    donc le journal d'une période courte est le préfixe de celui d'une période longue.

    Colonnes : ``bat, type, start_step, end_step, duration_steps, multiplier``. Un événement tronqué
    en fin de période a ``duration_steps = end_step - start_step`` (D6). Un pic qui commence pendant
    une absence du même bâtiment est supprimé ; un pic qui en chevauche une est tronqué à son début.
    """
    n_steps = n_days * STEPS_PER_DAY
    names = ("abs_count", "abs_start", "abs_dur", "pk_count", "pk_start", "pk_dur", "pk_mult")
    g = {n: np.random.default_rng(c) for n, c in zip(names, ss.spawn(len(names)), strict=True)}
    shape = (n_days, n_bat, MAX_EVENTS_PER_DAY)
    rows = []
    for kind, rate, pre in (("absence", ABSENCE_RATE, "abs"), ("pic", PEAK_RATE, "pk")):
        count = np.minimum(g[pre + "_count"].poisson(rate / DAYS_PER_YEAR, size=(n_days, n_bat)),
                           MAX_EVENTS_PER_DAY)
        offset = g[pre + "_start"].integers(0, STEPS_PER_DAY, size=shape)
        if kind == "absence":
            dur = g["abs_dur"].integers(ABSENCE_DAYS[0], ABSENCE_DAYS[1] + 1,
                                        size=shape) * STEPS_PER_DAY
        else:
            dur = g["pk_dur"].integers(PEAK_HOURS[0], PEAK_HOURS[1] + 1,
                                       size=shape) * round(1 / STEP_HOURS)
        mult = g["pk_mult"].uniform(PEAK_MULT[0], PEAK_MULT[1], size=shape) \
            if kind == "pic" else None
        slots = np.arange(MAX_EVENTS_PER_DAY)[None, None, :]
        day, bat, slot = np.nonzero(count[:, :, None] > slots)
        rows.append(pd.DataFrame({
            "bat": bat, "type": kind,
            "start_step": day * STEPS_PER_DAY + offset[day, bat, slot],
            "duration_steps": dur[day, bat, slot],
            "multiplier": mult[day, bat, slot] if mult is not None else np.nan,
        }))
    ev = pd.concat(rows, ignore_index=True)
    ev["end_step"] = np.minimum(ev["start_step"] + ev["duration_steps"], n_steps)
    return _resolve_peaks(ev)


def _resolve_peaks(ev: pd.DataFrame) -> pd.DataFrame:
    """Règle causale « aucun pic pendant une absence » (D6). Un pic qui commence pendant une
    absence du même bâtiment est supprimé ; un pic qui en chevauche une est tronqué au **début de
    la première absence chevauchée** (le plus petit début). Colonnes requises : ``bat, type,
    start_step, end_step, multiplier``. Renvoie le journal trié, avec ``duration_steps =
    end_step - start_step``."""
    ev = ev.copy()
    ab = ev[ev.type == "absence"]
    by_bat = {b: list(zip(d.start_step, d.end_step, strict=True)) for b, d in ab.groupby("bat")}
    keep = np.ones(len(ev), dtype=bool)
    for i, e in enumerate(ev.itertuples(index=False)):
        if e.type != "pic":
            continue
        cut = e.end_step
        for a0, a1 in by_bat.get(e.bat, ()):
            if a0 <= e.start_step < a1:
                keep[i] = False
                break
            if e.start_step < a0 < cut:
                cut = a0  # plus petit début d'absence chevauchée
        else:
            ev.iloc[i, ev.columns.get_loc("end_step")] = cut
    ev = ev[keep].copy()
    ev["duration_steps"] = ev["end_step"] - ev["start_step"]
    return ev.sort_values(["type", "bat", "start_step"], kind="stable").reset_index(drop=True)


def _event_masks(ev: pd.DataFrame, n_steps: int, n_bat: int):
    """Masque d'absence [T, B] (bool) et multiplicateur de pic [T, B] (1 hors pic). Deux pics qui se
    chevauchent : le plus grand multiplicateur s'applique (H9, D6)."""
    absent = np.zeros((n_steps, n_bat), dtype=bool)
    peak = np.ones((n_steps, n_bat))
    for e in ev.itertuples(index=False):
        if e.type == "absence":
            absent[e.start_step:e.end_step, e.bat] = True
        else:
            seg = peak[e.start_step:e.end_step, e.bat]
            np.maximum(seg, e.multiplier, out=seg)
    return absent, peak


def make_hierarchy(
    n_postes: int = 12,
    n_batiments: int = 6,
    start: str = "2025-05-01",
    n_days: int = 730,
    seed: int = 0,
) -> HierData:
    """Génère la hiérarchie poste -> bâtiment -> bas (H1 à H9, v2).

    ``n_postes`` x ``n_batiments`` bâtiments, 4 séries du bas par bâtiment. ``start`` doit être à
    minuit ; ``n_days >= 7``. ``ValueError`` sinon. La « première année » de la normalisation (P1)
    vaut les 365 jours à partir de ``start``, ou toute la période si elle est plus courte.
    """
    return _generate(n_postes, n_batiments, start, n_days, seed, noise=True)


def _generate(n_postes, n_batiments, start, n_days, seed, noise: bool) -> HierData:
    """Cœur du générateur. ``noise=False`` supprime les deux bruits de H7bis (et eux seuls) :
    ``params`` et ``events`` sont identiques à ceux de ``noise=True``."""
    P = _check_int("n_postes", n_postes)
    nb = _check_int("n_batiments", n_batiments)
    D = _check_int("n_days", n_days, 7)
    seed = _check_int("seed", seed, 0)  # SeedSequence refuse les graines négatives
    try:
        t0 = pd.Timestamp(start)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"start illisible : {start!r}") from exc
    if pd.isna(t0) or t0 != t0.normalize():
        raise ValueError(f"start doit être à minuit (reçu {start!r})")
    B = P * nb
    n_bas = B * N_USAGES
    T = D * STEPS_PER_DAY
    ss = dict(zip(_COMPONENTS, np.random.SeedSequence(seed).spawn(len(_COMPONENTS)), strict=True))
    rng = {k: np.random.default_rng(v) for k, v in ss.items() if k != "events"}

    index = pd.date_range(t0, periods=T, freq="30min")
    holidays = french_holidays(index[0], index[-1] + pd.Timedelta(minutes=30))

    # --- Calendrier ---
    days = index[::STEPS_PER_DAY]
    off_day = ((days.dayofweek.to_numpy() >= 5) | days.isin(holidays))[:, None, None]  # [D,1,1]
    hour = (np.arange(STEPS_PER_DAY) * STEP_HOURS)[None, :, None]  # [1,48,1]
    doy_day = (days.dayofyear.to_numpy() - 1.0 + 0.5)[:, None, None]
    doy_step = np.repeat(days.dayofyear.to_numpy() - 1.0, STEPS_PER_DAY) \
        + np.tile(np.arange(STEPS_PER_DAY) * STEP_HOURS, D) / 24.0
    day_len = DAYLEN_MEAN - DAYLEN_AMP * np.cos(
        2 * np.pi * (doy_day - DAYLEN_PHASE_DAY) / DAYS_PER_YEAR)  # [D,1,1]

    # --- Tirages par bâtiment (H2, H3, H3bis, H4, H5, H6bis) ---
    r = rng["struct"]
    p_tert = r.uniform(0.0, 1.0, size=P)
    poste_of_b = np.repeat(np.arange(P), nb)
    is_tert = r.uniform(size=B) < p_tert[poste_of_b]
    u_scale = r.uniform(size=B)
    lo = np.where(is_tert, SCALE_RANGE["tertiaire"][0], SCALE_RANGE["residentiel"][0])
    hi = np.where(is_tert, SCALE_RANGE["tertiaire"][1], SCALE_RANGE["residentiel"][1])
    scale = lo + (hi - lo) * u_scale
    slope = r.uniform(*HEAT_SLOPE_RANGE, size=B)
    sh_res = r.dirichlet(np.array(DIRICHLET_MEAN["residentiel"]) * DIRICHLET_KAPPA, size=B)
    sh_ter = r.dirichlet(np.array(DIRICHLET_MEAN["tertiaire"]) * DIRICHLET_KAPPA, size=B)
    shares = np.where(is_tert[:, None], sh_ter, sh_res)
    plug_base = np.where(is_tert, PLUG_BASE["tertiaire"], PLUG_BASE["residentiel"])
    light_floor = np.where(is_tert, LIGHT_FLOOR["tertiaire"], LIGHT_FLOOR["residentiel"])
    r_res = r.uniform(*RESID_FRAC, size=B)
    delta = r.uniform(-SHIFT_BLD_H, SHIFT_BLD_H, size=B)
    ramp = r.uniform(*RAMP_RANGE_H, size=B)
    thr = r.uniform(*HEAT_THRESHOLD_RANGE, size=B)
    tau = r.uniform(*TAU_RANGE_H, size=B)
    pre = r.uniform(0.0, LIGHT_PRE_MAX_H, size=B)
    post = r.uniform(0.0, LIGHT_POST_MAX_H, size=B)

    # --- Événements (H9) ---
    ev = _draw_events(ss["events"], D, B)
    absent, peak = _event_masks(ev, T, B)
    present = (~absent).astype(float).reshape(D, STEPS_PER_DAY, B)

    # --- Températures (H6, H6bis) ---
    ann = TEMP_MEAN - TEMP_ANN_AMP * np.cos(2 * np.pi * (doy_step - TEMP_MIN_DAY) / DAYS_PER_YEAR)
    dayc = -TEMP_DAY_AMP * np.cos(2 * np.pi * (np.tile(np.arange(STEPS_PER_DAY) * STEP_HOURS, D)
                                               - TEMP_MIN_HOUR) / 24.0)
    ar = _ar1(rng["temp"], T, np.r_[TEMP_COMMON_PHI, np.full(P, TEMP_LOCAL_PHI)],
              np.r_[TEMP_COMMON_SD, np.full(P, TEMP_LOCAL_SD)])
    temperature = (ann + dayc)[:, None] + ar[:, :1] + ar[:, 1:]
    t_bat = temperature[:, poste_of_b] + _ar1(rng["tbat"], T, TEMP_BLD_PHI * np.ones(B),
                                              TEMP_BLD_SD)
    keep_t = np.exp(-STEP_HOURS / tau)  # filtre exponentiel, pas de 0,5 h
    t_filt = np.empty_like(t_bat)
    t_filt[0] = t_bat[0]
    for t in range(1, T):
        np.multiply(t_filt[t - 1], keep_t, out=t_filt[t])
        t_filt[t] += (1.0 - keep_t) * t_bat[t]

    # --- Fenêtres horaires désynchronisées (H3bis) : décalage bâtiment + jour, rampes ---
    eps_day = rng["shift"].uniform(-SHIFT_DAY_H, SHIFT_DAY_H, size=(D, B))
    shift = (delta[None, :] + eps_day)[:, None, :]  # [D,1,B]
    w = ramp[None, None, :]

    def trap(a, b):
        """Fenêtre [a, b] (heures, ``a``/``b`` broadcastables) à rampes linéaires de durée ``w``."""
        return np.clip((hour - a) / w, 0.0, 1.0) * np.clip((b - hour) / w, 0.0, 1.0)

    tert = is_tert[None, None, :]
    workday = (~off_day).astype(float)
    nf = min(FIRST_YEAR_DAYS, D) * STEPS_PER_DAY

    def unit_mean(x):
        """Divise chaque colonne [T,B] par sa moyenne sur la première année (0 reste 0)."""
        m = x[:nf].mean(axis=0)
        return x / np.where(m > 0.0, m, 1.0)

    # --- Chauffage (H3, H6bis) : (base + a_b max(0, seuil_b - T filtrée)) * f_occ ---
    occ = np.where(tert, trap(TER_WORK_HOURS[0] + shift, TER_WORK_HOURS[1] + shift) * workday,
                   trap(RES_OCC_HOURS[0] + shift, RES_OCC_HOURS[1] + shift)) * present
    f_occ = HEAT_UNOCC + (1.0 - HEAT_UNOCC) * occ
    heat_raw = (HEAT_BASE + slope * np.maximum(0.0, thr - t_filt)).reshape(D, STEPS_PER_DAY, B)
    heat = unit_mean((heat_raw * f_occ).reshape(T, B))

    # --- Éclairage (H3, H3bis) ---
    sunrise = SOLAR_NOON - day_len / 2.0
    sunset = SOLAR_NOON + day_len / 2.0
    morning = trap(LIGHT_RES_MORNING[0] + shift, np.minimum(LIGHT_RES_MORNING[1], sunrise) + shift)
    evening = trap(sunset + shift, LIGHT_RES_EVENING_END + shift)
    light_res = np.maximum(morning, evening)
    mult_day = rng["light"].uniform(*LIGHT_DAY_INTENSITY, size=(D, B))[:, None, :]
    light_ter = (trap(TER_WORK_HOURS[0] + shift - pre, TER_WORK_HOURS[1] + shift + post)
                 * workday * (1.0 - day_len / 24.0) * mult_day)
    window = np.where(tert, light_ter, light_res) * present
    lf = light_floor[None, None, :]
    light = unit_mean((lf + (1.0 - lf) * window).reshape(T, B))

    # --- Prises / process (H3, H3bis) ---
    prof_res = sum(a * np.exp(-((hour - c - shift) ** 2) / s) for a, c, s in PLUG_GAUSS_RES)
    prof_res = prof_res * np.where(off_day, WEEKEND_RES, 1.0)
    prof_ter = trap(TER_WORK_HOURS[0] + shift, TER_WORK_HOURS[1] + shift) \
        * np.where(off_day, WEEKEND_TER, 1.0)
    pb = plug_base[None, None, :]
    plug = (pb + np.where(tert, prof_ter, prof_res) * present).reshape(T, B) * peak
    plug = unit_mean(plug)

    # --- Résidu (H5, H7bis) : AR(1) journalier lognormal, interpolé entre milieux de journée ---
    xd = _ar1(rng["resid"], D + 1, RESID_PHI * np.ones(B), RESID_SD)
    fac = np.exp(xd - RESID_SD**2 / 2.0)
    pos = (np.arange(T) + 0.5) / STEPS_PER_DAY - 0.5  # milieu du jour d : position d
    i0 = np.floor(pos).astype(int)
    wgt = (pos - i0)[:, None]
    resid = unit_mean(fac[np.maximum(i0, 0)] * (1.0 - wgt) + fac[i0 + 1] * wgt)

    # --- Assemblage des sous-compteurs ---
    bas = np.empty((T, B, N_USAGES))
    bas[:, :, 0] = heat * (shares[:, 0] * (1 - r_res) * scale)
    bas[:, :, 1] = light * (shares[:, 1] * (1 - r_res) * scale)
    bas[:, :, 2] = plug * (shares[:, 2] * (1 - r_res) * scale)
    bas[:, :, 3] = resid * (r_res * scale)
    # Ordre des 4 enfants permuté par bâtiment (D5, identifiants opaques) : order[b, k] = usage
    # placé en colonne k du bâtiment b. Correspondance lisible seulement dans meta.usage et params.
    order = np.argsort(rng["usage_order"].random((B, N_USAGES)), axis=1)
    bas = np.take_along_axis(bas, order[None, :, :], axis=2).reshape(T, n_bas)
    if noise:
        xn = _ar1(rng["nday"], D, NOISE_DAY_PHI * np.ones(n_bas), NOISE_DAY_SD)
        day_fac = np.exp(xn - NOISE_DAY_SD**2 / 2.0)
        bas = (bas.reshape(D, STEPS_PER_DAY, n_bas) * day_fac[:, None, :]).reshape(T, n_bas)
        yn = _ar1(rng["nstep"], T, NOISE_STEP_PHI * np.ones(n_bas), NOISE_STEP_SD)
        yn -= NOISE_STEP_SD**2 / 2.0
        np.exp(yn, out=yn)
        bas *= yn
        del yn
    bas3 = bas.reshape(T, B, N_USAGES)
    bld_vals = bas3.sum(axis=2)
    poste_vals = bld_vals.reshape(T, P, nb).sum(axis=2)
    values = np.concatenate([poste_vals, bld_vals, bas], axis=1)

    # --- Matrice S et métadonnées (H1) ---
    S = np.vstack([
        np.kron(np.eye(P), np.ones((1, nb * N_USAGES))),
        np.kron(np.eye(B), np.ones((1, N_USAGES))),
        np.eye(n_bas),
    ])
    prof_name = np.where(is_tert, "tertiaire", "residentiel")
    ids_p = [f"P{p:02d}" for p in range(P)]
    ids_b = [f"P{poste_of_b[b]:02d}-B{b % nb}" for b in range(B)]
    ids_u = [f"{ids_b[b]}-U{u}" for b in range(B) for u in range(N_USAGES)]
    meta = pd.DataFrame({
        "series_id": ids_p + ids_b + ids_u,
        "level": ["poste"] * P + ["batiment"] * B + ["bas"] * n_bas,
        "parent": [""] * P + [ids_p[p] for p in poste_of_b] + [ids_b[b] for b in range(B)
                                                              for _ in range(N_USAGES)],
        "poste": np.r_[np.arange(P), poste_of_b, np.repeat(poste_of_b, N_USAGES)],
        "profile": ["mixte"] * P + list(prof_name) + list(np.repeat(prof_name, N_USAGES)),
        "usage": [""] * (P + B) + np.array(USAGES)[order].ravel().tolist(),
    })

    events = ev.assign(
        series_id=[ids_b[b] for b in ev["bat"]],
        poste=poste_of_b[ev["bat"].to_numpy()],
        start=index[ev["start_step"].to_numpy()],
        end=index[0] + pd.to_timedelta(ev["end_step"].to_numpy() * 30, unit="min"),  # fin exclue
    )[["series_id", "poste", "type", "start", "end", "start_step", "end_step", "duration_steps",
       "multiplier"]]

    batiment = pd.DataFrame({
        "series_id": ids_b, "profile": prof_name, "scale": scale, "slope": slope, "r_res": r_res,
        "share_chauffage": shares[:, 0], "share_eclairage": shares[:, 1],
        "share_prises": shares[:, 2], "plug_base": plug_base, "light_floor": light_floor,
        "shift_h": delta, "ramp_h": ramp, "threshold": thr,
        "tau_h": tau, "light_pre_h": pre, "light_post_h": post,
        **{f"usage_U{k}": np.array(USAGES)[order[:, k]].tolist() for k in range(N_USAGES)},
    })
    params = {"batiment": batiment, "t_bat": t_bat, "t_filtree": t_filt,
              "shift_day_h": eps_day, "light_mult": mult_day[:, 0, :]}
    return HierData(values=values, index=index, S=S, meta=meta, temperature=temperature,
                    holidays=holidays, events=events, params=params)
