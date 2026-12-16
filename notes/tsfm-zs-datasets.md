# Fiches des datasets candidats (consommation et production électrique locale)
- Question : fiches des datasets candidats au benchmark zero-shot (source, licence, échelle, résolution, période,
  séries, covariables, durée ≥ 2 ans, accès, effort, présence connue en pré-entraînement), dont **tous** les candidats
  Liander / Alliander, sans en choisir un.
- Date : 2026-12-16 · Sous-agent : litterature (pages primaires ; [snippet] = extrait de moteur de recherche seulement,
  à vérifier ; efforts = estimations du sous-agent ; aucun fichier de `tsfm-energy-data` lu)
- Programme : `tsfm-zeroshot-bench`, cycle C0, commande 2/5

## Synthèse
- **Corpus** : les arborescences LOTSA et GiftEvalPretrain contiennent lcl, london_smart_meters_with_missing, ideal,
  sceaux, smart, borealis, bdg-2_*, buildings_900k, elecdemand, spain, residential_load_power, residential_pv_power,
  solar_power ; **ni GoiEner, ni Ausgrid (sous ce nom), ni Fluvius, ni Liander, ni FeederBW, ni OPSD** (non trouvé).
- **Groupe témoin contaminé** : LCL / London Smart Meters ; Electricity UCI (contaminé pour Chronos, TimesFM).
- **Candidats « frais »** : FeederBW (Zenodo déc. 2025, v1.1 avr. 2026), Liander 2024 HF (oct. 2025), HEAPO
  (mars 2025), Fluvius (fichiers « 2024 »).
- **Liander : aucun jeu lu n'atteint 2 ans** par série (Zonnedael ≈ 22 mois, 2012–2014 ; les autres ≤ 1 an).
- **FeederBW** remplit les critères (2 ans pile, 1 min, PV/VE/PAC, météo ICON-D2 observée) mais a déjà servi à évaluer
  Chronos-2 (Kaas et al., arXiv 2607.01966, qui ne nomme pas le jeu).

## Tableau récapitulatif
| Dataset | Échelle | Rés. | Période | Séries | ≥ 2 ans | PV/VE/PAC | Covariables | Licence | Accès | Pré-entraînement connu | Effort (est.) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OPSD Household 2020-04-15 | foyers, PME, public (Konstanz) | 1/15/60 min | 2015–2019 (résidentiels, protocole v0) | 11 sites (6 résidentiels) | certains | PV selon site | non | CC BY | direct | non trouvé | ≤ 1 j |
| Liander 2024 HF (OpenSTEF) | départs MT, postes, transfos, parcs PV/éolien | 15 min | 2024 | 55 cibles | **non** | parcs PV | météo observée **et prévisions versionnées** (≤ 7 j), prix EPEX, profils | CC BY 4.0 + conditions par source | direct | absent ; publié oct. 2025 | ≤ 1 j |
| Liander STORM | postes | 15 min | 1 an (2020 **ou** 2021) | 180 | non | non | labels d'anomalies | non indiquée | URL non trouvée | non trouvé | ≤ 1 j si accessible |
| Liander Zonnedael | ≈ 80 foyers | 15 min | 05/2012 → 03/2014 | ≈ 80 | non (≈ 22 mois) | non indiqué | typologie foyer | non indiquée | à vérifier | non trouvé | ≤ 1 j |
| FeederBW (Netze BW / KIT) | 200 départs BT | 1 min | 04/2023 → 03/2025 | 200 | **oui (juste)** | oui, évolutifs | météo ICON-D2 observée par code postal (pas de prévisions) | CC BY 4.0 | Zenodo, 8,5 Go | absent ; Kaas et al. 2026 | 1–2 j |
| Fluvius | 2 400 compteurs (Flandre) | 15 min | 1 an (« 2024 ») | 2 400 | non | indicateurs PV/PAC/VE ; injection séparée | non | licence open data Fluvius | ZIP | non trouvé | ≤ 1 j |
| GoiEner | points de fourniture (surtout foyers) | 1 h | 11/2014 → 06/2022 | 25 559 [snippet] | oui pour beaucoup | génération dans le brut [snippet] | métadonnées | CC BY 4.0 **ou** CC-BY-SA | Zenodo, 3,9 Go | absent | ≈ 1 j |
| Low Carbon London | foyers | 30 min | 11/2011 → 02/2014 | 5 567 | oui | non (ToU 2013) | tarifs | CC BY 4.0 | direct | **oui** (LOTSA, GIFT-Eval pretrain, Chronos, Monash, BuildingsBench) | ≤ 1 j |
| SGSC (Australie) | foyers | 30 min | 2010–2014 [snippet] | à vérifier | probable | conso + génération [snippet] | événements de pointe (DR) [snippet] | CC BY 3.0 AU [snippet] | data.gov.au en 403 | non trouvé | ≈ 1 j |
| BuildingsBench (réels) | bâtiments, foyers | 1 h (rééchantillonné) | 2006–2018 | 7 jeux | variable | — | — | variable | S3 OEDI | **oui** | ≤ 1 j |
| Ausgrid Solar Home | 300 foyers PV (Sydney) | 30 min | 07/2010 → 06/2013 | 300 | oui | PV brut (GG), conso (GC), charge pilotée | non | CC BY [snippet] | page d'origine 404, miroir GitHub | non trouvé sous ce nom | ≤ 1 j |
| HEAPO (Zurich) | 1 408 foyers avec PAC | 15 min, jour | 11/2018 → 03/2024 | 1 408 | partie | PAC | 8 stations météo, métadonnées | CC BY 4.0 | Zenodo | non trouvé | ≈ 1 j |
| SSEN LV Feeder | départs BT (≥ 5 compteurs) | 30 min | non indiquée | — | ? | non | non | CC BY 4.0 | connexion requise | non trouvé | > 1 j |
| UKPN LV Feeder | postes, départs BT | 30 min [snippet] | ? | ≈ 40 000 compteurs [snippet] | ? | non | non | ? | connexion requise | non trouvé | > 1 j |
| Suisse (arXiv 2607.19294) | 2 447 installations | 15 min | 2023–2024 | 2 447 | oui | PAC, injection | prix | ? | **dépôt non trouvé** | non trouvé | ? |
| Slovaquie (Mendeley) | 1 000 foyers | 15 min | 2016 | 1 000 | non | non | non | CC BY 4.0 | direct | non trouvé | ≤ 1 j |
| Irlande, Dingle (Sci Data 2026) | 4 foyers | 30 min | 2019–2022 | 4 | oui | PV, VE, PAC, batterie | Open-Meteo | à vérifier | Figshare | non trouvé | ≤ 1 j |

## Candidats Liander / Alliander (question du Gate 0, aucune recommandation unique)
| Candidat | URL | Contenu | Avantages | Inconvénients |
|---|---|---|---|---|
| A. Liander 2024 sur HF (OpenSTEF) | [HF](https://huggingface.co/datasets/OpenSTEF/liander2024-energy-forecasting-benchmark) | 55 cibles MT/poste/transfo/parcs ; 15 min ; 2024 ; `available_at` | seul jeu Liander avec **prévisions météo versionnées** ; protocole OpenSTEF BEAM publié ; récent ; CC BY 4.0 | 1 an ; échelle MT/poste ; benchmark public (corpus futurs) ; dépôt renommé |
| B. STORM onderstation | [note PDF](https://liander.nl/-/media/files/open-data/storm-onderstation/databeschrijving-storm-onderstation-data.pdf) | 180 postes, 15 min, 1 an, MVA + charge « bottom-up », labels | échelle poste, nombre de séries | 1 an, années mélangées, conçu pour les anomalies, pas de covariables, licence et URL non vérifiées |
| C. « Liander 2024 » ambigu | — | soit A, soit kleinverbruik au 1/1/2024 (volumes annuels) | — | si kleinverbruik : inutilisable |
| D. Zonnedael | [note PDF](https://www.liander.nl/-/media/files/open-data/slimme-meter/over-liander-toelichting-datasets-zonnedael.pdf) | ≈ 80 foyers, 15 min, 2012–2014 | seul jeu Liander à l'échelle foyer | < 2 ans ; manquants **remplacés par des moyennes** ; ancien ; licence non vérifiée |
| E. Profils SBI GV 2023 | [doc](https://www.liander.nl/-/media/files/open-data/verbruiksprofielen-gv-elektriciteit-2023/toelichting-externe-documentatie-sbi-profielen-liander.pdf) | profils agrégés normalisés | tertiaire | pas des séries de sites |
| F. Kleinverbruik annuel | [data.overheid.nl](https://data.overheid.nl/dataset/liander-verbruiksdata-2) | volumes annuels | — | pas infra-journalier |
| G. Compilation Weijie1996 (tierce) | [HF](https://huggingface.co/datasets/Weijie1996/load_timeseries) | foyers NL et autres | prêt à l'emploi | non officiel, provenance non documentée |

## Fiches détaillées (points saillants)
- **OPSD** : [page](https://data.open-power-system-data.org/household_data/2020-04-15/) ; versions 2017-08-01, 2017-09-01,
  2017-11-10, 2020-04-15 ; Creative Commons Attribution International ; données primaires CoSSMic.
- **Liander 2024 HF** : DOI 10.57967/hf/11731, ≈ 650 Mo ; commits du 14/10 au 11/11/2025
  ([commits](https://huggingface.co/datasets/OpenSTEF/liander2024-energy-forecasting-benchmark/commits/main)) ; la carte
  juge les prévisions non versionnées « peu réalistes » ; protocole OpenSTEF : backtest quotidien, horizon P3D,
  7 quantiles, `data_start` 2024-02-01 ([doc BEAM](https://openstef.github.io/openstef/benchmarks/liander2024/run_xgboost_gblinear_benchmark.html)).
- **STORM** : article Bouman et al. [arXiv 2405.16164](https://arxiv.org/abs/2405.16164) (détection d'anomalies).
- **FeederBW** : data paper [arXiv 2602.03521](https://arxiv.org/html/2602.03521v1) ; [Zenodo 17831177](https://zenodo.org/records/17831177)
  v1.0 2025-12-05, **v1.1 2026-04-13** ; complétude 99,36 % ; métadonnées évolutives (PV +52,5 %, batteries +148,2 %)
  possiblement incomplètes ; pas de topologie ; version *Scientific Data* 13:1283 [snippet].
- **Fluvius** : [portail](https://opendata.fluvius.be/explore/dataset/1_50-verbruiksprofielen-dm-elek-kwartierwaarden-voor-een-volledig-jaar/?flg=en-gb) ;
  8 groupes de 300 (PV × PAC × VE) ; échantillon non représentatif (clients ayant demandé la relève quart-horaire).
- **GoiEner** : [Zenodo 7362094](https://zenodo.org/records/7362094) (v1 du 2022-12-01) ; article *Sci Data* 11:59 (2024)
  non lu ; record v7 en 410.
- **LCL** : [London Datastore](https://data.london.gov.uk/dataset/smartmeter-energy-use-data-in-london-households).
- **BuildingsBench** : [arXiv 2307.00142v3](https://arxiv.org/html/2307.00142v3), [OEDI 5859](https://data.openei.org/submissions/5859) ;
  Electricity UCI 359, BDG-2 611, LCL 713, SMART 5, IDEAL 219, Sceaux 1, Borealis 15 séries ; Buildings-900K synthétique.
- **Ausgrid** : miroir [pierre-haessig/ausgrid-solar-data](https://github.com/pierre-haessig/ausgrid-solar-data).
- **HEAPO** : [arXiv 2503.16993](https://arxiv.org/abs/2503.16993), [Zenodo 15056919](https://zenodo.org/records/15056919).
- **Irlande** : [PMC13233902](https://pmc.ncbi.nlm.nih.gov/articles/PMC13233902/).
- **Suisse** : [arXiv 2607.19294](https://arxiv.org/abs/2607.19294) (pas de dépôt).
- **Slovaquie** : [Mendeley](https://data.mendeley.com/datasets/pns69yxgrp/2).

## Implications pour le protocole
- La contrainte « ≥ 2 ans » élimine Liander, Fluvius, Slovaquie. Si Liander est retenu : protocole dérogatoire à 1 an
  (pas de holdout saisonnier pour les baselines entraînées, M4) ou demande de données à Liander.
- Covariables sans fuite : seul Liander 2024 fournit des prévisions météo versionnées ; FeederBW n'a que de la météo
  observée (oracle déclaré).
- Production séparée : Ausgrid (GG) et parcs Liander seulement ; FeederBW et Fluvius donnent charge nette ou injection.
- Dates de publication à croiser avec les coupures des modèles (FeederBW 2025-12-05 ; Liander HF 2025-10-14 ; HEAPO
  2025-03-24 ; GoiEner 2022-12-01).

## Incertain / à vérifier
- Liander : nom du dépôt HF (doc OpenSTEF `liander2024-stef-benchmark`) ; `weather_measurements_versioned` vs
  `weather_forecasts_versioned` ; début 2024-01-01 vs `data_start` 2024-02-01 ; STORM et Zonnedael : URL et licence.
- FeederBW : version *Scientific Data* ; modification Zenodo du 2026-09-07 (version > 1.1 ?) ; jeu de Kaas et al.
- Fluvius : année exacte, termes de licence, dates divergentes. GoiEner : licence, effectifs. SGSC : tout en snippet.
- Ausgrid : licence, couverture « 2018 » incohérente. LCL : licence « Not set » sur data.gov.uk.
- Origine de `residential_load_power`, `residential_pv_power`, `solar_power` dans LOTSA : **non identifiée** (à
  instruire en 3/5, en particulier vis-à-vis d'OPSD).
- Efforts de préparation : estimations du sous-agent.

## Sources
Ouvertes par le sous-agent `litterature` le 2026-12-16 (liens ci-dessus) ; arborescences
[LOTSA](https://huggingface.co/api/datasets/Salesforce/lotsa_data/tree/main) et
[GiftEvalPretrain](https://huggingface.co/api/datasets/Salesforce/GiftEvalPretrain/tree/main).
