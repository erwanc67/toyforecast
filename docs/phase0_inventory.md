# Phase 0 : inventaire du benchmark zero-shot TSFM sur la charge électrique locale

- Programme : `programmes/tsfm-zeroshot-bench/plan.md` (v2.1 validé), cycle C0. Statut : **soumis au Gate 0**.
- Date : 2026-12-16.
- Sources (notes détaillées, toutes sourcées) :
  - `notes/tsfm-zs-fiches-modeles.md` : modèles ;
  - `notes/tsfm-zs-datasets.md` : datasets ;
  - `notes/tsfm-zs-contamination.md` : contamination ;
  - `notes/tsfm-zs-socle.md` : socle ;
  - `notes/tsfm-zs-litterature.md` : littérature.
- Ce document **propose** ; rien n'est tranché avant la validation du Gate 0. Les choix qui vous reviennent sont
  numérotés au §8.
- Rien n'a été installé ni exécuté : les compatibilités et les coûts sont lus dans la documentation, pas mesurés.
- Niveau de preuve : tout ce qui suit est de niveau **L** (documentation, papiers) ou de la déduction signalée.
- Données :
  - aucune donnée EXPESIGNO n'a été lue (H8 non tranché) ;
  - aucun fichier de données n'est copié ici.

## 1. Résumé pour décision
1. **Roster proposé** (§2.2) :
   - 13 modèles au niveau 1 ;
   - les tailles de Chronos-3 et de Toto 2.0 en niveau 1 sur les tâches clés (axe Q2a) ;
   - 9 modèles en niveau 2 ou optionnels.
   - Points d'attention :
     - TS-ICL et Timestral **ont des poids publics** : vous m'aviez demandé de vous le signaler ;
     - quatre licences de poids sont non commerciales.
2. **Datasets proposés** (§3.2) :
   - noyau : OPSD, EXPESIGNO (après accord GAEL), une source Liander (**à choisir** parmi A–G) ; ELECTER absent ;
   - extensions proposées : FeederBW, GoiEner, HEAPO, LCL (groupe témoin contaminé), Ausgrid ou Fluvius.
3. **Contamination** (§4) : à lire avant de choisir les datasets.
4. **Socle** (§5) : recommandation hybride :
   - fait maison : tâches, runner, stockage Parquet, SLURM ;
   - librairies pour les métriques et les tests.
   - GIFT-Eval est écarté comme socle.
5. **Réglages d'inférence** (§6) : figés par modèle. Plusieurs défauts constructeurs faussent la charge nette ou mélangent
   les séries d'un batch.
6. **Littérature** (§7) : au foyer horaire, aucun TSFM publié ne bat la « persistance Ensemble » de BuildingsBench en
   NRMSE/moyenne. Je propose de l'ajouter aux baselines.

## 2. Modèles

### 2.1 Fiches (synthèse ; détail et sources : `notes/tsfm-zs-fiches-modeles.md`)
| Modèle | Archi | Tailles | Ctx max | Covariables futures | Multivarié | Sortie | Licence poids | Env. (déduit de la doc) |
|---|---|---|---|---|---|---|---|---|
| Chronos-1 (T5) | enc-dec, génératif | 8–710 M (5) | 512 | non | non | 20 échantillons | Apache-2.0 | `chronos-forecasting` 3.0.0 |
| Chronos-Bolt | enc-dec, direct | 9–205 M (4) | 2 048 | non | non | 9 q | Apache-2.0 | idem |
| Chronos-2 | encoder-only, groupe | 119,5 M (+ small 28 M, synth 120 M) | 8 192 | oui | `group_ids` | 21 q | Apache-2.0 | idem |
| Chronos-3 | encoder-only, groupe | 24,7 M → 1,51 Md (5) | 32 768 | oui (+ texte via Bedrock : **exclu**) | oui | 103 q | Apache-2.0 | idem |
| TimesFM 1.0 / 2.0 | decoder-only | 200 M / 500 M | 512 / 2 048 | non | non | moyenne + q expérimentaux | Apache-2.0 | `timesfm==1.3.0`, **Python 3.11** isolé |
| TimesFM 2.5 | decoder-only | 200 M | 16 384 | XReg (régression linéaire externe) | non | point + 9 q | Apache-2.0 | `timesfm` 3.0.2 |
| TimesFM 3 | decoder-only, variables | ≈ 330 M | 15 360 | oui | natif ≤ 32 | point + 9 q | **non commerciale** | idem |
| Toto 1.0 | decoder-only | 151 M | 4 096 | oui | oui | échantillons | Apache-2.0 | `toto-ts` (torch==2.7.0, numpy 1.26) isolé |
| Toto 2.0 | decoder-only, une passe | 4 M → 2,45 Md (5) | 4 096 (entraîné) | **non** | `series_ids` | 9 q | Apache-2.0 | `toto-models`, Python ≥ 3.12 |
| Moirai 1.1 | encoder, any-variate | 14 / 91 / 311 M | 512 jetons | oui | oui | 100 échantillons | **CC BY-NC 4.0** | `uni2ts` 2.0.0, Python 3.12 (jax à épingler) |
| Moirai 2.0 small | decoder-only | 11,4 M | ≈ 8 192 pas (déduit) | contradictoire | non | 9 q | **CC BY-NC 4.0** | idem |
| TiRex | xLSTM | 35 M | 2 048 | non | non | 9 q | NXAI Community | `tirex-ts` 1.4.2 |
| TiRex-2 | xLSTM, variables | 38 M actifs | 8 192 | oui | oui | 9 q | Apache-2.0 | `tirex-2` 0.5.0 (API mouvante) |
| Sundial base | decoder-only, flow matching | 128 M | 2 880 | non | non | échantillons (défaut 1 !) | Apache-2.0 | `transformers==4.40.1`, remote code, isolé |
| TabPFN-TS | tabulaire (PFN) | ≈ 11 M (v2 ; 3.5 à vérifier) | 32 768 | futures connues seulement | non | 9 q | **non commerciale** | `tabpfn-time-series` 1.4.0, **mode LOCAL seulement** |
| Kairos | enc-dec | 10 / 23 / 50 M | 2 048 | non | non | 9 q | Apache-2.0 | isolé (numpy==2.2.5, transformers < 5) |
| TTM-r2 / r3 | MLP-Mixer | ≈ 1–35 M | branches fixes (pas de 168/336) | r3 : à vérifier | indép. canaux | ponctuel (r2) ; 9 q (r3) | Apache-2.0 (`ibm-granite`) | `granite-tsfm` 0.3.12 |
| FlowState | SSM + décodeur fonctionnel | 9–18 M | `min_context` = 2 048/4 096 | non | non | 9 q | Apache-2.0 | idem |
| Lag-Llama | decoder-only | 2,45 M | 32 | non | non | échantillons AR | Apache-2.0 | isolé (gluonts ≤ 0.14.4) |
| MOMENT | encoder (reconstruction) | ≤ 346 M | 512 | non | non | ponctuel | MIT | Python 3.11 isolé |
| TS-ICL (EDF) | — (non instruit) | — | — | — | — | — | **non commerciale** (poids et code) | `tsicl` 0.3.1 |
| Timestral (Mistral) | — (non instruit) | 5 / 28 / 123 / 209 M | — | — | — | — | Modified MIT | — |

Pièges majeurs (détail en §6) :
- Moirai 1.1 `patch_size="auto"` consomme h pas d'historique en plus ;
- TTM n'a pas de branche à 168 h ;
- FlowState exige un contexte minimal égal à son contexte maximal ;
- MOMENT ne prévoit en zero-shot que par reconstruction masquée ;
- TabPFN-TS en mode CLIENT envoie les séries dans le cloud de Prior Labs : **interdit** pour EXPESIGNO et ELECTER.

### 2.2 Roster proposé (à valider, question 2)
| Niveau | Modèles | Justification |
|---|---|---|
| **Niveau 1** (toutes les tâches de niveau 1) | Chronos-Bolt base, Chronos-2, Chronos-3 base, TimesFM 2.5, TimesFM 3, Toto 1.0, Toto 2.0 313m, Moirai 2.0 small, TiRex, TiRex-2, Sundial base, TabPFN-TS (local), **`chronos-2-synth`** (témoin synthétique) | couvre les familles demandées et quatre architectures (enc-dec, encoder-only, decoder-only, xLSTM), plus un PFN tabulaire ; covariables natives chez Chronos-2/3, TimesFM 3, TiRex-2, Toto 1.0 |
| **Axe taille Q2a** (tâches clés) | Chronos-3 ×5, Toto 2.0 ×5, Chronos-Bolt ×4 | intra-famille, poids publiés par le même éditeur ; Toto 2.0 base : aucune série publique en pré-entraînement |
| **Axe covariables Q2b** (poids fixés) | Chronos-2, Chronos-3, TimesFM 3, TiRex-2, Toto 1.0 ; TimesFM 2.5 XReg déclaré à part (mécanisme différent) | régimes 1 à 3 activés ou non avec les mêmes poids |
| **Niveau 2** | Chronos-1 (T5 base), TimesFM 1.0/2.0, Moirai 1.1 (patch fixé), Kairos, TTM-r3 (métriques ponctuelles et quantiles si l'API les expose) | coût d'environnement élevé ou redondance avec un successeur |
| **Optionnels** | FlowState, Lag-Llama, TS-ICL, Timestral | poids accessibles ; instruction minimale ; coupés en premier (ordre de coupe) |
| **Exclus proposés** | MOMENT (pas de prévision zero-shot au sens strict), Chronos-3 en mode texte (service externe), TabPFN-TS en mode CLIENT | — |

### 2.3 Modèle decoder-only du tracer bullet C2 (question 5)
Le modèle à recommander dépend surtout des installations, qui n'ont pas encore été testées.
- **Recommandé : TimesFM 2.5**, pour trois raisons :
  - même paquet que TimesFM 3 ;
  - Apache-2.0 ;
  - 200 M de paramètres, donc exécutable sur CPU.
  - Réglage obligatoire : `infer_is_positive=False` sur la charge nette.
- Alternative : **Toto 2.0 22m**. Son corpus est sans série publique, ce qui en fait un bon témoin non vu. Mais il
  exige Python ≥ 3.12 et n'accepte aucune covariable.

## 3. Datasets

### 3.1 Fiches (synthèse ; détail et sources : `notes/tsfm-zs-datasets.md`)
| Dataset | Échelle | Rés. | Période | Séries | ≥ 2 ans | Covariables | Licence | Effort |
|---|---|---|---|---|---|---|---|---|
| OPSD Household 2020-04-15 | foyers (6 résid.), PME | 1/15/60 min | 2015–2019 | 11 sites | certains | non | CC BY | ≤ 1 j |
| EXPESIGNO (privé) | foyers, Grenoble | — (non lu) | — | 165 retenus dans le papier | — | alertes DR (27), météo à acquérir (H9) | accord GAEL requis | — |
| ELECTER (Enedis) | — | — | — | — | — | — | confidentiel | pas d'accès (pipeline sans) |
| Liander : candidats A–G | voir §3.3 | | | | **aucun** | | | |
| FeederBW (Netze BW / KIT) | 200 départs BT | 1 min | 04/2023 → 03/2025 | 200 | oui (juste) | météo ICON-D2 observée | CC BY 4.0 | 1–2 j |
| GoiEner | foyers (Pays basque) | 1 h | 2014 → 2022 | ≈ 25 000 (snippet) | oui | métadonnées | CC BY 4.0 ou BY-SA (à vérifier) | ≈ 1 j |
| HEAPO | 1 408 foyers avec PAC (Zurich) | 15 min | 11/2018 → 03/2024 | 1 408 | partie | 8 stations météo | CC BY 4.0 | ≈ 1 j |
| Low Carbon London (LCL) | foyers | 30 min | 2011 → 2014 | 5 567 | oui | tarifs | CC BY 4.0 | ≤ 1 j |
| Ausgrid Solar Home | 300 foyers PV | 30 min | 2010 → 2013 | 300 | oui | non | CC BY (snippet) | ≤ 1 j (miroir) |
| Fluvius | 2 400 compteurs | 15 min | 2024 | 2 400 | non | indicateurs PV/PAC/VE | open data Fluvius | ≤ 1 j |
| BuildingsBench (réels) | bâtiments, foyers | 1 h | 2006–2018 | 7 jeux | variable | — | variable | ≤ 1 j |
| SGSC, SSEN, UKPN, Suisse, Slovaquie, Irlande | voir la note | | | | | | | > 1 j ou accès incertain |

### 3.2 Sélection proposée (à valider, question 3)
- Noyau :
  - **OPSD** : point de contrôle `grid_import`, plus les tâches T-ctrl et T-cons ;
  - **EXPESIGNO** : après accord GAEL ; données synthétiques au même format d'ici là ;
  - **une source Liander** : votre choix, question 1 ;
  - ELECTER : sans accès.
- Extensions (6 à 10 datasets au total) :
  - **FeederBW** : départs BT, frais pour la plupart des modèles ; voir §4 pour Chronos-2/3 ;
  - **GoiEner** : foyers, long, hors corpus connus ;
  - **HEAPO** : PAC, météo de stations ;
  - **LCL** : groupe témoin **contaminé connu**, utile au contrôle E12 ;
  - **Ausgrid** ou **Fluvius** : PV et diversité géographique ; Fluvius n'a qu'un an.
- Différé : SGSC, SSEN et UKPN (accès par connexion), car leur préparation dépasse un jour ou leur accès est incertain.
- Couverture d'échelle : poste et HTA seulement via Liander (A ou B) ; départ BT via FeederBW ; foyer via les autres.

### 3.3 Source Liander (question 1 : tous les candidats, sans recommandation)
**Aucun candidat Liander n'atteint 2 ans par série.** Quel que soit le choix, il faudra soit un protocole dérogatoire
à un an (baselines entraînées absentes des cellules du holdout saisonnier, Q-G0-4), soit une demande de données à Liander.

| Candidat | Contenu | Pour | Contre |
|---|---|---|---|
| A. Liander 2024 sur HF (OpenSTEF) | 55 cibles MT/poste/transfo/parcs, 15 min, 2024 | seul jeu avec **prévisions météo versionnées** (régime 2 sans oracle) ; prix ; protocole OpenSTEF publié ; CC BY 4.0 ; publié en octobre 2025 | 1 an ; benchmark public, donc exposé aux futurs corpus |
| B. STORM onderstation | 180 postes, 15 min, 1 an (2020 ou 2021) | échelle poste, nombre de séries | conçu pour les anomalies ; pas de covariables ; URL et licence non vérifiées |
| C. « Liander 2024 » au sens kleinverbruik | volumes annuels au 1/1/2024 | — | inutilisable (pas infra-journalier) ; à écarter si c'est ce que désignait la mission |
| D. Zonnedael | ≈ 80 foyers, 15 min, 2012–2014 | seul jeu Liander à l'échelle foyer | ≈ 22 mois ; manquants remplacés par des moyennes ; licence non vérifiée |
| E. Profils SBI GV 2023 | profils agrégés normalisés | tertiaire | pas des séries de sites |
| F. Kleinverbruik annuel | volumes annuels | — | pas infra-journalier |
| G. Compilation tierce Weijie1996 (HF) | foyers NL et autres | prêt à l'emploi | non officielle, provenance non documentée |

## 4. Contamination
Détail, sources et cases « déduction » : `notes/tsfm-zs-contamination.md`.

- **OPSD household : non vu** par les modèles entraînés sur LOTSA ou GiftEvalPretrain.
  - Les sous-ensembles `residential_load_power`, `residential_pv_power` et `solar_power` viennent de SwitchDin, via
    Monash, et de l'AEMO, pas d'OPSD (vérifié).
  - Prudence : contamination indirecte possible ; le corpus de Moirai 1.1 n'est pas décrit.
- **Contaminés connus** : LCL / London Smart Meters, vu par presque tous les modèles ; Electricity UCI, vu par les
  familles Chronos, TimesFM 1.0 et Lag-Llama ; BuildingsBench réels, vus par LOTSA et GEP. → Groupe témoin contaminé,
  exclu des affirmations zero-shot.
- **Inconnus ou improbables** : Liander, Fluvius, GoiEner, HEAPO et SGSC ne figurent dans aucun corpus documenté.
  Moirai 2.0 et Toto restent opaques (télémétrie interne).
- **Ausgrid : sources en désaccord**. Il est absent de la liste LOTSA, mais Meyer et al. l'attribuent aux corpus de
  Moirai, Sundial et Lag-Llama. → Statut « inconnu ».
- **Non vus par construction** : EXPESIGNO (privé) ; FeederBW (publié après tous les modèles, et absent du corpus de
  Chronos-3).
- **Contrôle temporel (E12)** : seul Chronos-3 publie une coupure (2025-01-15). Un seul couple est solide :
  **Chronos-3 × FeederBW**.
  - Comparaison janvier–mars 2025 contre janvier–mars 2024.
  - C'est un test de fuite **indirecte**, puisque FeederBW n'est pas dans le corpus.
- **Couples conditionnels** : TimesFM 2.5 / 3, Chronos-2 et Toto 1.0 × FeederBW et Liander 2024, avec pour borne
  déduite la fin de GiftEvalPretrain (≤ 2024-10-14).
  - Liander, HEAPO, GoiEner et OPSD ne sont pas éligibles avec Chronos-3 : toute leur période précède sa coupure.
  - Si FeederBW n'est pas retenu, E12 est « non statuable » sur coupure publiée.
- **Témoins sans séries publiques** : `chronos-2-synth`, Toto 2.0 base, TabPFN-TS.

| Dataset | Moirai 1.x | TimesFM 2.0 | GEP : TimesFM 2.5/3, Toto 1.0, TiRex | Chronos-1/Bolt | Chronos-2 | Chronos-3 | Témoins |
|---|---|---|---|---|---|---|---|
| OPSD | non vu (1.1 : inconnu) | non vu | non vu (déd.) | inconnu / non listé | non vu (déd.) | non vu | non vu |
| LCL | vu | vu | vu | vu (Chronos-1) ; Bolt inconnu | vu | vu | non vu |
| BuildingsBench réels | vu | à vérifier | vu | non listé | inconnu | non listé | non vu |
| Electricity UCI | inconnu | inconnu | inconnu | vu (Chronos-1) ; Bolt inconnu | vu | vu | non vu |
| Ausgrid | désaccord | inconnu | inconnu | inconnu | inconnu | non listé | non vu |
| Liander, Fluvius, GoiEner, HEAPO | non listés | non listés | inconnu, improbable | non listés | non listés | non listés | non vu |
| FeederBW, EXPESIGNO | non vu (construction) | idem | idem | idem | idem | idem | non vu |

## 5. Socle (question 4 ; détail : `notes/tsfm-zs-socle.md`)
**Recommandation : option A, hybride.**
- Fait maison :
  - les tâches, avec un schéma calqué sur `fev.Task` ;
  - le runner, avec un environnement isolé par famille, qui écrit ses prévisions en Parquet ;
  - le recalcul des métriques sans relancer les modèles ;
  - la génération des scripts SLURM avec reprise.
- Métriques : MASE, WQL et SQL de `fev` (version épinglée, car son API change d'une version à l'autre) ou
  `utilsforecast` ; CRPS de `scoringrules` ; skill pivot calculé par nous.
- Tests :
  - DM-HLN : `dieboldmariano` 1.1.0, à adapter à la perte quantile et à tester unitairement ;
  - correction de Holm : `statsmodels` avec `method='holm'` explicite, car le défaut est Holm-Šidák ;
  - Friedman : `scipy`, peu fiable pour 10 blocs ou moins ;
  - Nemenyi et diagramme CD : `scikit-posthocs` ;
  - bootstrap par blocs : `arch`, avec `seed`.
- Écartés :
  - **GIFT-Eval** : c'est un jeu de données et un classement, pas un cadre extensible à nos covariables ;
  - **fev de bout en bout** : il ne sauvegarde pas les prévisions et n'a pas de CRPS. Son exécution par modèle via
    `uv` entre en conflit avec `uni2ts`.
- Nouvelles dépendances, à valider dans l'annexe C : `fev` ou `utilsforecast`, `scoringrules` (Python ≥ 3.12),
  `dieboldmariano`, `statsmodels`, `scikit-posthocs`, `arch`.

## 6. Tableau des réglages d'inférence (proposé, à figer au Gate 0 ; question 6)
Chaque réglage est écrit dans les métadonnées Parquet de chaque prévision. Le test d'invariance à la composition du
batch s'applique à tous les modèles qui acceptent un batch.

| Modèle | Réglages imposés | Raison |
|---|---|---|
| Chronos-1 (T5) | `num_samples=100` (défaut 20) ; température 1, top_k 50 ; contexte tronqué à 512 (déclaré à 15 min) ; rollout au-delà de 64 pas (déclaré) | échantillons suffisants pour CRPS ; troncature et rollout documentés |
| Chronos-Bolt | quantiles 0,1…0,9 ; rollout au-delà de 64 pas (déclaré) | — |
| Chronos-2 | `cross_learning=False` en univarié ; quantiles 0,1…0,9 | évite la fusion du batch |
| Chronos-3 | `cross_learning=False` (défaut True) ; `clip_nonnegative=False` sur la charge nette ; `symmetric_averaging`, `snap_integers`, `context_upsampling`, `nan_context_fallback` : valeur déclarée (défaut constructeur, sauf décision contraire) ; mode texte interdit | défauts qui mélangent le batch ou écrasent les valeurs négatives |
| TimesFM 1.0 / 2.0 | contexte 512 / 2 048 ; rollout au-delà de 128 pas | — |
| TimesFM 2.5 | `infer_is_positive=False` sur la charge nette ; `use_continuous_quantile_head=True` ; `max_context`, `max_horizon` explicites ; `fix_quantile_crossing=True` | défauts à 0 ou à False dans `ForecastConfig` |
| TimesFM 3 | `make_positive=False` sur la charge nette ; `use_symmetric_averaging` déclaré ; révision HF figée (poids modifiés le 27/11/2026) | — |
| Toto 1.0 | `num_samples=100` (défaut None → moyenne seule) ; padding au multiple du patch testé | — |
| Toto 2.0 | 9 quantiles ; `series_ids` distincts en univarié | — |
| Moirai 1.1 | `patch_size` fixé (32 en horaire, déclaré) au lieu de `"auto"` ; `num_samples=100` | `"auto"` consomme h pas d'historique supplémentaire |
| Moirai 2.0 | rollout au-delà de 64 pas (déclaré) | — |
| TiRex / TiRex-2 | rollout déclaré ; version `tirex-2` épinglée | API mouvante |
| Sundial | `num_samples=100` (défaut 1) | sinon pas de distribution |
| TabPFN-TS | mode **LOCAL** forcé ; télémétrie coupée ; ≤ 5 000 lignes sur CPU | confidentialité des données |
| TTM | branche de contexte inférieure la plus proche (512 pour 168 h à 15 min) ; écart déclaré | pas de branche 168/336 |
| Lag-Llama, FlowState | `num_samples=100` (Lag-Llama) ; comportement de FlowState sur contexte court à tester | — |

Nombre d'échantillons par modèle génératif (question 11) : 100 proposé partout (le papier de Toto 1.0 en utilise 256).
Coût à mesurer au Gate 1.

## 7. Littérature : positionnement (détail : `notes/tsfm-zs-litterature.md`)
- Déjà publié :
  - classement univarié sur BuildingsBench ;
  - foyers DE/UK avec exclusions de contamination (Meyer et al., arXiv 2410.09487) ;
  - départs BT avec ablation de la météo à poids fixés (Kaas et al., 2607.01966), sur des données qui sont
    vraisemblablement FeederBW.
- Ce qui manque : covariable DR et placebo (aucun précédent trouvé) ; multivarié à poids fixés en local ;
  contamination vérifiée par modèle ; skill avec IC contre plusieurs références saisonnières.
- NRMSE (question 7) : dans le champ du bâtiment, la définition dominante est **RMSE / moyenne** (BuildingsBench :
  médiane par série). FETS utilise la moyenne de |y|, plus robuste en charge nette. Aucun papier lu ne normalise par
  l'étendue. Proposition : NRMSE principal = RMSE / moyenne(|y|) sur la fenêtre de test, par série, en médiane ;
  RMSE / moyenne(y) en comparabilité avec BuildingsBench et le point de contrôle OPSD ; étendue en sensibilité.
- Ordre de grandeur au foyer horaire J+1 : NRMSE/moyenne de 75 à 100 %. **Un skill > 30 % contre J-7** serait hors de
  la fourchette publiée et serait traité comme une fuite possible (règle du gain suspect).
- Proposition (question 8) : ajouter la baseline **« persistance Ensemble »** de BuildingsBench (moyenne des 7 derniers
  jours à la même heure). Sur les foyers, c'est la baseline la plus difficile publiée.

## 8. Questions du Gate 0 (numérotées)
1. **Source Liander** : lequel des candidats A à G (§3.3), ou aucun ? Et, faute de 2 ans de données, protocole
   dérogatoire à un an ou demande de données à Liander ?
2. **Roster** (§2.2) : validez-vous les niveaux, les exclusions (MOMENT, Chronos-3 en mode texte) et l'inclusion de
   TS-ICL et Timestral en optionnels ? Leurs poids sont publics : TS-ICL sous licence non commerciale, Timestral sous
   Modified MIT.
3. **Datasets** (§3.2) : quelles extensions retenir parmi FeederBW, GoiEner, HEAPO, LCL, Ausgrid et Fluvius ?
4. **Socle** (§5) : validez-vous l'option hybride et les nouvelles dépendances ?
5. **Modèle decoder-only du tracer bullet C2** : TimesFM 2.5 (recommandé) ou Toto 2.0 22m ?
6. **Réglages d'inférence** (§6) : validez-vous le tableau ? Pour Chronos-3, faut-il garder les défauts constructeurs
   de `symmetric_averaging`, `snap_integers` et `context_upsampling`, ou les désactiver ?
7. **NRMSE (H5)** : principal = RMSE / moyenne(|y|) par série en médiane, RMSE / moyenne(y) en comparabilité, étendue
   en sensibilité ?
8. **Baseline « persistance Ensemble »** : l'ajouter ?
9. **Contamination** (§4) : groupe de comparaison de E12.
   - Proposé : les témoins `chronos-2-synth`, Toto 2.0 base et TabPFN-TS, plus les baselines.
   - Couples : Chronos-3 × FeederBW seul, ou aussi les couples conditionnels sur la borne de GiftEvalPretrain ?
   - OPSD est-il traité comme « non vu » avec une note de prudence ?
   - LCL sert-il de témoin contaminé ?
10. **Périodes de test et blocs saisonniers** par dataset ; **N de l'agrégat** du niveau 1. Proposé, à confirmer dans
    la spec C2 : dernière année de chaque dataset en test (blocs hiver, été, mi-saison) et N ∈ {10, 50} quand le
    nombre de séries le permet.
11. **Nombre d'échantillons** par modèle génératif : 100 ?
12. **DR (E7c)** : nombre minimal d'alertes dans la période de test pour que E7c ne soit pas exploratoire, et marge δ du
    placebo (TOST). Ces deux valeurs ne peuvent pas être calculées sans lire les données EXPESIGNO ; elles dépendent
    donc de H8.
13. **Stockage des prévisions brutes (H6)** : emplacement hors dépôt, en local et sur Jean Zay.
14. **EXPESIGNO sur GitHub (H8)** : option [A] (l'accord GAEL couvre ce stockage) ou [B] (dépôt recréé sans
    `expesigno/`) ? Tant que vous n'avez pas répondu, je ne lis aucun fichier EXPESIGNO.
15. **ECMWF (H9)** : emplacement des prévisions et conditions d'accès MARS (requis au Gate 1).
16. **ELECTER** : où et comment les données sont-elles disponibles ? Le pipeline tourne sans en attendant.

## 9. Hypothèses H1 à H10 (état au Gate 0)
| # | État |
|---|---|
| H1 | levée (cible du contrôle `grid_import` ; T-ctrl et T-cons en tâches séparées) |
| H2 | OPSD accessible (SHA256SUMS 20/20 OK) ; EXPESIGNO en attente de l'accord GAEL ; ELECTER sans accès |
| H3 | 1 500 h H100 (défaut) |
| H4 | pas d'échéance dure (défaut) |
| H5 | proposition au §7, question 7 |
| H6 | ouverte, question 13 |
| H7 | levée (alertes à J−1 19:00–19:30) |
| H8 | ouverte, question 14 |
| H9 | ouverte, question 15 ; stations Météo-France et ERA5 évaluées au Gate 1 |
| H10 | seuil de couverture fixé dans la spec C2 ; effectif rapporté à côté de 165 |
