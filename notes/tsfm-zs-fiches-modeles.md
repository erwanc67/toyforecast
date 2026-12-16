# Fiches des TSFM candidats au benchmark zero-shot énergie locale
- Question : fiches techniques (architecture, tailles, contexte, horizon, covariables, multivarié, sortie, licences,
  versions, dépendances, corpus de pré-entraînement et date de coupure) des modèles candidats du programme
  `tsfm-zeroshot-bench` ; mise à jour de `notes/tsfm-fiches-modeles-B.md`.
- Date : 2026-12-16 · Sous-agents : doc-libs ×3 (sources primaires seulement : API et fiches HF, config.json, code
  GitHub, PyPI JSON, arXiv ; rien installé ; aucun fichier de `tsfm-energy-data` lu)
- Programme : `tsfm-zeroshot-bench`, cycle C0, commande 1/5
- Plan : partie 1 Chronos et TimesFM ; partie 2 Toto, Moirai, TiRex, Sundial ; partie 3 diversité et optionnels.

## Synthèse (partie 1 : Chronos et TimesFM)
- **Chronos-3 : 5 tailles confirmées** (tiny 24,7 M ; mini 46,4 M ; small 155,6 M ; base 473,4 M ; large 1 507,5 M),
  contexte 32 768, 103 quantiles, coupure des données **2025-01-15**, pas de papier arXiv. Le pilotage par texte passe
  par un LLM externe (Claude via Amazon Bedrock, extra `[text]`) puis Qwen3-Embedding-0.6B : **incompatible avec des
  données non partageables (EXPESIGNO)** et non déterministe.
- **Correction de la note précédente** : Chronos-3 a `cross_learning=True` par défaut (Chronos-2 : `False`).
- **Défauts qui faussent une charge nette avec PV** (valeurs négatives) : Chronos-3 `clip_nonnegative=True`,
  TimesFM-3 Evaluator `make_positive=True`, TimesFM-2.5 `infer_is_positive=True`. Aussi à déclarer : Chronos-3
  `symmetric_averaging=True`, `snap_integers=True`.
- **Contexte 168 h à 15 min (672 pas)** : tronqué à 512 par Chronos-T5 et TimesFM 1.0 ; accepté par les autres.
- **TimesFM 1.0 et 2.0** : chargement seulement avec `timesfm==1.3.0`, Python 3.10–3.11 → environnement isolé, conflit
  de nom avec `timesfm` 3.x.
- **Contamination électricité forte** : London Smart Meters dans tous les corpus documentés sauf TimesFM 1.0 ;
  Buildings-900K chez Chronos-2, Chronos-3, TimesFM 2.5/3 (via GiftEvalPretrain) ; GiftEvalPretrain contient BDG-2,
  LCL, SMART, IDEAL, Borealis, Sceaux, GEFCom. ERCOT absent des corpus d'entraînement nommés.
- **`autogluon/chronos-2-synth`** (120 M, synthétique seulement) : témoin possible de contamination.

## Documentation technique

### Tableau récapitulatif
« 1 passe » = horizon produit sans rollout autorégressif. Dates et SHA : API HF.

| Modèle (HF id) | Archi | Tokenisation | Params | Ctx max | Horizon 1 passe | Covariables | Multivarié (défaut) | Sortie | Licence poids / code | Créé → modifié (SHA) |
|---|---|---|---|---|---|---|---|---|---|---|
| amazon/chronos-t5-{tiny,mini,small,base,large} | enc-dec T5 (4+4 d=256 … 24+24 d=1024) | quantification, 4 096 tokens, ±15 | 8 / 20 / 46 / 200 / 710 M | 512 | 64 (génération AR) | aucune | non | 20 échantillons | Apache-2.0 / Apache-2.0 | 2024-02-21/28 → 2025-11-21 (tiny 29d8082, mini bd6a4fd, small a971ba2, base ad294ea, large 0e46c9c) |
| amazon/chronos-bolt-{tiny,mini,small,base} | enc-dec T5, décodeur 1 token | patchs 16, InstanceNorm, [REG] | 9 / 21 / 48 / 205 M | 2 048 | 64 (direct) | aucune | non | 9 q 0,1…0,9 | Apache-2.0 / Apache-2.0 | 2024-11-25 → 2025-11-21 (a0e552d, 2512683, 772f3d2, 5d9f166) |
| amazon/chronos-2 | encoder-only, attention temps + groupe | patchs 16 | 119,5 M | 8 192 | 1 024 | passées, futures connues, catégorielles | `group_ids` ; `cross_learning=False` | 21 q ; 0,1…0,9 par défaut | Apache-2.0 / Apache-2.0 | 2025-10-30 → 2026-06-05 (29ec376) |
| autogluon/chronos-2-small | idem | idem | 28 M | à vérifier | à vérifier | idem | idem | idem | Apache-2.0 | 2025-12-03 (ddec013) |
| autogluon/chronos-2-synth | idem, **synthétique seulement** | idem | 120 M | à vérifier | à vérifier | idem | idem | idem | Apache-2.0 | 2025-11-24 → 2025-12-03 (3607918) |
| amazon/chronos-3-{tiny,mini,small,base,large} | encoder-only, temps + groupe (4/6/12/24/36 couches) | patchs 16, arcsinh, [REG] | 24,7 / 46,4 / 155,6 / 473,4 / 1 507,5 M | 32 768 | 1 024 | passées, futures connues, catégorielles ; texte | **`cross_learning=True`** | 103 q ; 0,1…0,9 par défaut ; tête d'agrégation | Apache-2.0 / Apache-2.0 | 2026-11-27/30 → 2026-12-04 (2e83f14, 5cb6b99, 807c039, 82143e8, 7145d9f) |
| google/timesfm-1.0-200m(-pytorch) | decoder-only, 20 couches d=1280 | patchs entrée 32, sortie 128 ; fréquence | ≈ 200 M | 512 | 128 par pas (AR) | XReg v1 : à vérifier | non | moyenne + quantiles « expérimentaux » | Apache-2.0 (HF) / Apache-2.0 | JAX 2024-05-03 (8775f75) ; PT 2024-08-29 (0581e2c) |
| google/timesfm-2.0-500m-pytorch | decoder-only, 50 couches | idem | 500 M | 2 048 | 128 par pas (AR) | non mentionnées | non | idem | Apache-2.0 (HF) / Apache-2.0 | 2024-12-24 → 2025-04-16 (dc24437) |
| google/timesfm-2.5-200m-pytorch | decoder-only, 20 couches | entrée 32, sortie 128 ; tête quantile continue 1 024 | 200 M + 30 M | 16 384 | 128 (point) ; ≤ 1 024 avec tête quantile | XReg = **régression linéaire externe** | non | point + 9 q | Apache-2.0 / Apache-2.0 | 2025-09-02 → 2025-10-02 (1d95242) |
| google/timesfm-3.0-pytorch | decoder-only, attention causale + entre variables | entrée 32, sortie 64 ; RevIN CPM, détrendage | ≈ 330 M (blog) | 15 360 | une passe (blog) | passées, passées-futures | natif, ≤ 32 variables | 9 q + point | **TimesFM Non-Commercial v1.0** / Apache-2.0 | 2026-08-24 → **2026-11-27** (297aa8f) |

### Paquets
- `chronos-forecasting` 3.0.0 (04/12/2026) : T5, Bolt, 2 et 3 ; Python ≥ 3.10 ; `torch>=2.7,<3`,
  `transformers>=5.0,<6`, `numpy>=2.0,<3` ; extra `text` = `boto3`. [PyPI](https://pypi.org/pypi/chronos-forecasting/json)
- `timesfm` 3.0.2 (09/09/2026) : 2.5 et 3 ; Python ≥ 3.10 ; extra `torch` ; extra `xreg` = `jax[cuda]` + scikit-learn.
  [PyPI](https://pypi.org/pypi/timesfm/json)
- `timesfm==1.3.0` (06/07/2025) : 1.0 et 2.0 ; **Python < 3.12** ; extra torch seulement sous 3.11 ; dépendances
  lourdes (wandb, utilsforecast…). [PyPI 1.3.0](https://pypi.org/pypi/timesfm/1.3.0/json)

### Chronos-1 (T5)
- Configuration commune : contexte 512, `prediction_length` 64, `MeanScaleUniformBins` [-15, 15], 20 échantillons,
  température 1, top_k 50. [config tiny](https://huggingface.co/amazon/chronos-t5-tiny/raw/main/config.json),
  [config large](https://huggingface.co/amazon/chronos-t5-large/raw/main/config.json)
- `ChronosPipeline.predict(..., num_samples, temperature, top_k, top_p, limit_prediction_length=False)` ; au-delà de 64
  pas, rollout en réinjectant la **médiane** ; contexte > 512 tronqué. [chronos.py](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/src/chronos/chronos.py)
- Papier arXiv 2403.07815 (TMLR 2024).

### Chronos-Bolt
- Patchs de 16, InstanceNorm, jeton [REG] ; décodeur à un token ; 9 quantiles × 64 pas d'un coup ; au-delà, rollout
  AR (n×n trajectoires réduites à n quantiles). [chronos_bolt.py](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/src/chronos/chronos_bolt.py),
  [config base](https://huggingface.co/amazon/chronos-bolt-base/raw/main/config.json)
- Publication annoncée le 26/11/2024, « nearly 100 billion observations », **aucun dataset nommé**.
  [fiche](https://huggingface.co/amazon/chronos-bolt-base)

### Chronos-2
- Encoder-only, attention temporelle (RoPE) et de groupe alternées ; contexte 2 048 au pré-entraînement, 8 192 après ;
  21 quantiles 0,01…0,99. [arXiv 2510.15821](https://arxiv.org/html/2510.15821)
- `predict(inputs, prediction_length, batch_size=256, context_length=None, cross_learning=False, ...)` ; clés `target`,
  `past_covariates`, `future_covariates` (futures ⊂ passées) ; catégorielles en ndarray ; > 1 024 pas : rollout AR.
  [pipeline.py](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/src/chronos/chronos2/pipeline.py)

### Chronos-3
- Recommandation matérielle du README : tiny et mini CPU/edge ; small CPU multi-cœurs ou GPU ; base et large GPU.
  [README](https://github.com/amazon-science/chronos-forecasting)
- Configuration commune : contexte 32 768, patchs 16, `max_output_patches` 64, 103 quantiles, float16,
  `text_config` Qwen3-Embedding-0.6B. [configs](https://huggingface.co/amazon/chronos-3-base/raw/main/config.json)
- `predict(..., cross_learning=True, symmetric_averaging=True, trend_differencing=False, context_upsampling=True,
  clip_nonnegative=True, snap_integers=True, nan_context_fallback="zero")` ; le mode texte désactive `cross_learning`,
  `symmetric_averaging`, `trend_differencing`, `context_upsampling`.
  [chronos3/pipeline.py](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/src/chronos/chronos3/pipeline.py)

### TimesFM 1.0 et 2.0
- 1.0 : decoder-only, entrée 32, sortie 128, contexte 512 ; 80 % réel / 20 % synthétique. [arXiv 2310.10688](https://arxiv.org/html/2310.10688)
- 2.0 : 50 couches, contexte 2 048, quantiles expérimentaux, interpolation linéaire des NaN.
  [fiche](https://huggingface.co/google/timesfm-2.0-500m-pytorch)
- Code archivé dans `v1/` ; chargement via `timesfm==1.3.0`. [README](https://github.com/google-research/timesfm)

### TimesFM 2.5
- `ForecastConfig` par défaut : `max_context=0`, `max_horizon=0`, `normalize_inputs=False`,
  `use_continuous_quantile_head=False`, `force_flip_invariance=True`, **`infer_is_positive=True`**,
  `fix_quantile_crossing=False` ; la fiche montre d'autres valeurs dans son exemple. [configs.py](https://raw.githubusercontent.com/google-research/timesfm/master/src/timesfm/configs.py)
- `forecast_with_covariates(...)` : XReg, régression linéaire externe sur les résidus (`return_backcast=True` requis).
  [timesfm_2p5_base.py](https://raw.githubusercontent.com/google-research/timesfm/master/src/timesfm/timesfm_2p5/timesfm_2p5_base.py)

### TimesFM 3
- config.json : `use_variate_attention`, `max_variates` 32, `causal_attention`, `use_linear_detrending`,
  `use_iterative_cpm_revin`, `use_stitching`. [config](https://huggingface.co/google/timesfm-3.0-pytorch/raw/main/config.json)
- Blog (31/08/2026) : 330 M, horizon complet en une passe (jetons substituts masqués), covariables passées et
  passées-futures, > 1 000 Md de points. [blog](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- Poids modifiés le 27/11/2026 (SHA 297aa8f) : figer la révision.

## Corpus de pré-entraînement (partie 1)
- **Chronos-1** (Table 3, [arXiv 2403.07815](https://arxiv.org/html/2403.07815)) : pré-entraînement seul : Solar,
  Spanish Energy and Weather, Wind Farms, Weatherbench, USHCN, Taxi, Wiki… ; Benchmark I (train) : **Electricity**,
  **London Smart Meters (30 min)**, M4, KDD Cup 2018… ; zero-shot : Australian Electricity, **ERCOT Load**, ETT.
  Synthétique KernelSynth + TSMixup. Pas de date de coupure.
- **Chronos-Bolt** : non documenté.
- **Chronos-2** (Table 6, [arXiv 2510.15821](https://arxiv.org/html/2510.15821)) : Electricity, Solar, Wind Farms,
  London Smart Meters, **Buildings 900K**, M4, Wiki, Weatherbench, LargeST… + **sous-ensemble non précisé de
  GiftEvalPretrain** ; synthétique ; test de GIFT-Eval, fev-bench et Chronos Benchmark II exclus.
- **Chronos-3** ([TRAINING_DATA.md](https://huggingface.co/amazon/chronos-3-base/raw/main/TRAINING_DATA.md)) : **coupure
  2025-01-15** ; énergie : Electricity UCI, London Smart Meters, Solar, Wind Farms, Buildings 900K, Kelmarsh,
  Penmanshiel, Hill of Towie, **Elexon BMRS, Elia, Energinet, NESO, ONS, EIA**, UCI Steel Industry ; séries de fev-bench
  et TIME retirées par appariement ; parties train de GIFT-Eval incluses.
- **TimesFM 1.0** (Table 1, [arXiv 2310.10688](https://arxiv.org/html/2310.10688)) : synthétique, Electricity
  (321 séries), Traffic, Weather, Favorita, LibCity, M4, Wiki (→ nov. 2023), Google Trends (→ 2021 ou 2022 selon la
  table ou le texte).
- **TimesFM 2.0** ([fiche](https://huggingface.co/google/timesfm-2.0-500m-pytorch)) : corpus 1.0 + sous-ensemble de
  LOTSA : **residential_load_power, residential_pv_power, london_smart_meters_with_missing, solar_power, wind_power,
  buildings**, era5, cmip6…
- **TimesFM 2.5 et 3** ([fiche 2.5](https://huggingface.co/google/timesfm-2.5-200m-pytorch),
  [fiche 3](https://huggingface.co/google/timesfm-3.0-pytorch)) : GiftEvalPretrain (filtré des recoupements fev-bench
  pour 3), Wikipedia Pageviews (→ nov. 2023), Google Trends (→ fin 2022), synthétique.
- **GiftEvalPretrain** ([tree](https://huggingface.co/api/datasets/Salesforce/GiftEvalPretrain/tree/main)), énergie :
  bdg-2_bear, bdg-2_fox, bdg-2_panther, bdg-2_rat, buildings_900k, lcl, london_smart_meters_with_missing, smart, ideal,
  borealis, sceaux, residential_load_power, residential_pv_power, elecdemand, australian_electricity_demand, spain,
  gfc12/14/17_load, elf, covid19_energy, solar_power, wind_power, wind_farms_with_missing (et peut-être bull, cockatoo,
  hog : déduction sur les noms, non vérifiée). Pas d'ERCOT.

## Implications pour le protocole (partie 1)
1. Réglages à figer (tableau des réglages d'inférence) : Chronos-2/3 `cross_learning=False` en univarié ;
   `clip_nonnegative`, `make_positive`, `infer_is_positive` = False sur les tâches de charge nette ; Chronos-3
   `symmetric_averaging` et `snap_integers` déclarés ; nombre d'échantillons de Chronos-T5 (20 par défaut) à fixer.
2. Chronos-3 en mode texte : exclu (service externe, données non partageables).
3. Environnements : un pour `chronos-forecasting` 3.0.0 + `timesfm` 3.x (à vérifier par installation) ; un isolé
   Python 3.11 pour TimesFM 1.0/2.0.
4. Troncature déclarée de Chronos-T5 et TimesFM 1.0 à 15 min ; rollout AR déclaré au-delà de 64 (T5, Bolt) ou 128
   (TimesFM 1.0–2.5) pas.
5. TimesFM 2.5 avec covariables = XReg linéaire, à signaler comme mécanisme différent dans E7.
6. `chronos-2-synth` : témoin synthétique pour l'audit de contamination (à proposer au Gate 0).

## Incertain / à vérifier (partie 1)
- Date de Chronos-3 (README « 6 Dec 2026 » vs PyPI et HF le 04/12) ; dates de Chronos-2 (`autogluon/chronos-2` créé le
  06/10/2025).
- Licence du code Chronos : un badge du README afficherait « MIT » (non ouvert), PyPI et About disent Apache-2.0.
- Sous-ensemble de GiftEvalPretrain utilisé par Chronos-2/3 et filtre de TimesFM 3 : non publiés → BDG-2, IDEAL…
  « inconnu » pour eux, probable pour TimesFM 2.5.
- « buildings » de TimesFM 2.0 = buildings_900k (probable) ; EIA (Chronos-3) inclut-il ERCOT ?
- Rollout de TimesFM 2.5 > 128 et de TimesFM 3 > 64 pas : code non lu.
- XReg de TimesFM 1.0/2.0 ; paramètres exacts de TimesFM 1.0/2.5 ; contexte de chronos-2-small et -synth.
- Sens de `context_upsampling`, `snap_integers`, `nan_context_fallback` (Chronos-3).
- Référence CPM du blog TimesFM 3 (extraction pointant vers arXiv 2505.23719, le papier TiRex).
- Installation réelle et coût CPU : non testés.


## Partie 2 : Toto, Moirai, TiRex, Sundial

### Synthèse
- **Moirai (`uni2ts` 2.0.0) sous Python 3.12** : en principe oui (numpy 1.26.4, torch 2.4.1, scipy 1.11.4 ont des roues
  cp312, pas cp313) ; risque : `jax[cpu]` non épinglé (jax 0.12.1 exige numpy ≥ 2.2) → épingler un ancien jax. À vérifier.
- **Au moins quatre environnements** : `uni2ts` (torch < 2.5, numpy 1.26) ; `toto-ts` (Toto 1.0 : torch==2.7.0,
  numpy==1.26.4, transformers==4.52.1, épinglés) ; Sundial (`transformers==4.40.1`, `trust_remote_code`) ;
  `toto-2` + `tirex-ts` + `tirex-2` (torch ≥ 2.8, numpy ≥ 2.1.3), a priori compatibles.
- **Covariables futures connues** : TiRex-2 et Toto 1.0 ; Moirai 1.1 (« any-variate ») ; Toto 2.0 **non** (« planned ») ;
  Moirai 2.0 contradictoire (papier « non », code accepte) ; TiRex et Sundial univariés.
- **Toto 2.0 (poids de base) : aucune série publique** (42,5 % observabilité Datadog, 57,5 % synthétique) → bon
  candidat « non vu » ; Moirai 1.x, TiRex-2 et Sundial ont vu LOTSA (BDG-2, LCL, IDEAL…).
- **Paquet Toto 2.0** : `toto-models` 1.0.0 (méta-paquet qui tire `toto-2` 2.0.0 et `toto-ts`), Python ≥ 3.12.

### Tableau
| Modèle × taille | HF id (créé / modifié ; SHA) | Params | Patch | Ctx max | Horizon | Covariables | Multivarié | Sortie | Licence poids / code | pip | Python / torch |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Toto 1.0 | Datadog/Toto-Open-Base-1.0 (30/04/2025 / 14/05/2026 ; 0411ceb) | 151,3 M | 64 | 4 096 natif | AR par patch, cache KV | passées (variables en fin) ; futures `future_exogenous_variables` | oui (espace-temps factorisé) | échantillons (mélange Student) ; `num_samples=None` → moyenne seule | Apache-2.0 / Apache-2.0 | `toto-ts` 0.2.0 | ≤ 3.12 (numpy 1.26.4) ; torch==2.7.0 |
| Toto 2.0 4m / 22m / 313m / 1B / 2.5B | Datadog/Toto-2.0-{…} (14-17/04/2026 / 04/06/2026 ; 8306a98, 685e4ae, a7bab28, 1604e1a, 51a2812) | 4,14 / 21,9 / 312,7 / 1 041 / 2 454 M | 32 | entraîné à 4 096 | une passe (jetons masqués), stable jusqu'à ≈ 768 pas | **non** | oui via `series_ids` | 9 q | Apache-2.0 / Apache-2.0 | `toto-models` 1.0.0 → `toto-2` 2.0.0 | ≥ 3.12 ; torch ≥ 2.4 (README 2.5+) |
| Moirai 1.1 small / base / large | Salesforce/moirai-1.1-R-{…} (14/06/2024 / 21/01/2025 ; 0c24ab9, a035878, d144331) | 13,8 / 91,4 / 311,0 M | 8–128, `"auto"` par défaut | 512 jetons | une passe | `feat_dynamic_real`, `past_feat_dynamic_real` | any-variate | 100 échantillons par défaut | CC BY-NC 4.0 / Apache-2.0 | `uni2ts` 2.0.0 | ≤ 3.12 ; torch < 2.5 |
| Moirai 2.0 small | Salesforce/moirai-2.0-R-small (06/08/2025 / 29/01/2026 ; 30f43ff) | 11,4 M | 16 | 512 jetons (≈ 8 192 pas, déduit) | une passe ≤ 64 pas, puis AR | contradictoire | non (« only support univariate ») | 9 q | CC BY-NC 4.0 / Apache-2.0 | `uni2ts` 2.0.0 | idem |
| TiRex | NX-AI/TiRex (26/05/2025 / 13/11/2026 ; 43ebaaf) | 35 M | 32 / 32 | entraîné à 2 048 | multi-patch (futurs donnés comme manquants) | non | non | 9 q + moyenne | NXAI Community | `tirex-ts` 1.4.2 | ≥ 3.10 ; CUDA optionnel |
| TiRex-2 | NX-AI/TiRex-2 (16/06/2026 / 13/11/2026 ; 3526361) | 38,4 M actifs (82,5 M total) | 32 | 8 192 (post-entraînement) | patchs de 32 ; au-delà à vérifier | passées et futures connues (`TimeseriesType`) | oui, natif | 9 q (fiche ; 99 à l'entraînement selon le papier) | Apache-2.0 / Apache-2.0 | `tirex-2` 0.5.0 (API mouvante : 7 versions juil.–nov. 2026) | ≥ 3.11 ; torch ≥ 2.8 |
| Sundial base | thuml/sundial-base-128m (13/05/2025 / 09/03/2026 ; 3212e42) | 128,3 M | 16 | 2 880 | 720 pas par passe, puis AR sur la médiane | non | non | échantillons, **`num_samples=1` par défaut** | Apache-2.0 / Apache-2.0 | aucun (transformers==4.40.1, remote code) | 3.10 recommandé |
| Sundial small / large | non publiés | 32 / 444 M (papier) | — | — | — | — | — | — | — | — | — |

### Détails et sources
- Toto 1.0 : 24 composantes Student, patch 64, rapport couches temps/variables 11:1 ; évaluation du papier à 2 048 de
  contexte et 256 échantillons ; covariables exogènes ajoutées en février 2026. [config](https://huggingface.co/Datadog/Toto-Open-Base-1.0/raw/main/config.json),
  [arXiv 2505.14766v2](https://arxiv.org/html/2505.14766v2), [forecaster.py](https://raw.githubusercontent.com/DataDog/toto/main/toto/inference/forecaster.py),
  [PyPI toto-ts](https://pypi.org/pypi/toto-ts/json)
- Toto 2.0 : d_model/têtes/couches 256/4/4, 512/8/6, 1024/16/24, 1536/24/36, 2048/32/48 ; décodage en une passe, blocs
  optionnels ; « exogenous variable support … planned ». [arXiv 2605.20119](https://arxiv.org/html/2605.20119),
  [config 2.5B](https://huggingface.co/Datadog/Toto-2.0-2.5B/raw/main/config.json), [dépôt](https://github.com/DataDog/toto),
  [PyPI toto-models](https://pypi.org/pypi/toto-models/json). Dépôts non examinés : `Toto-2.0-2.5B-FT` (fine-tuné sur
  GIFT-Eval train), `Toto-2.0-Family-and-Friends`.
- Moirai 1.1 : `patch_size="auto"` sélectionne le patch sur les `prediction_length` derniers pas → consomme
  contexte + h d'historique (inégalité d'information). [arXiv 2402.02592](https://arxiv.org/html/2402.02592),
  [moirai/forecast.py](https://raw.githubusercontent.com/SalesforceAIResearch/uni2ts/main/src/uni2ts/model/moirai/forecast.py)
- Moirai 2.0 : décodeur causal, perte quantile, multi-token, décodage AR « depth-2 » ; base et large non publiés.
  [arXiv 2511.11698v3](https://arxiv.org/html/2511.11698v3), [moirai2/forecast.py](https://raw.githubusercontent.com/SalesforceAIResearch/uni2ts/main/src/uni2ts/model/moirai2/forecast.py),
  [PyPI uni2ts](https://pypi.org/pypi/uni2ts/json), [jax](https://pypi.org/pypi/jax/json)
- TiRex : 12 blocs sLSTM, d=512, univarié. [arXiv 2505.23719](https://arxiv.org/html/2505.23719), [PyPI](https://pypi.org/pypi/tirex-ts/json)
- TiRex-2 : mLSTM/sLSTM alternés, mélangeur de variables asymétrique, covariables futures traitées aussi à rebours ;
  formats safetensors, ONNX ; points de contrôle `-gifteval-zs`, `-fevbench`. [arXiv 2607.01204](https://arxiv.org/html/2607.01204),
  [fiche](https://huggingface.co/NX-AI/TiRex-2), [PyPI](https://pypi.org/pypi/tirex-2/json)
- Sundial : flow matching « TimeFlow », RevIN sur tout le contexte, 100 échantillons sur GIFT-Eval dans le papier.
  [config](https://huggingface.co/thuml/sundial-base-128m/raw/main/config.json), [arXiv 2502.00816](https://arxiv.org/html/2502.00816),
  [ts_generation_mixin.py](https://huggingface.co/thuml/sundial-base-128m/raw/main/ts_generation_mixin.py)

### Corpus (partie 2)
- Toto 1.0 : ≈ 2,36 T points, ≈ 33 % synthétique, observabilité Datadog (≈ 43 % selon le papier, ≈ 1 T sur > 2 T selon la
  fiche : contradiction) + GIFT-Eval Pretrain + jeux Chronos hors GIFT-Eval, dont **ercot**. Pas de coupure.
- Toto 2.0 (base) : 42,5 % Datadog, 57,5 % synthétique TempoPFN ; **aucune série publique**. Seul `2.5B-FT` a vu
  GIFT-Eval. Pas de coupure.
- Moirai 1.0 (LOTSA) : énergie = BuildingsBench (BDG-2 ×4, LCL, SMART, IDEAL, Sceaux, Borealis, Buildings-900K),
  ProEnFo (GEF12/14/17, Covid19 Energy, PDB, Spanish, BDG-2 Hog/Bull/Cockatoo, ELF), Monash (London Smart Meters, Solar
  Power, Wind, Elecdemand, Australian Electricity), Residential Load/PV Power ; **Electricity UCI et Solar exclus**.
  Moirai 1.1 : LOTSA **supposé** (à vérifier).
- Moirai 2.0 : GIFT-Eval Pretrain non fuyant, train GIFT-Eval, Chronos-Mixup, KernelSynth, télémétrie interne (≈ 2024).
- TiRex : données Chronos (Electricity, Solar, Spanish Energy), synthétique GP, GIFT-Eval Pretrain (Residential Load/PV).
- TiRex-2 : idem + dysts ; nommés : solar, residential_load_power, london_smart_meters, electricity, BDG-2 ×4.
- Sundial (TimeBench ≈ 1 T points) : Chronos, LOTSA, ERA5, IoT… ; jeux évalués exclus.

### Pièges (partie 2)
- Moirai 1.1 : fixer le patch (32 ou 64 en horaire) au lieu de `"auto"`, ou déclarer l'historique supplémentaire.
- Moirai 2.0 : AR au-delà de 64 pas (24 h à 15/30 min, 168 h partout).
- Sundial : fixer `num_samples` (ex. 100) ; 672 pas tiennent dans une passe de 720.
- Toto 1.0 : fixer `num_samples` ; coût CPU élevé (AR + échantillonnage).
- Alignement des patchs : 168/336/672 non multiples de 32 ou 64 ; comportement de Toto sur contexte non aligné à tester.

### Incertain / à vérifier (partie 2)
- Installation réelle de `uni2ts` sous 3.12 (jax, gluonts 0.14.x, datasets 2.17.1) ; Sundial sous 3.12.
- Toto 2.0 : contexte maximal par taille ; patch des 22m/313m/1B lu dans le papier seulement.
- Corpus de Moirai 1.1 ; contexte maximal de Moirai 2.0 en pas ; dates de coupure (aucune publiée).
- TiRex-2 : corpus du point de contrôle principal ; décodage au-delà d'un patch ; nombre maximal de variables.
- Badge MIT du README `uni2ts` vs Apache-2.0 (PyPI) ; torch 2.4 vs 2.5+ pour Toto 2.0.

## Partie 3 : TabPFN-TS, Kairos, TTM, MOMENT, Lag-Llama, FlowState, TS-ICL, Timestral

### Synthèse
- **9 quantiles en zero-shot** : Kairos, FlowState, TTM-r3 (tête multi-quantile dans les configs), TabPFN-TS.
  **Ponctuel seulement** : TTM-r2/r2.1, MOMENT (et MOMENT ne prévoit en zero-shot que par reconstruction masquée).
  **Échantillons AR** : Lag-Llama.
- **TabPFN-TS** : le mode CLIENT envoie les séries à l'API cloud de Prior Labs → **seul le mode LOCAL est admissible**
  (compte Prior Labs requis pour accepter la licence des poids ; télémétrie active par défaut, à couper).
- **Licences non commerciales** : TabPFN-3.5 (poids), TS-ICL (poids et code), `ibm-research/ttm-r3` (CC BY-NC-SA ;
  la version `ibm-granite` est Apache-2.0).
- **Poids publics** : TS-ICL (`taharnbl/TS-ICL`, non commerciale) et Timestral (`mistralai/Timestral-{5M,28M,123M,209M}`,
  « Modified MIT », pas de droit d'usage au-delà de 20 M$ de CA mensuel).
- **Contamination électrique forte** : Kairos, Lag-Llama, TTM-r2, MOMENT.
- **Environnements** : MOMENT Python ≤ 3.11 ; Lag-Llama ≤ 3.12 ; Kairos épingle numpy 2.2.5 et transformers < 5 (conflit
  avec `chronos-forecasting` 3.0 et `granite-tsfm`).

### Tableau
| Modèle | HF id (créé) | Params | Licence poids / code | pip | Python / torch | Ctx max | Horizon | Sortie zero-shot | Covariables | Multivarié |
|---|---|---|---|---|---|---|---|---|---|---|
| TabPFN-TS | Prior-Labs/tabpfn_3_5 (09/09/2026) en LOCAL ; v4 en CLIENT (cloud) | ≈ 11 M (v2) ; 3.5 à vérifier | TabPFN-3.5 Non-Commercial / Apache-2.0 | `tabpfn-time-series` 1.4.0 ; `tabpfn` 10.5.0 | ≥ 3.10 ; torch ≥ 2.5 | 32 768 ; CPU ≤ 5 000 lignes | une passe (régression tabulaire) | 9 q + médiane | futures connues seulement (passées et statiques ignorées) | non |
| Kairos 10m / 23m / 50m | mldi-lab/Kairos_{…} (30/09/2025) | 9,95 / 23,0 / 50,1 M | Apache-2.0 / Apache-2.0 | install git | ≥ 3.10 ; torch~=2.6, transformers~=4.56, numpy==2.2.5 | 2 048 | 2 patchs en parallèle, AR au-delà | 9 q | non | non |
| TTM-r2 / r2.1 | ibm-granite/granite-timeseries-ttm-r2 (08/10/2024), branches contexte-horizon | ≈ 805 k | Apache-2.0 | `granite-tsfm` 0.3.12 | 3.11–3.13 ; torch ≥ 2.10, < 2.12 | 512–1 536 (r2), 52–512 (r2.1) | une passe | **ponctuel** | en fine-tuning | indépendance des canaux |
| TTM-r3 | ibm-granite/granite-timeseries-ttm-r3 (21/05/2026), 42 branches (dont `lite`) | 1,41 M (métadonnée) ; experts 1–35 M (fiche) | Apache-2.0 (`ibm-research/ttm-r3` : CC BY-NC-SA) | idem | idem | 52–3 072 | une passe | 9 q (`multi_quantile_head`) | `exogenous_channel_indices` ; zero-shot à vérifier | `common_channel` |
| MOMENT small / base / large | AutonLab/MOMENT-1-{…} | large 346 M | MIT | `momentfm` 0.1.4 | 3.11 ; numpy==1.25.2, transformers==4.33.3 | 512 (à vérifier) | reconstruction masquée | **ponctuel** | non | non |
| Lag-Llama | time-series-foundation-models/Lag-Llama (07/02/2024) | 2,45 M | Apache-2.0 | dépôt (`requirements.txt`) | ≤ 3.12 (déduit) ; gluonts ≤ 0.14.4 | 32 (RoPE scaling au-delà) | **AR** | échantillons Student | lags et calendrier internes | non |
| FlowState | ibm-granite/granite-timeseries-flowstate-r1 (10/09/2025), branche r1.1 | 9,07 M (métadonnée) ; 18,5 M (notes v1.1) | Apache-2.0 | `granite-tsfm` 0.3.12 | idem TTM | 2 048 (v1.0) / 4 096 (v1.1), **`min_context` = max** | une passe, horizon libre | 9 q | non mentionnées | non affirmé |
| TS-ICL | taharnbl/TS-ICL (14/06/2026, modifié 13/12/2026) | — | TS-ICL Non-Commercial v1.0 (poids et code) | `tsicl` 0.3.1 | ≥ 3.12 | non instruit | | | | |
| Timestral 5M / 28M / 123M / 209M | mistralai/Timestral-{…} (14/10/2026) | 5 / 28 / 123 / 209 M | Modified MIT (poids) ; code à vérifier | — | non instruit | | | | | |

### Sources (partie 3)
TabPFN-TS : [arXiv 2501.02945](https://arxiv.org/abs/2501.02945), [defaults.py](https://raw.githubusercontent.com/PriorLabs/tabpfn-time-series/main/tabpfn_time_series/defaults.py),
[pipeline.py](https://raw.githubusercontent.com/PriorLabs/tabpfn-time-series/main/tabpfn_time_series/pipeline.py),
[README](https://raw.githubusercontent.com/PriorLabs/tabpfn-time-series/main/README.md), [LICENSE 3.5](https://huggingface.co/Prior-Labs/tabpfn_3_5/raw/main/LICENSE),
[PyPI](https://pypi.org/pypi/tabpfn-time-series/json) · Kairos : [arXiv 2509.25826v3](https://arxiv.org/html/2509.25826v3),
[config 50m](https://huggingface.co/mldi-lab/Kairos_50m/raw/main/config.json), [dépôt](https://github.com/foundation-model-research/Kairos) ·
TTM : [arXiv 2401.03955](https://arxiv.org/abs/2401.03955), [fiche r2](https://huggingface.co/ibm-granite/granite-timeseries-ttm-r2),
[fiche r3](https://huggingface.co/ibm-granite/granite-timeseries-ttm-r3), [config r3 512-48](https://huggingface.co/ibm-granite/granite-timeseries-ttm-r3/raw/512-48-dec-512-r3/config.json),
[get_model.py](https://raw.githubusercontent.com/ibm-granite/granite-tsfm/main/tsfm_public/toolkit/get_model.py) ·
MOMENT : [arXiv 2402.03885](https://arxiv.org/abs/2402.03885), [moment.py](https://raw.githubusercontent.com/moment-timeseries-foundation-model/moment/main/momentfm/models/moment.py),
[PyPI](https://pypi.org/pypi/momentfm/json) · Lag-Llama : [arXiv 2310.08278v3](https://arxiv.org/html/2310.08278v3),
[requirements](https://raw.githubusercontent.com/time-series-foundation-models/lag-llama/main/requirements.txt) ·
FlowState : [arXiv 2508.05287](https://arxiv.org/abs/2508.05287), [fiche](https://huggingface.co/ibm-granite/granite-timeseries-flowstate-r1),
[config r1.1](https://huggingface.co/ibm-granite/granite-timeseries-flowstate-r1/raw/r1.1/config.json) ·
TS-ICL : [API HF](https://huggingface.co/api/models/taharnbl/TS-ICL), [dépôt EDF-Lab](https://github.com/EDF-Lab/ts-icl),
[PyPI](https://pypi.org/pypi/tsicl/json), [arXiv 2606.05878](https://arxiv.org/html/2606.05878) ·
Timestral : [liste HF](https://huggingface.co/api/models?author=mistralai&search=timestral), [LICENSE](https://huggingface.co/mistralai/Timestral-209M/raw/main/LICENSE)

### Corpus (partie 3)
- TabPFN-3.5 : purement synthétique ; corpus de fine-tuning de TabPFN-TS-3 inconnu.
- Kairos (PreSTS, > 300 Md points réels + ≈ 15 Md synthétiques) : London Smart Meters, LCL, IDEAL, SMART, Residential
  Load/PV Power, Buildings900K, BDG-2 ×7, Australian Electricity, Elecdemand, **ERCOT Load**, Covid19 Energy, ELF, PDB,
  Sceaux, Borealis, GEF12/14/17, Wind, Spanish Energy. [annexe I.1](https://arxiv.org/html/2509.25826v3)
- TTM-r2 : Australian Electricity, London Smart Meters, Solar Power, Solar, Wind… ; TTM-r3 : sélection de
  GiftEvalPretrain + train GIFT-Eval + synthétique.
- MOMENT (Time Series Pile) : Informer (dont **Electricity**), 58 jeux Monash non nommés, UCR/UEA, TSB-UAD.
- Lag-Llama : Australian Electricity, **Electricity Hourly**, **London Smart Meters**, **Solar**, Wind Farms, ETT…
- FlowState : sous-ensembles de GIFT-Eval Pretrain et Chronos + synthétique CauKer.
- Aucune date de coupure publiée.

### Pièges (partie 3)
1. TabPFN-TS : fixer `LOCAL` (le README dit cloud par défaut, le code LOCAL : contradiction) ; couper la télémétrie ;
   CPU ≤ 5 000 lignes.
2. TTM : **aucune branche à 168 ni 336 pas** ; à 672 pas : 512 (troncature) ou 768-48 (r3) ; horizon 168 h à 15 min :
   branches à horizon 720 avec contexte ≥ 1 024.
3. FlowState : `min_context` = contexte maximal (2 048 ou 4 096) ; comportement avec 168–672 points non documenté.
4. Kairos : contradictions papier / config (patchs, 53 M vs 50,1 M) ; dépendances épinglées exactement.
5. Licences par variante : utiliser `ibm-granite/…`, jamais `ibm-research/…`.
6. MOMENT n'est pas un prévisionniste zero-shot au sens strict ; Lag-Llama : contexte entraîné de 32, AR coûteux.

### Incertain / à vérifier (partie 3)
- TabPFN-TS : paramètres de 3.5 ; checkpoint TS-3 ; dépôt HF non gated alors que `tabpfn` exige une connexion.
- Kairos : contexte réel, pas par passe, patchs par taille.
- TTM-r3 : sortie quantile réellement exposée par l'API en zero-shot ; exogènes en zero-shot.
- MOMENT : paramètres small/base ; jeux Monash inclus. Lag-Llama : historique requis par les lags.
- FlowState : padding des contextes courts ; covariables. Timestral : tout sauf poids et licence.
- LCL et London Smart Meters : même essai probable → à traiter comme une même source pour la contamination.
- Résumés de licences, pas un avis juridique.

## Sources
Toutes ouvertes par les sous-agents `doc-libs` le 2026-12-16 (liens ci-dessus).
