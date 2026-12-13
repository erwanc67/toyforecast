"""Oracle de test : les baselines doivent retrouver leurs scores de référence, et le runner doit
produire des sorties complètes et reproductibles sur plusieurs configurations.

Si un changement modifie volontairement les scores de référence, régénérer
tests/reference_scores.json ET le justifier dans CHANGELOG.md.
"""

import csv
import json
from pathlib import Path

import pytest

from toyforecast.benchmark import run
from toyforecast.run_experiment import execute, load_config, main

REF = json.loads((Path(__file__).parent / "reference_scores.json").read_text())


@pytest.mark.parametrize("key", list(REF))
def test_baselines_match_reference(key):
    params = dict(kv.split("=") for kv in key.split(","))
    res = run(seed=int(params["seed"]), n_days=int(params["n_days"])).to_dict(orient="index")
    for model, scores in REF[key].items():
        for metric, value in scores.items():
            assert res[model][metric] == pytest.approx(value, abs=1e-4), (model, metric)


@pytest.mark.parametrize("n_days,seeds", [(20, [0]), (40, [0, 1, 2]), (90, [3, 4])])
def test_execute_several_configs(n_days, seeds):
    out = execute({"name": "t", "seeds": seeds, "n_days": n_days, "models": None})
    assert set(out["per_seed"]) == {str(s) for s in seeds}
    for scores in out["aggregate"].values():
        assert scores["nMAE"]["mean"] > 0
        assert (scores["nMAE"]["std"] is None) == (len(seeds) == 1)


def test_execute_is_reproducible():
    cfg = {"name": "t", "seeds": [0, 1], "n_days": 30, "models": None}
    assert execute(cfg) == execute(cfg)


def test_unknown_model_rejected():
    with pytest.raises(ValueError):
        run(n_days=20, models=["n_existe_pas"])


def test_config_validation(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"name": "x", "seeds": []}))
    with pytest.raises(ValueError):
        load_config(bad)


def test_runner_writes_outputs_and_registry(tmp_path, monkeypatch):
    monkeypatch.setenv("TOYFORECAST_ROOT", str(tmp_path))
    cfg = tmp_path / "c.json"
    cfg.write_text(json.dumps({"name": "t", "seeds": [0, 1], "n_days": 20, "models": None}))
    out = main(str(cfg))
    for f in ("config.json", "results.json", "meta.json"):
        assert (out / f).exists()
    meta = json.loads((out / "meta.json").read_text())
    assert {"commit", "dirty", "duration_s", "numpy", "pandas"} <= set(meta)
    rows = list(csv.DictReader((tmp_path / "experiments" / "registry.csv").open()))
    assert len(rows) == 1 and rows[0]["exp_id"] == meta["exp_id"]
