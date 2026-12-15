# Fiches techniques des modèles du benchmark B
- Question : pour chaque modèle de B (Chronos-2, TimesFM-3, Toto-2.0 4m / 22m / 313m, TTM-r2, Moirai 2.0, TiRex,
  LightGBM) : version, paramètres, licence des poids et du code, paquet et Python requis, support CPU, sortie quantile,
  mode groupé, contexte et taille de patch, horizon en une passe. **Priorité** : la licence des poids de TimesFM-3.
- Date : 2026-12-15 · Sous-agents : doc-libs (sources primaires seulement : fiches et API HF, dépôts GitHub, PyPI JSON,
  blog Google ; rien n'a été installé)
- Programme : `tsfm-tiny-archi`, cycle C0, commande 3/4 (liste B à confirmer)

## Synthèse
- **TimesFM-3 : usage autorisé pour notre recherche.**
  - Le code est sous Apache-2.0. Les poids `google/timesfm-3.0-pytorch` sont sous **TimesFM Non-Commercial License
    v1.0**, qui autorise « testing, evaluation, or research not tied to commercial gain, production deployment, or
    revenue generation ».
  - Deux interdits : **aucune redistribution** des poids ou d'un dérivé (fine-tuning compris), **aucun usage en
    production**.
  - La contradiction entre sources secondaires s'explique ainsi : les poids étaient sous Apache-2.0 jusqu'à la v2.5, et
    la métadonnée PyPI (Apache-2.0) ne porte que sur le code.
- **Licences permissives** : Chronos-2, Toto-2.0, TTM-r2 (Apache-2.0) et LightGBM (MIT). Moirai 2.0 est sous CC BY-NC
  4.0 (recherche seulement), TiRex sous la NXAI Community License. Aucune ne bloque notre usage.
- **Deux blocages pratiques** :
  - **Moirai 2.0** (`uni2ts` 2.0.0) **ne s'installe pas sous Python 3.13** : il impose `torch<2.5` et `numpy~=1.26.0`,
    qui n'ont pas de roue cp313.
  - **TTM-r2** n'a **aucune variante à contexte 336** et ne produit **pas de quantiles** en zero-shot (sortie
    ponctuelle).
- **Faits nouveaux** :
  - **Chronos-3** est publié depuis le 04/12/2026 (chronos-forecasting 3.0.0) et Amazon le recommande à la place de
    ses prédécesseurs.
  - **TiRex-2**, une version multivariée, existe.
  - Des modèles **TTM r3** (« research-use-models ») apparaissent dans `get_model`.

  Aucun de ces modèles n'a été exploré.
- **Aucun coût CPU officiel** n'est publié pour aucun modèle (les latences de Toto sont mesurées sur A100). Le coût
  devra être mesuré en C1, comme prévu.

## Documentation technique (API, versions, pièges)
### Tableau récapitulatif
| Modèle | Poids (date HF) | Params | Licence poids / code | pip (version) | Python 3.13 | 9 quantiles 0,1…0,9 | Patch ; 336 multiple ? | 48 en une passe ? | Mode groupé |
|---|---|---|---|---|---|---|---|---|---|
| TimesFM-3 | `google/timesfm-3.0-pytorch` (créé 24/08/2026) | 330 M (blog) | TimesFM Non-Commercial v1.0 / Apache-2.0 | `timesfm[torch]` 3.0.2 (09/09/2026), module `timesfm3` | oui d'après les bornes | oui, natif | entrée 32, sortie 64 ; non : 336 → 352, padding à gauche par zéros masqués | oui (64 puis troncature) | attention entre variables, **≤ 32 variables par passe** |
| Chronos-2 | `amazon/chronos-2` (créé 30/10/2025) | 120 M | Apache-2.0 / Apache-2.0 | `chronos-forecasting` 3.0.0 (04/12/2026) | oui d'après les bornes | oui (défaut de `predict_quantiles`, sous-ensemble des 21 quantiles appris) | 16 ; oui (21 patchs) | oui (max 1 024) | attention de groupe (`group_ids`) |
| Toto-2.0 | `Datadog/Toto-2.0-{4m,22m,313m}` (créés 14/04/2026) | 4,14 M / 21,9 M / 312,7 M | Apache-2.0 / Apache-2.0 (code vu dans le README seulement) | `toto-2` 2.0.0 (04/06/2026) | oui (≥ 3.12 requis) | oui, natif (9, B, V, h) | 32 (config 4m) ; non | à vérifier (`num_patches = ceil(h/32)`) | attention entre variables via `series_ids` |
| TTM-r2 | `ibm-granite/granite-timeseries-ttm-r2`, une branche par couple contexte-horizon | ≈ 805 k (métadonnée) | Apache-2.0 / Apache-2.0 | `granite-tsfm` 0.3.12 (29/10/2026) | oui (< 3.14, ≥ 3.11) | **non** en zero-shot (ponctuel) | 64 (512-96) ; **pas de branche à 336** | branche 512-48, sinon troncature | indépendance des canaux par défaut |
| Moirai 2.0 | `Salesforce/moirai-2.0-R-small` (créé 06/08/2025) | 11,4 M | CC BY-NC 4.0 / Apache-2.0 | `uni2ts` 2.0.0 (04/11/2025) | **non** | oui, natif | 16 ; oui | oui (4 tokens × 16 = 64) | `predict()` univarié seulement ; multivarié « not tested » d'après le code |
| TiRex | `NX-AI/TiRex` (créé 26/05/2025) | 35 M | NXAI Community License (code et poids) | `tirex-ts` 1.4.2 (09/06/2026) | oui d'après les bornes | oui (papier) | 32 ; non : padding NaN à gauche par le modèle | 2 passes AR par défaut (un patch par passe) | non (TiRex-2 l'est) |
| LightGBM | — | — | MIT | `lightgbm` 4.7.0 (18/07/2026) | oui | 9 modèles (`objective="quantile"`, `alpha=q`) | — | — | — |

« Oui d'après les bornes » : `requires_python` ne l'exclut pas et le minimum de torch exigé a des roues cp313. Aucune
installation n'a été faite.

### TimesFM-3
- **Licence des poids** : « TimesFM Non-Commercial License v1.0 ».
  - Octroi : « access, use and create Derivatives of the TimesFM Model solely for your Non-Commercial Purposes ».
  - Définition : « use for testing, evaluation, or research not tied to commercial gain, production deployment, or
    revenue generation ».
  - Exclusion : « (b) in direct or indirect interactions with end users or production systems ».
  - Interdiction de « Distribute the TimesFM Model or a Derivative ».
  - [LICENSE HF](https://huggingface.co/google/timesfm-3.0-pytorch/raw/main/LICENSE)
- **README** : « The TimesFM source code in this repository is licensed under Apache-2.0 » ; « model weights up to
  version 2.5 remain Apache-2.0 » ; les poids 3.0 « are restricted to non-commercial, non-production use ».
  [README](https://github.com/google-research/timesfm)
- Métadonnée HF : `license: other`, nom `timesfm-non-commercial-license-v1.0`, modèle non « gated ».
  [API HF](https://huggingface.co/api/models/google/timesfm-3.0-pytorch). Le blog ne mentionne aucune licence.
  [blog](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- **Configuration** (`ModelConfig`) : `input_patch_length=32`, `output_patch_length=64`, quantiles 0,1…0,9,
  `use_variate_attention=True`, `device=None` (CUDA si disponible, sinon CPU), contexte maximal 15 360, `max_variates:
  32`. [timesfm3_forecaster.py](https://raw.githubusercontent.com/google-research/timesfm/master/src/timesfm3/torch/timesfm3_forecaster.py),
  [config.json](https://huggingface.co/google/timesfm-3.0-pytorch/raw/main/config.json)
- **Appel** : `TimesFM3Evaluator(ModelConfig(checkpoint_path=..., device="cpu")).predict_batch(contexts=[X], horizon=48,
  return_quantiles=True, use_symmetric_averaging=False)`, avec X de forme (n_variables, 336), qui renvoie des quantiles
  de forme (n_variables, 48, 9). `univariate=True` prévoit chaque canal séparément.
  - Défauts de l'Evaluator : `use_symmetric_averaging=True`, `make_positive=True`, `sort_quantiles=True`,
    `use_znorm=False`.
  - Au-delà de 32 variables, les cibles sont découpées en morceaux et les covariables sous-échantillonnées (seed 42).
  - [evaluator.py](https://raw.githubusercontent.com/google-research/timesfm/master/src/timesfm3/torch/evaluator.py)

### Chronos-2
- Configuration : patchs de 16 en entrée et en sortie, contexte 8 192, 64 patchs de sortie au maximum, 21 quantiles
  appris, 12 couches, d_model 768. [config.json](https://huggingface.co/amazon/chronos-2/raw/main/config.json)
- `chronos-forecasting` 3.0.0 : `torch>=2.7,<3`, `transformers>=5.0,<6`, `numpy>=2.0`.
  [PyPI](https://pypi.org/pypi/chronos-forecasting/json)
- API : `Chronos2Pipeline.predict_quantiles(...)` (quantiles 0,1…0,9 par défaut) ; `predict_df(..., cross_learning=False)`.
  Au niveau du modèle, `forward(context, context_mask, group_ids)` : les séries de même `group_id` se voient entre
  elles. Dans le pipeline, `cross_learning=True` met tout le batch dans **un seul** groupe.
  [pipeline.py](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/src/chronos/chronos2/pipeline.py),
  [model.py](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/src/chronos/chronos2/model.py)
- Depuis la 2.3.0, une liste de dicts doit avoir un schéma homogène. La 3.0.0 ajoute Chronos-3 (25 M à 1,5 Md
  paramètres, contexte 32 K, 103 quantiles), « recommended over all of its predecessors ».
  [releases](https://github.com/amazon-science/chronos-forecasting/releases)

### Toto-2.0
- Tailles : 4m, 22m, 313m, 1B, 2.5B ; Apache-2.0 pour les cinq (abstract arXiv). La fiche du 4m le présente pour un
  usage « Edge / CPU deployment ». [fiche 4m](https://huggingface.co/Datadog/Toto-2.0-4m),
  [arXiv 2605.20119](https://arxiv.org/abs/2605.20119)
- `toto-2` 2.0.0 : `requires_python >=3.12`, `torch>=2.4.0`, `gluonts[torch]>=0.16.0`, `dd-unit-scaling`, `jaxtyping`,
  `matplotlib`. [PyPI](https://pypi.org/pypi/toto-2/json), [dépôt](https://github.com/DataDog/toto)
- Appel : `Toto2Model.from_pretrained(id).forecast({"target": (B,V,T), "target_mask": (B,V,T), "series_ids": ...},
  horizon=48, decode_block_size=None)`, avec une sortie de forme (9, B, V, h). `decode_block_size=None` fait une seule
  passe. Le chargement se fait sur CPU par défaut.
  [model.py](https://raw.githubusercontent.com/DataDog/toto/main/toto2/toto2/model.py)
- Configuration du 4m : `patch_size: 32`, `num_output_patches: 1`.
  [config](https://huggingface.co/Datadog/Toto-2.0-4m/raw/main/config.json)

### TTM-r2
- Licence Apache-2.0, sortie ponctuelle, fonctionne sur des machines « CPU-only ». Le pas de 30 min n'est pas cité.
  La fiche **déconseille le padding par zéros**. [fiche](https://huggingface.co/ibm-granite/granite-timeseries-ttm-r2)
- Branches : r2 avec des contextes de 512, 1 024 et 1 536 (horizons 96 à 720) ; r2.1 avec `512-48`, `360-60`,
  `180-60`, `90-30`, `52-16`. **Aucune à 336.**
  [refs](https://huggingface.co/api/models/ibm-granite/granite-timeseries-ttm-r2/refs)
- `get_model(..., context_length, prediction_length, force_return=None)` lève une erreur si le contexte est trop court ;
  `prediction_filter_length=48` tronque la sortie. Le fine-tuning se fait à un seul quantile par modèle.
  [get_model.py](https://raw.githubusercontent.com/ibm-granite/granite-tsfm/main/tsfm_public/toolkit/get_model.py)
- `granite-tsfm` 0.3.12 : `torch>=2.10,<2.12`, `transformers>=4.57.6,<6`.
  [PyPI](https://pypi.org/pypi/granite-tsfm/json)

### Moirai 2.0
- Seul le modèle small existe (11,4 M), sous CC BY-NC 4.0, « for research purposes only ».
  [fiche](https://huggingface.co/Salesforce/moirai-2.0-R-small)
- Configuration : patch 16, 4 tokens prédits, quantiles 0,1…0,9, 6 couches, d_model 384.
  [config](https://huggingface.co/Salesforce/moirai-2.0-R-small/raw/main/config.json)
- `uni2ts` 2.0.0 : `torch>=2.1,<2.5`, `numpy~=1.26.0`, `gluonts~=0.14.3`. numpy 1.26.4 et torch 2.4.1 n'ont pas de roue
  cp313. [PyPI uni2ts](https://pypi.org/pypi/uni2ts/json),
  [numpy 1.26.4](https://pypi.org/pypi/numpy/1.26.4/json), [torch 2.4.1](https://pypi.org/pypi/torch/2.4.1/json)

### TiRex
- NXAI Community License : licence libre de droits ; une licence commerciale est exigée au-delà de 100 M€ de chiffre
  d'affaires ; mentions obligatoires en cas de redistribution. [LICENSE](https://raw.githubusercontent.com/NX-AI/tirex/main/LICENSE)
- `load_model(path, device=None)` (CPU si pas de CUDA) ; `forecast(context, prediction_length=..., full_rollout=False,
  dynamic_padding=False)` renvoie des quantiles de forme [B, h, 9]. Le contexte est complété à gauche par des NaN
  (masqués). [forecast.py](https://raw.githubusercontent.com/NX-AI/tirex/main/src/tirex/api_adapter/forecast.py),
  [tirex.py](https://raw.githubusercontent.com/NX-AI/tirex/main/src/tirex/models/tirex.py)

### LightGBM
- 4.7.0, MIT. `objective="quantile"`, `alpha` (défaut 0,9) ; pas d'objectif multi-quantile, donc 9 modèles.
  [Parameters](https://lightgbm.readthedocs.io/en/latest/Parameters.html)

## Littérature
Hors objet (sauf le papier de TiRex, [arXiv 2505.23719](https://arxiv.org/html/2505.23719), pour les quantiles et le
patch, faute de configuration lisible).

## Dans le dépôt (réutilisable / à étendre)
Rien (aucune dépendance torch ; voir `notes/toyforecast-cartographie.md`).

## Implications pour le protocole
1. **TimesFM-3** :
   - Le garder, en déclarant la licence non commerciale.
   - **Ne jamais** versionner ni publier les poids ou un fine-tuning : prévoir un cache hors dépôt dans `.gitignore`
     (spec C1).
   - Réglages à fixer et à déclarer : `use_symmetric_averaging=False` (comme le README ; la valeur par défaut doublerait
     le coût), `make_positive=True` (neutre pour une charge, mais déclaré).
   - Contexte 336 complété à 352 par des zéros masqués, selon la convention du modèle (conforme au §4 du plan).
   - Mode groupé : 31 séries par sous-arbre, soit **≤ 32 variables par passe**, donc aucun découpage.
2. **Moirai 2.0 : à retirer ou à isoler.** Le faire tourner demanderait un environnement séparé en Python ≤ 3.12. Le
   plan le classait déjà comme optionnel (« si leur coût CPU est raisonnable ») et dans l'ordre de coupe de B.
3. **TTM-r2 : incompatible avec la règle « 336 pas pour tous »** et sans quantiles, donc inutilisable pour le WQL.
   - (i) Le retirer.
   - (ii) Le garder comme repère **MASE seulement**, avec un contexte **inférieur** (branche `180-60`, troncature de
     l'horizon), un écart d'information déclaré, et une compatibilité avec le pas de 30 min à vérifier.
   - (iii) Le garder avec la branche `512-48` : il aurait **plus** de contexte que les autres, contraire au principe
     d'information égale.
4. **Toto-2.0** : 336 n'est pas un multiple de 32, et l'appel direct ne complète pas le contexte. Une solution
   cohérente avec les autres modèles est un padding à gauche jusqu'à 352 avec `target_mask=False`. **À vérifier par un
   test en C1.**
5. **TiRex** : 48 pas demandent 2 passes autorégressives par défaut, ou `full_rollout`. Le réglage est à fixer et à
   déclarer.
6. **Chronos-2** : épingler `chronos-forecasting` (3.0.0). Pour le mode groupé, passer un item multivarié par
   sous-arbre ou utiliser `group_ids`, **jamais** `cross_learning=True`, qui fusionnerait tout le batch.
7. **Chronos-3** et TiRex-2 : hors de la liste B validée. Les ajouter relèverait d'une révision du plan.
8. **Environnement** : aucune installation n'a été testée. L'installation sous Python 3.13 et le coût CPU sont à
   mesurer en C1 (déjà dans le critère de sortie de C1 : coût d'un modèle léger et d'un modèle lourd).

## Incertain / à vérifier
- Installation réelle sous Python 3.13, en particulier `gluonts[torch]>=0.16` (Toto), xlstm (TiRex) et torch 2.10-2.11
  (granite-tsfm).
- Coût d'inférence sur CPU (aucun chiffre officiel).
- TimesFM-3 : date exacte de publication des poids ; mécanisme au-delà de 64 pas (sans objet pour h = 48).
- Toto-2.0 : comportement de `forecast()` sur un contexte non aligné ; `patch_size` des modèles 22m et 313m ; fichier
  LICENSE du code non ouvert.
- TiRex : quantiles et patch pris dans le papier ; la docstring et la signature de `backend` se contredisent.
- TTM : nature des modèles r3 ; adéquation des branches r2.1 au pas de 30 min.
- Résumé de licences, pas un avis juridique.

## Sources
Toutes ouvertes par le sous-agent `doc-libs` le 2026-12-15 (liens ci-dessus).
