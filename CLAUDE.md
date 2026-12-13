# toyforecast — dépôt d'entraînement au pipeline d'agents

Petit package Python de prévision de charge électrique d'un foyer, sur **données synthétiques uniquement**.
Il sert de bac à sable pour le pipeline spec → implémentation → review avant de l'appliquer au vrai code de thèse.

## Structure
- `src/toyforecast/data.py` : génération de séries synthétiques (pas de 30 min, saisonnalités jour/semaine, événements DR).
- `src/toyforecast/split.py` : découpage **temporel** train/val/test (jamais aléatoire).
- `src/toyforecast/models.py` : modèles de prévision. Interface commune : `fit(train: pd.Series) -> self`, `predict(history: pd.Series, horizon: int) -> pd.Series`.
- `src/toyforecast/metrics.py` : MAE, RMSE, nMAE.
- `src/toyforecast/benchmark.py` : évalue tous les modèles sur le split test et renvoie un DataFrame de résultats.
- `tests/` : tests pytest. `specs/` : spécifications des tâches (une par fichier, voir `specs/_template.md`).

## Commandes
- Installer : `pip install -e ".[dev]"`
- Tests : `python -m pytest -q`
- Lint : `ruff check src tests`
- Benchmark : `python -m toyforecast.benchmark`

## Règles de méthodologie (non négociables)
- Aucune fuite d'information du futur : un modèle ne voit que des données strictement antérieures à l'instant prévu.
- Les splits sont temporels et contigus : train < val < test.
- Toute génération aléatoire passe par un `seed` explicite (défaut 42) ; résultats reproductibles.
- Toute nouvelle fonction publique a au moins un test.
- Les métriques sont calculées sur les mêmes instants pour tous les modèles.

## Règles de travail
- Si une exigence est manquante ou ambiguë, **poser la question à l'utilisateur** plutôt que deviner. Ne jamais remplir un trou en silence.
- Le travail se fait à partir d'une spec validée dans `specs/`. Ne pas élargir le périmètre au-delà de la spec.
- Environnement : CPU uniquement, pas de GPU. Les runs doivent rester courts (< 1 min).
- Dépendances : numpy, pandas uniquement (plus pytest/ruff en dev). Demander avant d'en ajouter une.
