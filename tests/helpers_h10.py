"""Mesures de H10 (spec c1-socle, §3) : utilisables par les tests de T1 et par le diagnostic T11.

Importer avec ``from helpers_h10 import h10_measures`` depuis ``tests/`` (pytest ajoute ce
dossier au chemin d'import). Les mesures ne lisent que le train (avant 2026-10-01).
"""

import itertools

import numpy as np
import pandas as pd

from toyforecast.hier_data import USAGES

TRAIN_END = pd.Timestamp("2026-10-01")  # train : 2025-05-01 -> 2026-09-30 inclus
H10_SEASONS = {"hiver": ("2025-12-01", "2026-03-01"), "ete": ("2025-06-01", "2025-09-01")}
H10_CORR, H10_SHARE_MAX, H10_CV_MIN, H10_CV_SHARE_MIN = 0.95, 0.10, 0.10, 0.90


def usage_rows(hd, usage):
    """Lignes de ``values`` des séries du bas d'un usage, dans l'ordre des bâtiments."""
    m = hd.meta
    return np.flatnonzero((m.level == "bas") & (m.usage == usage))


def building_rows(hd):
    return np.flatnonzero(hd.meta.level == "batiment")


def col_corr(a, b):
    """Corrélation de Pearson colonne à colonne de deux tableaux [t, k]."""
    a, b = a - a.mean(axis=0), b - b.mean(axis=0)
    return (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))


def h10_measures(hd):
    """Mesures de H10 par saison (pas de 30 min, séries normalisées par leur moyenne du train).

    Clés ``(saison, nature, détail)`` : ``a`` (paires d'usages frères), ``cv`` (H10 (c)),
    ``diag_parent`` et ``diag_parent_max`` (corrélation enfant/parent, diagnostic sans seuil),
    ``d_med``/``d_max``/``d_n`` (H10 (d)) et la part moyenne de l'éclairage par profil."""
    m = hd.meta
    bat = building_rows(hd)
    rows = {u: usage_rows(hd, u) for u in USAGES}
    mean = hd.values[hd.index < TRAIN_END].mean(axis=0)
    out = {}
    for season, (a, b) in H10_SEASONS.items():
        v = hd.values[(hd.index >= a) & (hd.index < b)] / mean
        par = v[:, bat]
        for u in USAGES:
            c = col_corr(v[:, rows[u]], par)
            r = v[:, rows[u]] / par
            cv = r.std(axis=0) / r.mean(axis=0)
            out[(season, "diag_parent", u)] = float((c > H10_CORR).mean())
            out[(season, "diag_parent_max", u)] = float(c.max())
            out[(season, "cv", u)] = float((cv > H10_CV_MIN).mean())
        for u1, u2 in itertools.combinations(USAGES, 2):
            out[(season, "a", f"{u1}/{u2}")] = float(
                (col_corr(v[:, rows[u1]], v[:, rows[u2]]) > H10_CORR).mean())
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
