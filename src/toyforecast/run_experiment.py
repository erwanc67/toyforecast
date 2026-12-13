"""Runner d'expériences : seul point d'entrée qui écrit dans results/ et experiments/registry.csv.

Usage : python -m toyforecast.run_experiment configs/<nom>.json

Chaque exécution crée results/<exp_id>/ avec :
- config.json  : copie exacte de la config utilisée
- results.json : scores par seed et agrégats (moyenne, écart-type) par modèle
- meta.json    : commit git, état du dépôt, versions, durée, date
et ajoute une ligne à experiments/registry.csv.
"""

from __future__ import annotations

import csv
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from .benchmark import run

REQUIRED = {"name", "seeds", "n_days"}
REGISTRY_FIELDS = [
    "exp_id", "date", "commit", "dirty", "config", "spec", "seeds", "n_days",
    "duration_s", "best_model", "best_nMAE", "results_path",
]


def _git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def load_config(path: str | Path) -> dict:
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    missing = REQUIRED - set(cfg)
    if missing:
        raise ValueError(f"config incomplète, champs manquants : {sorted(missing)}")
    if not cfg["seeds"]:
        raise ValueError("au moins une seed est requise")
    return cfg


def execute(cfg: dict) -> dict:
    """Lance le benchmark pour chaque seed et agrège. Ne touche pas au disque."""
    per_seed = {}
    for seed in cfg["seeds"]:
        res = run(
            seed=seed,
            n_days=cfg["n_days"],
            models=cfg.get("models"),
            val_frac=cfg.get("val_frac", 0.15),
            test_frac=cfg.get("test_frac", 0.15),
        )
        per_seed[str(seed)] = res.to_dict(orient="index")
    frames = [pd.DataFrame.from_dict(v, orient="index") for v in per_seed.values()]
    stacked = pd.concat(frames, keys=list(per_seed))
    grouped = stacked.groupby(level=1)
    std = grouped.std(ddof=1) if len(frames) > 1 else grouped.mean() * np.nan
    aggregate = {
        model: {m: {"mean": float(grouped.mean().loc[model, m]),
                    "std": None if pd.isna(std.loc[model, m]) else float(std.loc[model, m])}
                for m in stacked.columns}
        for model in grouped.mean().index
    }
    return {"per_seed": per_seed, "aggregate": aggregate}


def main(config_path: str) -> Path:
    cfg = load_config(config_path)
    root = Path(os.environ.get("TOYFORECAST_ROOT", "."))
    exp_id = f"{datetime.now():%Y%m%d-%H%M%S}-{cfg['name']}"
    out = root / "results" / exp_id
    out.mkdir(parents=True, exist_ok=False)

    t0 = time.perf_counter()
    results = execute(cfg)
    duration = round(time.perf_counter() - t0, 2)

    commit = _git("rev-parse", "--short", "HEAD")
    dirty = _git("status", "--porcelain") not in ("", "unknown")
    meta = {
        "exp_id": exp_id,
        "date": datetime.now().isoformat(timespec="seconds"),
        "commit": commit,
        "dirty": dirty,
        "duration_s": duration,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "platform": platform.platform(),
    }
    cfg_text = json.dumps(cfg, indent=2, ensure_ascii=False)
    (out / "config.json").write_text(cfg_text, encoding="utf-8")
    (out / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    best = min(results["aggregate"].items(), key=lambda kv: kv[1]["nMAE"]["mean"])
    registry = root / "experiments" / "registry.csv"
    registry.parent.mkdir(parents=True, exist_ok=True)
    new_file = not registry.exists()
    with registry.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=REGISTRY_FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({
            "exp_id": exp_id, "date": meta["date"], "commit": commit, "dirty": dirty,
            "config": str(config_path), "spec": cfg.get("spec", ""),
            "seeds": " ".join(map(str, cfg["seeds"])), "n_days": cfg["n_days"],
            "duration_s": duration, "best_model": best[0],
            "best_nMAE": round(best[1]["nMAE"]["mean"], 4), "results_path": str(out),
        })

    if dirty:
        print("ATTENTION : dépôt modifié non commité — résultat non rattaché à un commit propre.",
              file=sys.stderr)
    print(f"{exp_id} terminé en {duration}s -> {out}")
    for model, scores in results["aggregate"].items():
        m, s = scores["nMAE"]["mean"], scores["nMAE"]["std"]
        print(f"  {model:<20} nMAE = {m:.4f}" + (f" ± {s:.4f}" if s is not None else ""))
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage : python -m toyforecast.run_experiment configs/<nom>.json")
    main(sys.argv[1])
