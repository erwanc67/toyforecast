# Socle du benchmark : fev, GIFT-Eval ou maison
- Question : quel socle logiciel pour les tâches, les métriques, le stockage des prévisions et les tests statistiques
  du benchmark `tsfm-energy-bench` ?
- Date : 2026-12-16 · Sous-agent : doc-libs
- Programme : `tsfm-zeroshot-bench`, cycle C0, commande 4/5
- Niveau de preuve : documentation et code source des librairies (pas de mesure sur nos données).

## Synthèse
Recommandation du sous-agent : **option A, hybride**.
- Fait maison : définition des tâches, runner, stockage Parquet des prévisions brutes, génération SLURM avec reprise.
- Repris : un schéma de tâche calqué sur `fev.Task`, et des métriques de `fev` (version épinglée) ou de
  `utilsforecast.evaluate`.
- Librairies dédiées :
  - CRPS : `scoringrules` ;
  - test de Diebold-Mariano : `dieboldmariano` ;
  - correction de Holm : `statsmodels` ;
  - test de Friedman : `scipy` ;
  - post-hoc et diagramme CD : `scikit-posthocs` ;
  - bootstrap par blocs : `arch`.
- GIFT-Eval est écarté comme socle : c'est un jeu de données et un classement, pas un cadre d'évaluation extensible à
  nos tâches avec covariables.

## Documentation technique
| Brique | Version vue | Ce qu'elle apporte | Pièges |
|---|---|---|---|
| `fev` | 0.11.0 | `Task` (horizon, fenêtres, covariables connues), MASE, WQL, SQL ; classement par skill en moyenne géométrique, ratios bornés à [0,01 ; 100] | pas de CRPS, pas de sauvegarde des prévisions ; l'API change d'une version à l'autre (**épingler**) ; l'exécution par modèle via `uv run --with-requirements` entre en conflit avec `datasets~=2.17.1` exigé par `uni2ts` |
| `utilsforecast` | à vérifier | `evaluate` sur DataFrame long (MAE, RMSE, quantiles) | — |
| `scoringrules` | 0.12 | CRPS par échantillons ou par quantiles | exige Python ≥ 3,12 |
| `dieboldmariano` | 1.1.0 | `dm_test(..., harvey_correction=True)` (DM-HLN) | à adapter à la perte quantile ; à tester unitairement ; la docstring sur l'unilatéral prête à confusion |
| `statsmodels` | à vérifier | `multipletests(method='holm')` | la valeur par défaut est Holm-Šidák, il faut passer `'holm'` explicitement |
| `scipy.stats` | — | `friedmanchisquare` | peu fiable pour n ≤ 10 blocs (approximation χ²) ; c'est notre cas (blocs = datasets, M5) |
| `scikit-posthocs` | à vérifier | Nemenyi, diagramme CD | — |
| `arch` | à vérifier | `StationaryBootstrap`, `CircularBlockBootstrap` | licence NCSA ; passer `seed` explicitement |
| `mlforecast` | à vérifier | baselines entraînées | LightGBM n'est pas une dépendance de base, l'ajouter |
| `chronos-forecasting` | — | `Chronos2Pipeline.fit(finetune_mode="lora")` existe | utile pour un futur bras PEFT, hors zero-shot |

## Implications pour le protocole
1. Environnements isolés par famille de modèles (M9). Le runner commun lit les prévisions écrites en Parquet par
   chaque environnement plutôt que d'importer tous les modèles dans un même processus.
2. Le pivot reste le skill vs seasonal naive, calculé par nous. La formule du classement `fev` est rapportée en
   sensibilité.
3. Les tests DM et le bootstrap sont validés par des tests unitaires avec des cas connus avant toute analyse.
4. Le Friedman est déclaré de faible puissance (M5) ; les résultats par dataset sont toujours rapportés.

## Incertain / à vérifier
Versions de `utilsforecast`, `statsmodels`, `scikit-posthocs` et `arch` : à épingler lors de la spec C1. Comportement
exact de `dieboldmariano` sur des pertes non quadratiques.

## Sources
Documentation officielle et code source consultés par le sous-agent `doc-libs` le 2026-12-16 : dépôts et pages PyPI
de fev (autogluon/fev), GIFT-Eval (SalesforceAIResearch/gift-eval), scoringrules, dieboldmariano, statsmodels, scipy,
scikit-posthocs, arch, utilsforecast, mlforecast, chronos-forecasting.
