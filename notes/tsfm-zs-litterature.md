# Littérature : TSFM en zero-shot sur la charge électrique locale
- Question : quels travaux évaluent des TSFM (zero-shot, et fine-tuning à part) sur la charge locale (foyer, bâtiment,
  départ, poste) ; protocoles, normalisations (NRMSE), résultats, contamination, covariables et multivarié à poids fixés.
- Date : 2026-12-16 · Sous-agent : litterature (« Lu » = HTML ou résumé seulement)
- Programme : `tsfm-zeroshot-bench`, cycle C0, commande 5/5
- Niveau de preuve : tout est **L faible** (comparaisons de systèmes publiées), sauf les ablations de covariables à
  poids fixés signalées.

## Synthèse
1. Bâtiment commercial et départ BT : les TSFM zero-shot battent la persistance ; Chronos-2 premier dans les études 2026
   qui l'incluent.
2. **Foyer : résultats contradictoires selon la métrique et la référence** : en NRMSE/moyenne sur BuildingsBench, aucun
   TSFM zero-shot ne bat la « persistance Ensemble » (moyenne des 7 derniers jours à la même heure) ; en MAE
   z-normalisée ou en skill relatif au seasonal naive, Chronos-Bolt, TimesFM, Chronos-2 la battent.
3. Contamination : LCL, IDEAL, BDG-2, UCI Electricity sont dans plusieurs corpus ; peu de papiers les excluent.
4. Covariables à poids fixés : rares et contradictoires (gain sur départs BT avec météo quasi observée ; nul sur foyers
   ESHED-38). **Aucun papier ne teste une covariable DR**, ni de placebo.
5. NRMSE la plus courante dans le champ bâtiment : **RMSE / moyenne (= CV-RMSE)** ; aucun papier lu ne normalise par
   l'étendue. Benchmarks généralistes : skill relatif au seasonal naive (moyenne géométrique).

## Littérature
| Titre | Année | Lien | Lu | Protocole | Résultat clé | Limites |
|---|---|---|---|---|---|---|
| BuildingsBench (NREL, NeurIPS D&B) | 2023 | [2307.00142](https://arxiv.org/abs/2307.00142) | HTML | horaire, 168 h → 24 h ; 953 foyers réels, 970 commerciaux ; NRMSE/moyenne médiane ; persistances J-1, J-7, Ensemble | zero-shot (modèle maison) : commercial 13,31 % vs 16,68 % ; résidentiel 79,34 % vs 77,88 % (Ensemble) : **ne bat pas** | pré-entraînement simulé ; US ; pas de météo |
| Dépôt samy101 (TSFM sur BuildingsBench) | ≈ 2024 | [GitHub](https://github.com/samy101/time-series-foundation-models-for-load-forecasting) | README | protocole BuildingsBench, univarié | résidentiel : TimesFM 86,54, Chronos 87,85, Moirai 94,98, Lag-Llama 102,88 vs persistance Ensemble 78,54 | papier associé (BuildSys 2024) non lu ; normalisation à vérifier ; contamination non traitée |
| Meyer et al., IEEE Access | 2024–26 | [2410.09487](https://arxiv.org/abs/2410.09487) | HTML | ≈ 314 foyers horaires (IDEAL, Basse-Saxe sans PV, Sud Allemagne, REFIT) ; contextes 24–168 h ; horizons 24–168 h ; MAE z-norm., DM | 24 h : Chronos-Bolt et TimesFM 0,478 vs SeasonalAverage 0,539, Naive 0,718 ; gain croissant avec le contexte ; Moirai, Lag-Llama < SeasonalAverage | **contamination traitée** (exclusions) ; univarié ; contexte ≤ 168 h |
| Bose et al. | 2024 | [2411.14421](https://arxiv.org/abs/2411.14421) | HTML | ComStock simulé, 15 min | TimesFM zero-shot < TimesNet ; fine-tuné meilleur | synthétique ; covariables aux baselines seulement |
| Park et al. (MERL) | 2025 | [2506.00630](https://arxiv.org/abs/2506.00630) | HTML | 1 bureau, 15 min, 24 h → 6 h, MASE | zero-shot médiocre si contexte ≤ 48 h | un bâtiment ; signaux de zone |
| Mulayim et al. | 2025 | [2506.11250](https://arxiv.org/abs/2506.11250) | HTML | ecobee, UCI, Smart* ; RMSE brute | UCI : Chronos meilleur, mais UCI dans son corpus ; covariables : gain faible ou nul | modèles 2024 |
| Liang et al. (CCL) | 2024 | [2412.17285](https://arxiv.org/abs/2412.17285) | HTML | BDG-2, UCI ; CV-RMSE | TTM zero-shot 0,409 | incohérences ; contamination non traitée |
| Lin et al. (TU Delft) | 2024 | [2412.12834](https://arxiv.org/abs/2412.12834) | HTML | 12 jeux dont OPSD Allemagne et **Liander open data** ; 3 j → 24 h | Chronos devant GP et SVR | **pas de persistance** ; pas de tests |
| Kaas et al. (KIT, Netze BW) | 2026 | [2607.01966](https://arxiv.org/abs/2607.01966) | HTML partiel | 200 départs BT, 15 min, 2 semaines → 4 j | Chronos-2 MAE 3,84 vs XGBoost+ 4,18 ; couverture 90 % : 89,8 % ; **ablation météo à poids fixés** : 3,84 → 4,81 sans | météo ex post ; contamination par argument de date |
| Neupane (ESHED-38) | 2026 | [2611.14535](https://arxiv.org/abs/2611.14535) | HTML | 38 foyers, **journalier**, Friedman/Nemenyi | Chronos-2 skill ≈ 25 % vs seasonal naive hebdo ; météo : aucun gain | météo suspecte ; une ville |
| Kaljevic et al. | 2026 | [2610.07232](https://arxiv.org/abs/2610.07232) | HTML | charges système, covariables bruitées | Chronos-2 en tête sans bruit, moins robuste avec | pas local ; contexte choisi a posteriori |
| Pendyala et al. | 2026 | [2609.06656](https://arxiv.org/abs/2609.06656) | HTML | ISO-NE, ENTSO-E, journalier | covariables : gain ISO-NE, nul ENTSO-E | pas local |
| FETS (Obermeier et al.) | 2026 | [2604.22328](https://arxiv.org/abs/2604.22328) | HTML | 54 couples ; **NRMSE = RMSE / moyenne(\|y\|)** ; météo ECMWF IFS archivée ≥ 9 h avant l'origine | Chronos-2 0,472, TiRex-2 0,474, XGBoost 0,611 | **contrôle de contamination** ; multivarié exclu |
| fev-bench | 2025–26 | [2509.26468](https://arxiv.org/abs/2509.26468) | HTML | 100 tâches dont 26 énergie (sans foyer) ; skill = 1 − moyenne géométrique des ratios bornés [0,01 ; 100] | Chronos-2 skill SQL 47,3 % | contamination auto-déclarée |
| GIFT-Eval | 2024 | [2410.10393](https://arxiv.org/abs/2410.10393) | HTML | corpus de pré-entraînement contenant BuildingsBench (BDG-2, LCL, IDEAL…) | — | pas de foyer en test |
| K, ChandraMohan | 2026 | [2611.29653](https://arxiv.org/abs/2611.29653) | résumé | 8 séries horaires, plusieurs références saisonnières | gain médian de Chronos-Bolt 17,3 % (vs hebdo) → 11,9 % (vs référence choisie sur val) | exploratoire |
| Simeone | 2026 | [2602.10848](https://arxiv.org/abs/2602.10848) | résumé | ERCOT, CPU seul | MASE ≈ 0,31 à 2 048 h | pas local |
| Hertel et al. (niveaux de réseau) | 2026 | [2607.15705](https://arxiv.org/abs/2607.15705) | résumé | GRT, départs BT, consommateurs | Chronos-2 compétitif sur 2/3 | résumé seulement |
| Hertel et al. (explicabilité) | 2026 | [2604.28149](https://arxiv.org/abs/2604.28149) | résumé | GRT, covariables | compétitif | pas local |
| Meyer et al. (fuite) | 2025 | [2510.13654](https://arxiv.org/abs/2510.13654) | résumé | méthodologique | deux types de fuite (recouvrement d'échantillons, séries corrélées dans le temps) | — |
| Yang et al. (contamination) | 2026 | [2611.35071](https://arxiv.org/abs/2611.35071) | résumé | corpus Chronos, pluviomètres | gain lié à l'appartenance < 5–6 % | hors énergie |

## (a) Déjà établi, à ne pas refaire
Classement univarié sur BuildingsBench (168 → 24 h) ; benchmark horaire sur foyers DE/UK avec exclusions de
contamination (Meyer et al.) ; domination de Chronos-2 sur fev-bench et agrégats énergie ; sensibilité au contexte et
effet de l'agrégation.

## (b) Le trou que comble notre benchmark (déduction du sous-agent)
Échelle locale (foyers et départs) × TSFM récents × contamination vérifiée par modèle ; covariables à poids fixés avec
prévision réellement disponible à l'origine ; **covariable DR et placebo (aucun précédent trouvé)** ; multivarié à poids
fixés en local ; précision–coût normalisé ; skill vs plusieurs références saisonnières avec IC.

## (c) NRMSE
RMSE / moyenne (CV-RMSE ASHRAE) : BuildingsBench (%, médiane), 2412.17285, FETS (moyenne de |y|, robuste aux moyennes
proches de zéro). Aucune normalisation par l'étendue trouvée.

## (d) Ordres de grandeur, foyer horaire J+1
NRMSE/moyenne 75–100 % (persistance Ensemble ≈ 78 %, J-1 ≈ 98 %, J-7 ≈ 100 %, TSFM 86–103 %) ; commercial 13–20 %.
Un skill > 30 % vs J-7 au foyer horaire serait hors fourchette publiée → règle du « gain suspect ».

## Implications pour le protocole (propositions du sous-agent, à trancher au Gate 0)
1. NRMSE/moyenne en médiane par série (comparabilité BuildingsBench) ; variante moyenne(|y|) pour la charge nette.
2. **Ajouter la baseline « persistance Ensemble »** (moyenne des 7 derniers jours à la même heure).
3. Grille de contexte déclarée, pas de « meilleur contexte » a posteriori.
4. Déclarer la provenance de la météo (notre convention est proche de FETS, plus stricte que FeederBW et ESHED-38).
5. Coût mesuré sur le même matériel pour tous.

## Incertain / à vérifier
- Papier BuildSys 2024 (Saravanan et al., DOI 10.1145/3671127.3698708) non lu (403) ; lien avec samy101 supposé.
- Normalisation NRMSE du dépôt samy101. Comparaison des temps d'inférence de Kaas et al. (snippet).
- Présence de LCL et UCI dans le corpus de Chronos-1 affirmée par Meyer et al., non vérifiée dans ce sous-agent (la
  note `tsfm-zs-fiches-modeles.md` la confirme pour London Smart Meters et Electricity, Benchmark I).
- Papiers 2026 lus en résumé seulement. Pas de recherche dédiée dans CIRED, IEEE PES GM, IEEE TSG.
- Repérés non lus : 2604.22077, 2612.10678, 2607.04919, 2610.12638, **TSFMAudit 2605.26161**, 2609.10357, 2605.12200.

## Sources
Ouvertes par le sous-agent `litterature` le 2026-12-16 (liens ci-dessus).
