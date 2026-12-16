# Contamination : corpus de pré-entraînement × datasets candidats
- Question : quels datasets candidats chaque modèle a-t-il vus en pré-entraînement ? Avec quelle date de coupure ? Quels
  couples se prêtent au contrôle temporel avant/après (M2, E12) ?
- Date : 2026-12-16 · Sous-agent : litterature, qui complète les corpus de `notes/tsfm-zs-fiches-modeles.md`
- Programme : `tsfm-zeroshot-bench`, cycle C0, commande 3/5
- Niveau de preuve : L. Les cases « déduction » ne sont pas sourcées directement.

## Synthèse
1. **OPSD household n'a pas été vu via LOTSA ni via GiftEvalPretrain** (vérifié sur sources primaires).
   - Origine de `residential_load_power` (271 séries) et `residential_pv_power` (233 séries) : Bergmeir, Bui, de Nijs,
     Stuckey, *Residential power and battery data*. Ce sont des données clients SwitchDin au pas de 1 min, diffusées par
     Monash ([Zenodo 8219786](https://zenodo.org/records/8219786), 2023-08-07, CC BY 4.0). Le papier LOTSA les cite ainsi
     dans sa Table 17 ([arXiv 2402.02592](https://arxiv.org/html/2402.02592)).
   - Origine de `solar_power` : Monash « Solar 4 seconds », de l'AEMO ([Zenodo 4656027](https://zenodo.org/records/4656027)).
   - Aucune de ces sources ne mentionne OPSD ni Konstanz. Le volume (271 et 233 séries) est d'ailleurs incompatible avec
     les 6 foyers OPSD.
   - Concorde avec Meyer et al. ([2410.09487v3](https://arxiv.org/html/2410.09487v3)), qui déclarent OPSD absent des
     pré-entraînements, sans audit documenté.
2. **Groupe contaminé connu** :
   - LCL / London Smart Meters : vu par Moirai 1.x, TimesFM 2.0, Chronos-2, Chronos-3, et par les modèles entraînés
     sur GiftEvalPretrain ;
   - Electricity UCI : vu par Chronos-2, Chronos-3, et plusieurs autres modèles d'après les fiches modèles.
3. **Seul Chronos-3 publie une date de coupure** (2025-01-15). Les autres n'en publient pas. Pour les modèles entraînés
   sur GiftEvalPretrain, on dispose d'une borne déduite : le corpus est antérieur au 2024-10-14, date de l'arXiv de
   GIFT-Eval.
4. Liander, Fluvius, GoiEner, HEAPO, FeederBW et SGSC n'apparaissent dans aucun corpus documenté ouvert.
   - Moirai 2.0 (données opérationnelles Salesforce), Toto (télémétrie Datadog) : opaques, jugés improbables.
   - EXPESIGNO est non vu par construction : données privées, non publiées.
5. Sources incomplètes :
   - Chronos-2 reconnaît un **recouvrement partiel avec des parties train de GIFT-Eval** sans publier la liste ;
   - TimesFM 3 retire de GiftEvalPretrain les recouvrements avec fev-bench ;
   - la fiche de Moirai 1.1 ne décrit pas son corpus.

## Tableau modèle × dataset (vu / non vu / inconnu)
Sources :
- LOTSA = [lotsa_data](https://huggingface.co/datasets/Salesforce/lotsa_data) ;
- C2 = [arXiv 2510.15821](https://arxiv.org/html/2510.15821) Table 6 ;
- C3 = [TRAINING_DATA.md](https://huggingface.co/amazon/chronos-3-base/blob/main/TRAINING_DATA.md) ;
- TFM2 = [fiche](https://huggingface.co/google/timesfm-2.0-500m-pytorch) ;
- GEP = liste GiftEvalPretrain (`notes/tsfm-zs-fiches-modeles.md`) ;
- autres modèles : `notes/tsfm-zs-fiches-modeles.md`.

| Dataset | Moirai 1.0/1.1 | TimesFM 2.0 | TimesFM 2.5 / 3, Toto 1.0, TiRex(-2), FlowState, TTM-r3 (GEP) | Chronos-1 / Bolt | Chronos-2 | Chronos-3 | Kairos | Lag-Llama | Toto 2.0 base, TabPFN-TS, `chronos-2-synth` |
|---|---|---|---|---|---|---|---|---|---|
| OPSD household | non vu (LOTSA ; residential_* = SwitchDin) ; 1.1 : inconnu (corpus non décrit) | non vu (idem) | non vu (déduction : GEP dérivé de LOTSA) | inconnu (Bolt : corpus non nommé) ; Chronos-1 non listé | non vu (déduction) | non vu (C3) | non vu (annexe I.1, liste sans OPSD ; déduction) | non listé | non vu (pas de série publique ; synthétique) |
| LCL / London Smart Meters | **vu** (LOTSA) | **vu** (TFM2) | **vu** (GEP) | **vu** (Chronos-1, Benchmark I) ; Bolt inconnu | **vu** (C2) | **vu** (C3) | **vu** | **vu** | non vu |
| BuildingsBench réels (BDG-2, SMART, IDEAL…) | **vu** (LOTSA) | « buildings » : contenu à vérifier | **vu** (GEP ; sous-ensemble filtré pour TimesFM 3) | non listé | inconnu (B900K synthétique seulement listé) | non listé (B900K seulement) | **vu** | non listé | non vu |
| Electricity UCI | inconnu (LOTSA l'exclut selon la fiche Moirai 1.0) | inconnu (TimesFM 1.0 : vu) | inconnu | **vu** (Chronos-1) ; Bolt inconnu | **vu** | **vu** | non listé | **vu** | non vu |
| Ausgrid Solar Home | **désaccord** : absent de LOTSA, mais présent dans Moirai(-MoE), Sundial, Lag-Llama d'après Meyer et al. Table III | inconnu | inconnu | inconnu | inconnu | non listé | non listé | désaccord (Meyer et al.) | non vu |
| Liander 2024, Fluvius, GoiEner, HEAPO, SGSC | non listés | non listés | inconnu, improbable (aucun nom) | non listés | non listés | non listés | non listés | non listés | non vu |
| FeederBW | non vu par construction (publié en 2025-12 / 2026) | idem | idem (Moirai 2.0 : télémétrie non datée → inconnu, improbable) | idem | non vu (publié après la sortie) | non vu (non listé ; publié après la sortie) | idem | idem | non vu |
| EXPESIGNO | non vu par construction (privé) | idem | idem | idem | idem | idem | idem | idem | idem |

Risque résiduel, au-delà du tableau : la contamination **indirecte**, par des séries corrélées de la même période.
- Chronos-3 a vu des séries réseau nationales (Elexon, Elia, Energinet, NESO, ONS, EIA) et de la météo jusqu'à 2025.
- VOLT (arXiv 2612.10678, non lu) serait pré-entraîné en partie sur OPSD. Il n'est pas au roster.

## Coupures et dates de sortie
| Modèle | Coupure | Sortie |
|---|---|---|
| Chronos-3 | **2025-01-15** (publiée) | poids HF 2026-11-27 |
| Chronos-2 | non publiée | arXiv 2025-10-17 |
| Moirai 1.0 / 1.1 / 2.0 | non publiée | 2024-02 / poids 2024-06-14 / 2025-11 |
| TimesFM 2.0 / 2.5 / 3 | non publiée ; GEP ≤ 2024-10-14 (déduit) ; Pageviews → 11/2023 | 2024-12-24 / 2025-09-02 / 2026-08-24 (dates HF) |
| GiftEvalPretrain | non datée | arXiv 2024-10-14 |
| Autres | non publiées | voir `notes/tsfm-zs-fiches-modeles.md` |

Dates des datasets :
- OPSD : version 2020-04-15 ; `grid_import` résidentiel de 2015-04 à 2019-05, selon le foyer
  (`refs/opsd_checkpoint_v0.md`). Meyer et al. n'utilisent que la période 04/2015 → 09/2017.
- Liander 2024 : 2024-01-01 → 2025-01-01.
- HEAPO : 2018-11 → 2024-03, publié le 2025-03-24.
- GoiEner : 2014-11 → 2022-06, publié le 2022-12-01.
- FeederBW : 2023-04-01 → 2025-03-31. Record Zenodo v1.0 du 2025-12-05 (note datasets), v1.1 du 2026-04-13.
- Fluvius : date à vérifier.

**Publiés après la sortie d'un modèle**, donc non vus par construction sauf jeu antérieur contenant les mêmes séries :
- FeederBW : après tous les modèles du roster, sauf Chronos-3 et TimesFM 3, sortis en 2026 mais dont les corpus ne le
  listent pas ;
- HEAPO : après Moirai 1.x et TimesFM 2.0.

## Couples éligibles au contrôle temporel (E12)
1. **Chronos-3 × FeederBW**, seul couple adossé à une coupure publiée.
   - Avant : 2023-04-01 → 2025-01-14.
   - Après : 2025-01-15 → 2025-03-31, soit environ 2,5 mois d'hiver.
   - Pour neutraliser la saison, comparer janvier–mars 2025 à janvier–mars 2024.
   - FeederBW n'est pas dans le corpus. Le test mesure donc une fuite **indirecte**, par les séries réseau et la
     météo partagées.
2. Chronos-3 × Liander 2024, HEAPO, GoiEner, OPSD : **non éligibles**, car toute leur période précède la coupure.
3. Couples **conditionnels**, sur une borne déduite : TimesFM 2.5 / 3, Chronos-2, Toto 1.0 × FeederBW et × Liander 2024.
   - Il faut d'abord mesurer le dernier horodatage effectif de GiftEvalPretrain.
   - Si l'on s'en sert, l'affirmation est à déclarer comme fondée sur une borne déduite.
   - Moirai 2.0 est exclu : sa télémétrie n'est pas datée.
4. Témoins sans exposition aux séries publiques : `chronos-2-synth`, Toto 2.0 base, TabPFN-TS.

## Implications pour le protocole
- OPSD : « non vu », avec une note de prudence (contamination indirecte possible, VOLT non lu).
- LCL et Electricity UCI : marqués « vus ». Ils servent de groupe témoin contaminé et sont exclus des affirmations
  zero-shot.
- E12 : il n'existe qu'un couple solide (Chronos-3 × FeederBW, test de fuite indirecte, comparaison saison contre
  saison). Les autres couples sont conditionnels.
- Le seuil « non statuable » du plan s'applique si FeederBW n'est pas retenu.

## À vérifier
1. Dernier horodatage effectif de GiftEvalPretrain ; liste de ses configs ; différences avec LOTSA.
2. Ausgrid dans un corpus (Lag-Llama, Sundial, Moirai-MoE).
3. Corpus de Moirai 1.1.
4. Jeux fev-bench retirés par TimesFM 3.
5. Dates de sortie et de coupure des autres modèles (Toto, TiRex, Sundial, Kairos, TTM, FlowState).
6. Date du jeu Fluvius ; date de publication de Liander 2024.
7. Pays des foyers SwitchDin.
8. VOLT (2612.10678) et son usage d'OPSD.
9. Les cases « Chronos-1/Bolt » et « Kairos » × OPSD ne reposent que sur l'absence du nom dans les listes.

## Sources
Liens ci-dessus, plus [GiftEvalPretrain](https://huggingface.co/datasets/Salesforce/GiftEvalPretrain),
[Moirai 1.1](https://huggingface.co/Salesforce/moirai-1.1-R-base), [Moirai 2.0](https://huggingface.co/Salesforce/moirai-2.0-R-small),
[TimesFM 2.5](https://huggingface.co/google/timesfm-2.5-200m-pytorch), [TimesFM 3](https://huggingface.co/google/timesfm-3.0-pytorch),
[Liander 2024](https://huggingface.co/datasets/OpenSTEF/liander2024-energy-forecasting-benchmark),
[FeederBW arXiv](https://arxiv.org/abs/2602.03521), [FeederBW Zenodo](https://zenodo.org/records/19550073),
[HEAPO](https://zenodo.org/records/15056919), [GoiEner](https://zenodo.org/records/7362093),
[OPSD](https://data.open-power-system-data.org/household_data/2020-04-15). Ouvertes par le sous-agent le 2026-12-16.
