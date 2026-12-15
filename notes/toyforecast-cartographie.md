# Cartographie du dépôt toyforecast pour le programme tsfm-tiny-archi
- Question : qu'est-ce qui, dans le dépôt, est réutilisable pour le socle du cycle C1 (générateur hiérarchique, splits
  val-A / val-B, métriques par niveau, inférence, réconciliation, baselines, runner torch, journal de runs), qu'est-ce qui
  est à étendre, et qu'est-ce qui entre en conflit avec le plan ?
- Date : 2026-12-15 · Sous-agents : cartographe (lecture seule)
- Programme : `tsfm-tiny-archi`, cycle C0, commande 4/4

## Synthèse
- Le dépôt est **minimal** (≈ 350 lignes) : une série univariée, horizon J+1 (48 pas), une origine par jour, deux
  baselines ponctuelles (J-1, J-7), métriques MAE / RMSE / nMAE. Aucune hiérarchie, aucun quantile, pas de torch, pas de
  runs multiples par expérience.
- **Stratégie d'extension recommandée par le cartographe** : n'ajouter que du code nouveau à côté du chemin existant
  (`make_household_load`, `temporal_split`, `rolling_day_ahead`, `benchmark.run`, `METRICS`), car
  `tests/reference_scores.json` fige leurs sorties.
- **Conflits de règles** déjà anticipés par le plan (P9) : `data.md:10` (seul `make_household_load`), `data.md:13`
  (normalisation sur le train, à préciser pour la normalisation par instance), `compute.md:7` (extra `[tsfm]`).
  `compute.md:8` ne couvre pas `experiments/runs.csv` : à ajouter.
- **Points nouveaux, non couverts par le plan** : collision d'`exp_id` à la seconde près, registre couplé à `nMAE`,
  test de reproductibilité stricte incompatible avec torch non déterministe, durée maximale de la suite de tests (hook
  Stop, 120 s), `results/` non ignoré par git, installation de `[tsfm]` hors des permissions actuelles.

## Documentation technique (API, versions, pièges)
Hors objet (dépendances externes : commande 3/4). `pyproject.toml` : `requires-python >= 3.10`, `numpy >= 1.24`,
`pandas >= 2.0`, extra `dev` = pytest, ruff ; ruff line-length 100, règles E, F, I, B, UP, cible py310.

## Littérature
Hors objet.

## Dans le dépôt (réutilisable / à étendre)
### Code `src/toyforecast/`
| Élément | Interface et comportement | Tests | Réutilisable | À étendre | Conflit |
|---|---|---|---|---|---|
| `data.py:8` `STEPS_PER_DAY = 48` | Constante importée par models, benchmark, tests | — | Oui | m = 336 dérivé | Non |
| `data.py:11-46` `make_household_load(n_days=120, start="2025-01-01", seed=42, dr_events_per_month=4, dr_reduction=0.3)` | Une série à 30 min (l.26) ; profil à deux gaussiennes (8 h et 19,5 h, l.30), week-end ×1,15 (l.32) ; DR 18 h-20 h (l.41-42) ; écrêtage à 0 ; `default_rng(seed)` | `test_core.py:12`, `test_oracle.py:20` | Oui, **à ne pas modifier** | Nouveau générateur hiérarchique à côté (tableau pas × 372, S, métadonnées, température stockée, sommes exactes) | `data.md:10` en fait la seule source ; il fige `reference_scores.json` |
| `split.py:8-20` `temporal_split(df, val_frac=0.15, test_frac=0.15)` | Découpe fractionnelle contiguë par `iloc`, vérifie le tri et les fractions | `test_core.py:21`, `:28` | Oui (ancien chemin) | Nouvelles fonctions : bornes en dates (P6), val-A / val-B, origines multiples, règle origine + horizon ≤ fin du split | Seulement si modifié |
| `models.py` `SeasonalNaive` (l.20), `Persistence` (l.37), `WeeklyNaive` (l.44) | Contrat informel `fit(train)`, `predict(history, horizon) -> pd.Series` ; `predict` exige `len(history) >= season` et répète le dernier cycle (l.33) | `test_core.py:34`, `:41` | Logique J-1 / J-7 | Interface multi-séries et quantile (séries × horizon × quantiles), enrobage en quantiles dégénérés | Non |
| `models.py:51-54` `MODELS` | Instanciation sans argument (`cls()`, `benchmark.py:40`) | — | Oui | Fabrique paramétrée, modèles torch à import paresseux | Non |
| `metrics.py` `mae`, `rmse`, `nmae`, `METRICS` (l.9-34) | Index alignés exigés (`_aligned`, l.9) | `test_core.py:47` | Oui | WQL, MASE, NRMSE, moyennes géométriques, cohérence, erreur par pas, bootstrap, Holm : **nouveaux modules** (le cartographe suggère `metrics_hier.py`, `reconcile.py`, `stats.py`) | Non si `METRICS` reste inchangé |
| `benchmark.py:13-19` `rolling_day_ahead(model, series, test_start)` | Une origine par jour alignée sur minuit, horizon 48 en dur (l.18), historique `iloc[:start]` (pas de fuite) | `test_core.py:56` (anti-fuite) | Oui (ancien chemin) ; modèle pour un test anti-fuite multi-origines | Origines multiples, horizon paramétrable | Seulement si modifié |
| `benchmark.py:22-45` `run(...)` | Appelle `make_household_load` en dur (l.33) ; `fit` sur train+val (l.41) ; métriques arrondies à 4 décimales | `test_core.py:67`, `test_oracle.py:20`, `:43` | Oui (ancien chemin) | `run_hier` à côté | Seulement si modifié |
| `run_experiment.py` | `REQUIRED = {name, seeds, n_days}` (l.29) ; registre à 12 colonnes (l.30-33) ; `exp_id = AAAAmmjj-HHMMSS-<name>` avec `mkdir(exist_ok=False)` (l.84) ; `best_model` / `best_nMAE` codés sur `nMAE` (l.108, 121, 129-130) ; écrit config, results et meta (commit, dirty, versions) | `test_oracle.py:29`, `:38` (égalité stricte de deux `execute`), `:48`, `:55` | Squelette (config, meta, dirty, écritures) | Aiguillage par type d'expérience (champ `kind`), `experiments/runs.csv`, `device`, meta torch / CUDA | `REQUIRED` rigide ; registre lié à `nMAE` ; collision d'`exp_id` si plusieurs runs par seconde |

### Configs, tests, registre, packaging
- `configs/smoke.json` (seeds 0, 1, 2 ; 40 jours) et `configs/baselines.json` (seeds 0 à 4 ; 120 jours). Aucune config
  hiérarchique.
- `tests/reference_scores.json` : MAE / RMSE / nMAE des deux baselines, pour `seed=42,n_days=120` et `seed=7,n_days=60`,
  à `abs=1e-4`. D'après `test_oracle.py:1-6`, toute régénération doit être justifiée dans le CHANGELOG.
- `experiments/registry.csv` : en-tête seul. `experiments/runs.csv` n'existe pas. Changer l'en-tête du registre rendrait
  le CSV incohérent, car l'en-tête n'est écrit qu'à la création : `runs.csv` doit être un fichier séparé (déjà prévu, P9).
- `.gitignore` : `results/` n'est **pas** ignoré. Des sorties volumineuses (372 séries × 35 040 pas) seraient versionnées
  par défaut.
- Hooks : `ruff check --fix` après chaque édition d'un `.py` (une erreur bloque) ; au Stop, `pytest -q -x` avec un délai
  maximal de 120 s. Les permissions du projet n'autorisent que pytest, ruff et le runner : une installation
  `pip install -e ".[tsfm]"` passera par une demande d'autorisation.

### Hypothèses codées en dur
Une seule série (`benchmark.py:33-34`) ; pas de 30 min (`data.py:26`) ; saisons 48 et 336 (`models.py:48`) ;
horizon 48 (`benchmark.py:18`) ; une origine par jour à minuit (`benchmark.py:16`) ; fractions 70 / 15 / 15 ;
métrique de sélection du registre `nMAE` (`run_experiment.py:108`) ; sorties ponctuelles `pd.Series` ; la colonne `dr`
est générée mais jamais fournie aux modèles.

## Implications pour le protocole
1. **C1 n'ajoute que du code nouveau** : générateur, splits, métriques, inférence, réconciliation, `run_hier`, schéma de
   config. Les fonctions de l'ancien chemin et `tests/reference_scores.json` restent intacts (déjà exigé par le plan :
   « `tests/reference_scores.json` inchangé »).
2. **Mises à jour de règles (P9, accord déjà donné)** : `data.md:10` (générateur hiérarchique autorisé) ; `data.md:13`
   (normalisation par instance sur le contexte seul autorisée ; l'échelle du MASE est calculée sur le segment train) ;
   `compute.md:7` (extra `[tsfm]`). À ajouter : `compute.md:8` doit couvrir `experiments/runs.csv`.
3. **Points nouveaux à trancher dans la spec C1** (le cartographe les relève, le plan ne les traite pas) :
   - identifiant de run distinct de l'`exp_id`, pour éviter les collisions à la seconde ;
   - aiguillage du runner par type d'expérience, en gardant `REQUIRED`, `best_nMAE` et le registre pour l'ancien
     chemin ;
   - `test_execute_is_reproducible` ne vaut que pour les baselines ; il faut une règle de reproductibilité pour torch
     (seeds explicites, déterminisme CPU, tolérance) ;
   - suite de tests sous 120 s : petites tailles, `pytest.importorskip("torch")` ;
   - smoke run < 30 s : un smoke hiérarchique réduit (peu de postes et de jours), sans torch dans `smoke.json` ;
   - sort de `results/` et des données générées dans `.gitignore` ;
   - origines en début de split : au moins 7 jours d'historique (J-7, MASE m = 336). Le contexte de 336 pas remonte dans
     le split précédent, ce que le plan autorise.
4. **Documentation** : avec des quantiles dégénérés, le WQL des baselines se ramène à une fonction de la MAE (le
   cartographe écrit « le double de la MAE »). Ce rapport **dépend de la normalisation du WQL et doit être vérifié** dans
   la spec C1.

## Incertain / à vérifier
- Rapport exact entre WQL et MAE pour une prévision dégénérée : il dépend de la définition retenue (facteur 2 et
  normalisation par Σ|y|).
- Le cartographe n'a pas lu les notes ni le plan : ses suggestions de noms de modules sont indicatives.
- Le harnais a signalé dans le compte rendu un passage descriptif sur `.claude/settings.json` (hooks et permissions).
  C'est une simple description, sans instruction ni modification.

## Sources
Lecture du dépôt par le sous-agent `cartographe` (chemins et numéros de ligne ci-dessus), à l'état du commit `0a5d365`.
