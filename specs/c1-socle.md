# Spec : C1 — Socle hiérarchique (générateur, protocole d'évaluation, inférence, réconciliation, journal de runs)

- Statut : validée (2026-12-15) ; amendée le 2026-12-16 (T1 : H3ter, H10 révisé) ; **amendement V4-M8 (§0) proposé, à
  valider**
- Notes utilisées : `notes/toyforecast-cartographie.md`, `notes/mint-shrink-estimateur.md`,
  `notes/tsfm-fiches-modeles-B.md`, `notes/tsfm-groupe-hierarchique.md`
- Programme : `programmes/tsfm-tiny-archi/plan.md`, cycle C1
- Affirmations visées et niveau de preuve fourni : **aucune affirmation de résultat**. C1 livre l'outillage dont
  dépendront E2 à E11 : protocole figé, fonction de décision, réconciliation et journal. Seules des mesures de coût et
  les scores des baselines sur val-A et val-B sont produits. Ce sont des repères descriptifs, pas une comparaison.
- Demande d'origine : bullet points `/spec` du plan, §6 C1, recopiés dans l'annexe A ; réponses de l'utilisateur
  aux 6 questions de la spec au §2.

## 0. Amendement V4-M8 : réduction au socle C1' (2026-12-16) — **proposé, à valider**
Source : plan v4 validé (`programmes/tsfm-tiny-archi/plan.md`, §3 V4-M3, V4-M8, V4-M10, V4-M11 ; §6 C1' ; §10). Une
fois validé, cet amendement **prévaut** sur le reste de la spec. Les tâches non citées (T1, T3, T11) sont inchangées.
T1 a déjà été amendée (H3ter, H10 révisé, §2 ligne 10).

**Retiré du périmètre (transféré au projet B, `notes/transfert-projet-B.md`)**
- T5 (bootstrap, Holm, MDE, A/A), T6 (réconciliation), T9 (`cost_probe`) ; H12 (blocs), H13 à H16, H20, H21 ;
  §4 « Coûts mesurés » ; le critère global `configs/c1-cost-probe.json`.
- T8 : adaptateurs et tests des modèles B (T8-CA1 à CA3, CA5) ; versions de `chronos-forecasting`, `toto-2`,
  `timesfm`, `lightgbm` dans H22.
- NRMSE (Q-v4-6) : retiré de H19, de T4 et des colonnes de T7.

**Modifié**
- **H18 généralisé** : moyenne géométrique sur les séries d'un niveau, puis moyenne géométrique **des niveaux
  présents**, pour un nombre de niveaux quelconque (`level_names` du schéma). Plus de g ni de bootstrap.
- **H19 généralisé** : cohérence calculée pour **tout niveau non feuille**. **Cohérence avec NaN** : calculée seulement
  aux horodatages où tous les enfants sont observés ; nombre d'horodatages exclus rapporté.
- **H22 réduit** : `[tsfm]` = `torch==2.15.0` (roue CPU), `huggingface_hub==2.7.0`, `safetensors==0.8.0`, rien d'autre.
- **T2-CA4** : les points d'entrée à tester sont T4 et le runner (plus T5 ni T6). `day_blocks` est retiré de
  l'interface de T2, et T2-CA1 ne porte plus que sur les origines (H11).
- **T4** : `nrmse` retiré ; T4-CA4 devient « moyennes géométriques et cohérence sur des cas faits à la main » ; ajout
  de **T4-CA7** : toutes les métriques (WQL relatif, MASE, cohérence, erreur par pas, hors fériés) calculées sur une
  hiérarchie à **2 niveaux** construite à la main, valeurs attendues écrites en dur (`-k two_levels`) ; ajout de
  **T4-CA8** : cohérence avec NaN sur un cas fait à la main (`-k coherence_nan`).
- **T7, format v1 de `runs.csv`** (remplace la liste de colonnes de T7) :
  - `experiments/runs.csv`, une ligne par run : `run_id, exp_id, date, commit, dirty, config_path, config_hash,
    runs_format_version, schema_version, dataset, cycle, axis, arm, model, seed, lr, n_params, tokens_seen,
    tokens_per_param, flops_train, wall_time_s, device, hardware, torch_threads, python_version, torch_version,
    packages, env_hash` ; `runs_format_version = "1"` ;
  - `experiments/runs_metrics.csv`, format long, clé `(run_id, eval_split, subset, metric, level, step)` plus
    `value` ; `subset` ∈ {`all`, `hors_feries`} ; `metric` ∈ {`wql_rel`, `mase`, `coherence`} ; `level` = nom du
    niveau ou `agg` ; `step` = 1…48 ou `all` ;
  - `experiments/runs_train_log.csv` : `run_id, step, train_loss, grad_norm_preclip` (en-tête créé, vide en C1') ;
  - les trois fichiers sont écrits par le runner seul ; leur format est documenté dans le docstring de `runlog.py` ;
  - **T7-CA5 amendé** : les trois fichiers ont exactement ces colonnes ; en-têtes écrits une seule fois ; la clé de
    `runs_metrics.csv` est unique (`-k runlog`).
- **T8 réduit** : `pyproject.toml` (extra `[tsfm]` selon H22 réduit ; marqueur `tsfm` ; `addopts = "-m 'not tsfm'"`),
  `src/toyforecast/torch_utils.py` (H23), `tests/test_tsfm.py` (marqueur `tsfm`). Critères conservés : T8-CA4
  (répétabilité, appliquée à un petit module torch de test), T8-CA6 ; ajout de **T8-CA7** : `torch_utils` applique H23
  (seed, algorithmes déterministes, threads) et deux appels identiques donnent des sorties égales (`-k torch_utils`).
  Installation sur demande d'autorisation, comme avant.
- **T10** : `[tsfm]` réduit dans `compute.md` ; règle des **commits WIP** dans `.claude/skills/pipeline/SKILL.md` et
  `CLAUDE.md` (texte montré à l'utilisateur avant le commit) ; `data.md` inchangé sur le reste.
- **Critères globaux** : retirer `configs/c1-cost-probe.json` ; `pytest -m tsfm` vert seulement pour T8 réduit.
- **§4bis** : ajouter « D-cov et covariables : hors C1' (C3') ».

**Ajouté**
- **T12 — Schéma canonique 0.1 (sans covariables)** (V4-M3, V4-M10, Q-v4-5).
  - Fichiers : `src/toyforecast/schema.py`, `tests/test_schema.py`.
  - Interface : dataclass `CanonicalData` : table longue `series_id` (opaque), `timestamp` (UTC, tz-aware), `target`
    (float, NaN autorisé), `observed` (bool) ; table des séries `series_id, level, parent` ; métadonnées
    `schema_version` (semver, `"0.1.0"`), `level_names` (ordonnés de la racine aux feuilles), `freq` (`"30min"`),
    `timezone` (`"UTC"`), `coherence_tol`. `from_hier(HierData.model_view()) -> CanonicalData` ; `validate(data)` ;
    `to_dir(data, path)` et `from_dir(path)` en CSV gzip plus `metadata.json`, avec `storage_format = "csv-gzip"`
    déclaré **à part** de `schema_version` (le passage à Parquet ne change pas `schema_version`).
  - Critères d'acceptation :
    - [ ] T12-CA1 : `validate` accepte `from_hier` sur la hiérarchie complète et sur une hiérarchie réduite (`-k valid`)
    - [ ] T12-CA2 : `validate` refuse, avec un message explicite, chacun des 7 cas : parent manquant ; cycle ; doublon
      de timestamp ; niveau incohérent avec le parent ; timestamp naïf ; fréquence non déclarée ou irrégulière ;
      cohérence hors tolérance (`-k invalid`)
    - [ ] T12-CA3 : aller-retour `to_dir` / `from_dir` à l'identique (égalité stricte des valeurs, NaN compris)
      (`-k roundtrip`)
    - [ ] T12-CA4 : `from_hier` conserve `S` (les sommes reconstruites depuis la table des séries égalent les parents
      à 1e-9) et les identifiants opaques (`-k from_hier`)
    - [ ] T12-CA5 : `schema_version` et `storage_format` sont deux champs distincts ; changer `storage_format` ne
      modifie pas `schema_version` (`-k versioning`)

## 1. Hypothèse
Le socle est opérationnel et praticable dans les conditions de l'option A (372 séries, 730 jours, CPU local).
Les tests vérifient chacun des points suivants :
- la hiérarchie générée est exactement cohérente et non dégénérée : les enfants ont des formes temporelles distinctes
  de celle de leur parent ;
- aucune fonction d'évaluation ni de décision ne lit une cible située au-delà de la fin de son split, ni le test ;
- les métriques, le bootstrap, la fonction de décision et la réconciliation sont conformes aux définitions du §4 du plan,
  amendé au §2 ;
- les coûts mesurés (génération, évaluation, inférence de B, couche d'attention de groupe) tiennent dans le budget du
  plan, sinon on applique l'ordre de coupe de B, puis `/programme réviser`.

Falsifiable : un test rouge, une somme incohérente au-delà de 1e-9, une cible lue après la fin du split, ou un coût
extrapolé qui dépasse le budget invalident l'hypothèse.

## 2. Questions posées et réponses
| # | Question | Réponse de l'utilisateur (2026-12-15) |
|---|---|---|
| 0 | API de `PyTorchModelHubMixin` (réserve sur torch pur) | Vérifiée sur le code source de `huggingface_hub` 2.7.0 (`hub_mixin.py`, l. 66-834) : `class M(nn.Module, PyTorchModelHubMixin)`, `__init__(self, config: <dataclass>)` ; config → `config.json`, rechargée en dataclass, champs inconnus ignorés (`_load_dataclass`, l. 829) ; poids → `model.safetensors` ; dépendances `huggingface_hub` + `safetensors[torch]`, sans `transformers` ; `from_pretrained` met le modèle en `eval()`. **Réserve levée** ; le squelette lui-même est implémenté en C2 |
| 1 | Tolérances de reproductibilité torch | (a) même appel répété dans le même processus : écart relatif ≤ 1e-6 sur les quantiles. (b) Indépendance au batch : **tolérance mixte** de type `allclose`, `rtol = 1e-4`, `atol = 1e-4 × moyenne(|y|)` de la série sur le contexte. (c) Deux runs d'entraînement identiques (C2) : \|Δ WQL relatif\| ≤ 1e-4, **valable sur une même machine et un même environnement seulement** ; aucune garantie entre machines (local, cloud, Jean Zay), à déclarer. Versions de torch et des paquets (et hash d'environnement) journalisées dans `runs.csv` |
| 2 | Extra `[tsfm]` | OK : torch **épinglé**, `huggingface_hub`, `safetensors`, `chronos-forecasting==3.0.0`, `toto-2==2.0.0`, `timesfm[torch]==3.0.2`, `lightgbm`. TiRex reporté à C2. Modèle léger : Chronos-3-tiny ; modèle lourd : TimesFM-3. En cas de conflit : extra `[bench]` dans un venv séparé |
| 3 | Tests qui téléchargent des modèles | Marqueur `tsfm`, exclu par défaut, lancé par `pytest -m tsfm`. Ces tests doivent **avoir été lancés et passés avant la clôture de C1, avec leur sortie consignée** |
| 4 | Lecture du test | En C1, J-1 et J-7 sont scorés sur val-A et val-B seulement ; le runner refuse `eval_split = "test"` sans `"final_evaluation": true` (réservé à C5) |
| 5 | Coût de l'attention de groupe et de B | `kind: "cost_probe"` du runner : micro-benchmark d'une couche (d_model = 128, 4 têtes, provisoires) et inférence de B sans scoring |
| 6 | Paramètres du générateur et de l'inférence | Hypothèses validées avec la spec, **avec des modifications** : sous-compteurs à usages distincts (chauffage, éclairage, prises/process) avec des formes propres, plus le résidu ; jours fériés français réels et événements rares ; bootstrap à deux niveaux, **postes (12 grappes) × blocs de 2 jours** (sensibilité : 7 jours), **≥ 5 000 réplications** ; MDE calculé avec l'**α ajusté de Holm le plus strict** de chaque cycle |

| 7 | Validation de la spec (2026-12-15) | **Validée.** H14 : trois niveaux (seeds × postes × blocs). H15 : porte MDE de C2 sur le **WQL à α = 5 %** (décisions C3 (i), C4, C5 : tests uniques) ; MDE à **α/2 sur le MASE** calculé et rapporté pour C3 (ii), **sans être une porte** ; le plan n'est pas modifié sur ce point. H8 : liste à vérifier sur Légifrance pendant le pipeline, puis mention « à vérifier » retirée. H3, H5, H9, H10 : acceptées comme défauts, avec un **diagnostic du générateur** à la clôture (T11). T6 : `hts` est sous GPL-3, il sert seulement d'**oracle numérique** (valeurs de référence stockées), sans copie de son code ; ré-implémentation à partir des formules |
| 8 | Trous relevés par reviewer-spec sur T1 (P1 à P4) et précision T11 (2026-12-16) | **Défauts acceptés.** P1 : a_b règle la **forme** du chauffage (renormalisé à sa part), moyennes (H2, H4) exactes, calculées sur la **première année** (2025-05-01 → 2026-04-30). P2 : éclairage tertiaire pendant les heures ouvrées, ∝ (1 − L/24), sans condition « sombre ». P3 : constantes déclarées (H3, H5, H7). P4 : seuil de T1-CA7. T11 (b) : corrélation de chaque usage avec son parent, **hiver et été séparément**, alerte si > 0,95 sur plus de 10 % des bâtiments. Commit « WIP » autorisé sur la branche de travail pour T1 ; modification de la règle de `/pipeline` à proposer à la clôture de C1 |
| 9 | Générateur v2 après les reviewers méthodo (20/100) et code (22/100) de T1 (2026-12-16) | **D1 à D8 acceptés**, avec deux précisions. D5 : les jours fériés restent dans les données, non exposés aux modèles ; les métriques **hors jours fériés** sont rapportées en sensibilité. D7 : la seed de données unique est déclarée comme limite ; H10 et le diagnostic T11 sont **vérifiés aussi sur une seconde réalisation (seed 1)**, sans entraînement. T1 est relancé à zéro (D8). **T5 et T6 sont suspendus** jusqu'à la révision du périmètre du programme |
| 10 | Révision du programme (plan v4, 2026-12-16) et observation de T1 v2 | **Plan v4 validé** : T5, T6 et T9 sortent du périmètre (transférés au projet B), l'amendement V4-M8 du reste de la spec est soumis séparément. **T1** : la proposition « plancher d'éclairage 0,7, base des prises 1,0 » est **refusée** (elle aplatit les profils : CV à 0,903). À la place : **H3ter** (parts réalistes, plancher nocturne d'éclairage, base des prises tertiaires) et **H10 (a) révisé après observation** (paires d'usages frères ; la corrélation enfant/parent devient un diagnostic de T11). Si un critère échoue avec les parts réalistes : BLOQUÉ avec les valeurs mesurées, sans ajustement pour passer |

**Conséquence pour le plan.** Les réponses 1 et 6 modifient la ligne « Inférence » du §4 du plan (seeds puis blocs de
7 jours, 2 000 tirages) et la ligne « Effet minimal détectable » (α = 5 %). La mise à jour du plan (v3.7) est faite par
`/programme` après la validation de cette spec, avec votre accord. Les points de raccord H14 et H15 sont tranchés (ligne 7).

## 3. Hypothèses non confirmées (à valider explicitement)
Toutes les valeurs ci-dessous sont des défauts proposés. Celles qui découlent directement d'une réponse le disent.

**Générateur** (unités : kW ; pas de 30 min ; seed unique `seed` pour tout le tirage)
- **H1 — Structure.** 12 postes × 6 bâtiments × (3 sous-compteurs + 1 résidu) = 288 séries du bas, 72 bâtiments,
  12 postes, soit **372 séries**. Les dimensions sont paramétrables (`n_postes`, `n_batiments`), mais les 3 usages sont
  fixes. Niveaux : `poste`, `batiment`, `bas` (sous-compteurs et résidus réunis). Ordre des séries : postes, puis
  bâtiments, puis bas, chaque niveau trié par parent. S est de taille 372 × 288, avec ses 288 dernières lignes égales à
  l'identité.
- **H2 — Profil du bâtiment.** Chaque poste tire une part tertiaire p ~ U(0, 1). Chaque bâtiment est tertiaire avec
  la probabilité p, résidentiel sinon. Échelle du bâtiment : résidentiel ~ U(10, 40) kW de moyenne annuelle,
  tertiaire ~ U(20, 80) kW. La moyenne annuelle est **exacte avant bruit** et calculée sur la **première année**
  (2025-05-01 → 2026-04-30, incluse dans le train) (décision P1).
- **H3 — Trois usages à formes distinctes** (modification de l'utilisateur). Le profil (résidentiel ou tertiaire) fixe
  la forme de chaque usage :
  - **chauffage** : base + a_b · max(0, 15 °C − T_poste(t)), multiplié par f_occ(t), avec f_occ = 1 en période
    occupée et 0,6 hors occupation (réduit de nuit en résidentiel, hors heures ouvrées et les jours chômés en
    tertiaire). Base = 0,25 °C-équivalent. a_b est tiré par bâtiment ~ U(0,5 ; 1,5). **a_b règle la forme** : le
    chauffage est ensuite renormalisé pour que sa moyenne sur la première année égale sa part (H4). a_b ne change donc
    que le poids de la partie thermosensible par rapport à la base (décision P1) ;
  - **éclairage** : la durée du jour L (en heures) suit une sinusoïde annuelle (environ 8 h en décembre, 16 h en juin,
    latitude 46° N approchée, lever et coucher symétriques autour de 13 h). Le résidentiel éclaire en période occupée
    **et** sombre : le matin de 6 h 30 à 8 h et le soir de la tombée de la nuit à 23 h. Le tertiaire éclaire pendant
    les heures ouvrées, **sans condition « sombre »**, avec une intensité ∝ (1 − L/24), soit environ 0,33 en juin et
    0,67 en décembre (décision P2) ;
  - **prises/process** : profil d'occupation (résidentiel : deux gaussiennes à 8 h et 19 h 30, week-end ×1,15 ;
    tertiaire : plateau de 8 h à 18 h en semaine, week-end et fériés ×0,3), plus une base continue (process 24 h/24).
    Constantes déclarées (décision P3) :
    - gaussiennes résidentielles 0,4·exp(−(h − 8)²/4) + 0,8·exp(−(h − 19,5)²/6), reprises de `make_household_load` ;
    - base des prises 0,3 (plateau tertiaire = 1) ; le facteur ×0,3 s'applique au plateau seulement ;
    - occupation résidentielle de 6 h à 23 h.
- **H3bis — Désynchronisation des usages (D1, générateur v2).** S'ajoute à H3, et prévaut en cas de conflit :
  - les horaires (occupation résidentielle, heures ouvrées, fenêtres d'éclairage) sont décalés par bâtiment de
    δ_b ~ U(−1 h, +1 h), puis par jour de ε_{b,d} ~ U(−30 min, +30 min) ;
  - les créneaux ont des **rampes** linéaires de durée tirée par bâtiment ~ U(30, 60) min, au lieu de transitions
    nettes ;
  - en tertiaire, l'éclairage a sa propre fenêtre : il commence de 0 à 1 h avant les prises et finit de 0 à 2 h après
    (tirages par bâtiment). Son intensité est partielle et tirée par jour (multiplicateur ~ U(0,6 ; 1,0)), en plus du
    facteur (1 − L/24) ;
  - en résidentiel, les heures du matin et du soir de l'éclairage suivent les mêmes décalages par bâtiment et par
    jour.
- **H3ter — Parts et bases réalistes (décision de l'utilisateur, 2026-12-16, après observation de T1 v2).** Prévaut
  sur H3 et H4 en cas de conflit :
  - **plancher nocturne de l'éclairage** (éclairage de sécurité, veilles) : l'éclairage vaut
    `LIGHT_FLOOR + (1 − LIGHT_FLOOR) · fenêtre(t)`, où fenêtre(t) ∈ [0, 1] est la forme de H3 et H3bis (rampes,
    intensité journalière et facteur (1 − L/24) compris). `LIGHT_FLOOR` = **0,10 en résidentiel**, **0,15 en
    tertiaire**. Le plancher s'applique aussi pendant les absences, les week-ends et les jours fériés (au lieu d'un
    éclairage nul) ;
  - **base des prises** : **0,45 en tertiaire** (veille, serveurs ; plateau = 1) ; **0,3 en résidentiel**, inchangée
    (froid, veilles) ;
  - **parts** : voir H4 révisé. Cible : éclairage de **10 à 20 %** de la consommation du bâtiment en moyenne.
  - **Sources des ordres de grandeur** (consultées le 2026-12-16 par recherche web ; documents non lus en entier,
    **à vérifier**) : ADEME, éclairage ≈ 10 % de la consommation nationale d'électricité, dont 59 % dans le tertiaire ;
    guide CAPEB « Éclairage tertiaire », éclairage ≈ 20 % de l'électricité d'un bâtiment tertiaire ; EDF, éclairage
    ≈ 15 % des usages spécifiques résidentiels (en facture). Les planchers et bases (0,10, 0,15, 0,45) sont des
    **valeurs déclarées**, dans les fourchettes données par l'utilisateur, sans source chiffrée propre.
- **H4 — Parts des usages (révisé par H3ter).** Elles sont tirées par bâtiment, ~ Dirichlet(κ · m) avec κ = 30 et
  des moyennes m (chauffage, éclairage, prises/process) qui dépendent du profil : **résidentiel (0,45 ; 0,13 ; 0,42)**,
  **tertiaire (0,35 ; 0,19 ; 0,46)**. Avec un résidu de 5 à 15 % (H5), l'éclairage représente en moyenne ≈ 12 % de la
  consommation d'un bâtiment résidentiel et ≈ 17 % d'un bâtiment tertiaire (écart-type de la part ≈ 0,06 et 0,07). Les
  parts sont appliquées à des formes temporelles **différentes** (réponse 6) et ne fixent que l'amplitude relative de
  chaque usage. *Ancienne valeur : Dirichlet(2, 2, 2), indépendante du profil.*
- **H5 — Résidu « non sous-compté ».** Base de 5 à 15 % (tiré par bâtiment) de la charge moyenne du bâtiment, modulée
  par un AR(1) journalier lognormal propre (φ = 0,7, écart-type stationnaire 0,3 en log ; décision P3). Il est ≥ 0 par construction.
- **H6 — Température.** Une température par poste, générée et stockée, jamais exposée aux modèles. Composantes :
  - une sinusoïde annuelle commune (moyenne 12 °C, amplitude 8 °C, minimum le 15 janvier) ;
  - un cycle journalier (amplitude 4 °C, minimum à 5 h) ;
  - un AR(1) commun au pas de 30 min (φ = 0,998, écart-type stationnaire 3 °C) ;
  - un AR(1) local par poste (φ = 0,99, écart-type stationnaire 1 °C).
- **H6bis — Dé-corrélation des frères (D2, générateur v2).** Chaque bâtiment voit sa propre température
  T_b = T_poste + o_b(t), où o_b est un AR(1) au pas de 30 min (φ = 0,99, écart-type stationnaire 0,5 °C). Le chauffage
  utilise une température **filtrée** (inertie thermique) : filtre exponentiel de T_b, de constante de temps
  τ_b ~ U(2, 12) h par bâtiment. Le seuil de chauffage est tiré par bâtiment, ~ U(13, 18) °C, au lieu de 15 °C fixe.
  T_poste reste stockée ; T_b est stockée dans `params` et n'est pas exposée.
- **H7 — Bruit.** Bruit multiplicatif lognormal iid d'espérance 1, par série du bas (3 sous-compteurs **et** résidu,
  décision P3) et par pas (σ = 0,10 en log). Les sous-compteurs
  sont générés ≥ 0. Le bâtiment est la somme exacte de ses 4 enfants, le poste la somme exacte de ses bâtiments
  (float64).
- **H7bis — Moins de régularité (D3, générateur v2).** Remplace le bruit iid de H7 :
  - **variabilité comportementale journalière** : un AR(1) multiplicatif journalier par série du bas (φ = 0,8,
    écart-type stationnaire 0,15 en log, espérance 1) ;
  - **bruit intra-journalier** : un AR(1) lognormal au pas de 30 min par série du bas (φ = 0,9, écart-type marginal
    0,10 en log, espérance 1) ;
  - **résidu** : le facteur AR(1) journalier de H5 est interpolé linéairement entre les milieux de journée, ce qui
    supprime la marche à minuit.

  Les normalisations (H2, H4, H5) restent exactes **avant** ces deux bruits. Les vacances scolaires et le changement
  d'heure sont **hors périmètre** et déclarés comme limites (risque R6).
- **H8 — Jours fériés français** (modification de l'utilisateur). La liste est celle de l'art. L3133-1 du Code du
  travail : 1er janvier, lundi de Pâques, 1er mai, 8 mai, Ascension, lundi de Pentecôte, 14 juillet, 15 août,
  1er novembre, 11 novembre, 25 décembre. Pâques est calculée par l'algorithme grégorien anonyme
  (Meeus/Jones/Butcher). Il y a **22 jours fériés** sur la période :
  - 2025 : 01/05, 08/05, 29/05, 09/06, 14/07, 15/08, 01/11, 11/11, 25/12 ;
  - 2026 : 01/01, 06/04, 01/05, 08/05, 14/05, 25/05, 14/07, 15/08, 01/11, 11/11, 25/12 ;
  - 2027 : 01/01, 29/03.

  Un jour férié est traité comme un dimanche : profil de week-end pour le résidentiel, inoccupé pour le tertiaire.
  Le régime d'Alsace-Moselle n'est pas modélisé. Le total de 22 a été recompté par l'utilisateur. **Vérification
  (2026-12-15)** : Légifrance (article L3133-1, LEGIARTI000033008128) a répondu HTTP 403 à l'accès automatisé, donc
  l'article lui-même n'a pas été lu. Le repli est la fiche officielle Service-Public F2405
  (service-public.gouv.fr/particuliers/vosdroits/F2405, « Vérifié le 01 janvier 2026 »), qui cite les articles
  L3133-1 à L3133-3. Elle liste les 11 fêtes ci-dessus et confirme le lundi de Pâques 2026 (06/04) et 2027 (29/03).
  Les dates de Pâques 2025-2027 (20/04, 05/04, 28/03) sont vérifiées par un test de l'algorithme.
- **H9 — Événements rares** (modification de l'utilisateur). Deux processus de Poisson indépendants par bâtiment :
  - **absences** (bâtiment fermé ou logement vide) : taux de 2 par an, durée U{1..5} jours ; l'occupation tombe à 0
    (prises/process ramenées à leur base, éclairage ramené à son plancher (H3ter), chauffage en mode inoccupé) ;
  - **pics** : taux de 6 par an, durée U{2..8} h, multiplicateur U(1,3 ; 2,0) sur prises/process.

  Le journal des événements est stocké dans les métadonnées et n'est jamais exposé aux modèles.
  **Précisions (D6)** : aucun pic pendant une absence ; deux pics qui se chevauchent prennent le plus grand
  multiplicateur ; le multiplicateur porte sur l'ensemble des prises/process, base comprise ; un événement tronqué
  en fin de période a `duration_steps = end_step − start_step`.
- **H10 — Non-dégénérescence** (redéfini par D4, générateur v2 ; il fait foi pour T1). Calculé au **pas de 30 min**
  sur deux saisons du train : **hiver** (2025-12-01 → 2026-02-28) et **été** (2025-06-01 → 2025-08-31). Séries
  normalisées par leur moyenne du train. Pour **chaque saison**, et pour les seeds de données **0 et 1** (D7) :
  - (a) **paires d'usages frères — révisé après observation (2026-12-16)** : pour chaque paire d'usages d'un même
    bâtiment (6 paires, résidu compris) et chaque saison, la part des bâtiments dont la corrélation au pas de 30 min
    est > 0,95 doit être **≤ 10 %**. Aucune exemption (le chauffage d'hiver est soumis au seuil, puisqu'il s'agit de
    paires de frères). *Justification* : la dégénérescence à exclure, ce sont des frères qui se recopient, pas un
    enfant corrélé à son parent parce qu'il domine le bâtiment, ce qui est réaliste. *Ancien critère (a), retiré* :
    corrélation enfant/parent > 0,95 sur au plus 10 % des bâtiments, par usage (hors chauffage d'hiver). Il échouait
    sur T1 v2 (éclairage 0,43 à 0,67 ; prises d'été 0,14 à 0,17) ; il devient un **diagnostic de T11**, sans seuil ;
  - (b) *fusionné dans (a) révisé* (l'ancien (b) portait sur les mêmes 6 paires ; il n'a plus d'objet propre) ;
  - (c) **CV** : le coefficient de variation dans le temps du rapport enfant / parent (pas de 30 min) doit être
    > 0,10 pour **au moins 90 %** des séries du bas ;
  - (d) **frères** : corrélation, en moyennes journalières d'hiver, du chauffage entre bâtiments frères de même profil.
    Rapportée (médiane, maximum), sans seuil. Elle sert à vérifier D2.

**Splits, origines, inférence**
- **H11 — Origines.** Une origine o est le premier pas prévu ; contexte = [o − 336, o) ; cibles = [o, o + 48). Règle :
  o + 48 ≤ fin du split (fin exclusive à 00:00 le lendemain du dernier jour). Effectifs :

  | Split | Dates | Jours | Origines (décision) | Sous-ensemble B (1 par jour à 00:00) |
  |---|---|---|---|---|
  | train | 2025-05-01 → 2026-09-30 | 518 | — | — |
  | val-A | 2026-10-01 → 2026-10-31 | 31 | 31 (00:00) | — |
  | val-B | 2026-11-01 → 2027-01-15 | 76 | 76 × 4 − 3 = **301** | 76 |
  | test | 2027-01-16 → 2027-04-30 | 105 | 105 × 4 − 3 = **417** | 105 |

  Le dernier jour d'un split n'a que l'origine de 00:00.
- **H12 — Blocs du bootstrap** (modification de l'utilisateur). Blocs non chevauchants, alignés sur le premier jour du
  split. Une origine appartient au jour de sa date. Le dernier bloc partiel est conservé, et on tire n_blocs blocs avec
  remise.

  | Split | Blocs de 2 jours (défaut) | Blocs de 7 jours (sensibilité) |
  |---|---|---|
  | val-A | 15 + 1 partiel (1 j) = **16** | 4 + 1 partiel (3 j) = **5** |
  | val-B | **38** | 10 + 1 partiel (6 j) = **11** |
  | test | 52 + 1 partiel (1 j) = **53** | **15** |

- **H13 — Bootstrap apparié.** Par défaut B = 5 000 réplications (≥ 5 000, réponse 6). Seed du bootstrap explicite et
  **commune à tous les bras comparés** : mêmes postes, mêmes blocs et mêmes indices de seeds. Les postes sont
  rééchantillonnés avec remise (12 grappes) ; un poste tiré emporte son sous-arbre (1 poste, 6 bâtiments, 24 séries du
  bas). IC percentile. p-valeur bilatérale p = min(1, 2 · min(P*(g ≤ 0), P*(g ≥ 0))).
- **H14 — Niveau seeds** (tranché). Bootstrap à **trois niveaux : seeds × postes × blocs**. Pour un modèle
  déterministe (J-1, J-7, zero-shot déterministe), le niveau seeds est sans effet.
- **H15 — α du MDE** (tranché). MDE(α) = (z_{1−α/2} + z_{0,80}) · σ̂_g, où σ̂_g est l'écart-type bootstrap du g de
  l'A/A, avec α et la métrique en arguments.
  - **Porte de C2** : MDE sur le **WQL à α = 5 %**. Elle sert aux décisions d'architecture C3 (i), C4 et C5, qui sont
    des tests uniques.
  - **C3 (ii)** : MDE sur le **MASE à α/2 = 2,5 %** (2 tests sous Holm). Il est calculé et rapporté, **sans être une
    porte**.
- **H16 — Décision avec Holm.** Pour les comparaisons soumises à Holm, la condition « borne basse de l'IC > 0 » du
  critère §4 devient « hypothèse nulle rejetée par la procédure de Holm (step-down) à α = 5 % **et** g > 0 ».
  L'IC à 95 % non ajusté est rapporté, ainsi que l'IC au niveau ajusté.

**Métriques**
- **H17 — WQL.** Pour une série, sur un ensemble d'origines O : WQL = (1/9) Σ_q 2 Σ_{o,h} ρ_q(y − ŷ_q) / Σ_{o,h} |y|,
  avec ρ_q(e) = max(q·e, (q − 1)·e). Le WQL relatif par série vaut WQL_modèle / WQL_J-7 sur les **mêmes** origines (le
  dénominateur Σ|y| s'annule). Pour une prévision ponctuelle (quantiles dégénérés sur la grille symétrique
  0,1…0,9), WQL = Σ|e| / Σ|y| exactement, puisque Σ_q ρ_q(e) = 4,5·|e|.
- **H18 — Agrégation.** Pour chaque métrique : moyenne géométrique sur les séries d'un niveau, puis moyenne géométrique
  des 3 niveaux. g = 1 − score_variante / score_référence. Dans le bootstrap, les séries tirées plusieurs fois comptent
  plusieurs fois.
- **H19 — MASE.** MAE de la médiane / échelle_i, où échelle_i = MAE du naïf J-7 sur le train de la série i (cibles du
  2025-05-08 au 2026-09-30). **NRMSE** = RMSE / moyenne de y sur les cibles évaluées. **Cohérence** au niveau k :
  ‖S_k·ŷ_bas − ŷ_k‖₁ / ‖y_k‖₁ sur la médiane, k ∈ {poste, bâtiment} (S_k : lignes de S du niveau k). **Erreur par
  pas** : WQL relatif agrégé, calculé pour chaque h = 1…48.

**Réconciliation** (§4 « Estimation MinT », validé)
- **H20 — Plancher de diagonale.** Avant le contrôle de définie positivité, chaque entrée diagonale de W est planchée
  à 2e-8 (même valeur que Nixtla ; les résidus sont normalisés par pas, de RMS ≈ 1). Le nombre d'activations est
  journalisé. Si la décomposition de Cholesky échoue malgré tout, l'appel lève une erreur explicite, sans ridge
  silencieux.
- **H21 — Sensibilité s3.** Trois tranches h ∈ [1, 16], [17, 32], [33, 48], chacune avec sa propre W estimée sur
  31 × 16 = 496 vecteurs et appliquée à ses seuls pas.

**Calcul et environnement**
- **H22 — Versions épinglées dans `[tsfm]`** (vérifiées sur PyPI le 2026-12-15) : `torch==2.15.0` (roue CPU,
  `--index-url https://download.pytorch.org/whl/cpu`, hôte joignable), `huggingface_hub==2.7.0`, `safetensors==0.8.0`,
  `chronos-forecasting==3.0.0` (exige `torch>=2.7,<3`, `transformers>=5,<6`), `toto-2==2.0.0`, `timesfm[torch]==3.0.2`,
  `lightgbm==4.7.0`. La résolution conjointe n'est **pas encore testée** ; repli `[bench]` en cas de conflit
  (réponse 2).
- **H23 — Déterminisme torch.** `torch.manual_seed(seed)`, `torch.use_deterministic_algorithms(True)`,
  `torch.set_num_threads(4)` (nproc = 4 ici ; paramétrable), float32, `device` lu dans la config (`"cpu"` par défaut).
- **H24 — Hash d'environnement.** sha256 de la sortie triée de `pip freeze`, 12 premiers caractères, plus les colonnes
  explicites `torch_version`, `python_version` et `packages`. Pour `packages`, un JSON compact des versions des paquets
  `[tsfm]` présents.

## 4. Protocole
- **Données** : générateur hiérarchique (T1), 2025-05-01 + 730 jours (35 040 pas), seed 0 pour l'expérience C1. Le
  smoke hiérarchique utilise 2 postes × 2 bâtiments × 4 = 2 + 4 + 16 = 22 séries, sur les mêmes dates.
- **Split** : temporel et contigu, dates fixes (P6). Origines et blocs selon H11 et H12.
- **Modèles** : J-1 et J-7 sur les 372 séries, en quantiles dégénérés (les 9 quantiles égaux à la prévision
  ponctuelle). Aucun modèle appris en C1.
- **Évaluation** : val-A (31 origines) et val-B (301 origines, plus le sous-ensemble B de 76) ; **jamais le test**.
- **Métriques** : WQL relatif à J-7, MASE, NRMSE, cohérence, erreur par pas, par niveau et agrégées (H17 à H19).
  Le WQL relatif de J-7 vaut 1 par construction.
- **Seeds** : le générateur a une seed par expérience. Les baselines sont déterministes, donc un seul run par
  baseline (justification : aucune source d'aléa, conforme à `methodo.md`). Seed du bootstrap : 12345.
- **Coûts mesurés** (`cost_probe`) :
  - (i) génération de la hiérarchie ;
  - (ii) évaluation de J-1 et J-7 sur val-B ;
  - (iii) bootstrap à 5 000 réplications pour une comparaison ;
  - (iv) inférence de Chronos-3-tiny (univarié **et** groupé) et de TimesFM-3 (univarié **et** groupé), sur 8 origines
    du sous-ensemble B de val-B × 1 sous-arbre (31 séries) ;
  - (v) une couche d'attention temporelle contre une couche d'attention de groupe sur 1 sous-arbre (d_model = 128,
    4 têtes, 31 × 24 tokens), forward et forward + backward.

  Les mesures (iv) et (v) font un tour d'échauffement, puis prennent la médiane de 5 répétitions. Elles sont
  extrapolées au budget de B en C2 (val-B, 76 origines × 372 séries, tous les modèles et modes de la liste) et en C5
  (test, 105 origines), pour tous les modèles de B, à partir de ces deux mesures et du rapport des paramètres.
  **Extrapolation déclarée comme approximative.**
- **Configs prévues** :
  - `configs/c1-socle.json` :
    ```json
    {"name": "c1-socle", "kind": "hier", "spec": "specs/c1-socle.md", "cycle": "C1",
     "seeds": [0], "hierarchy": {"n_postes": 12, "n_batiments": 6}, "start": "2025-05-01", "n_days": 730,
     "models": ["persistence_j1", "naive_j7"], "eval_splits": ["val_a", "val_b"],
     "bootstrap": {"n_boot": 5000, "block_days": 2, "seed": 12345}, "device": "cpu"}
    ```
  - `configs/c1-cost-probe.json` :
    ```json
    {"name": "c1-cost-probe", "kind": "cost_probe", "spec": "specs/c1-socle.md", "cycle": "C1",
     "seeds": [0], "hierarchy": {"n_postes": 12, "n_batiments": 6}, "start": "2025-05-01", "n_days": 730,
     "b_models": ["chronos-3-tiny", "timesfm-3"], "modes": ["univariate", "grouped"], "n_origins": 8,
     "attention_probe": {"d_model": 128, "n_heads": 4, "n_series": 31, "n_tokens": 24, "repeats": 5},
     "torch_threads": 4, "device": "cpu"}
    ```
  - `configs/smoke_hier.json` : comme `c1-socle.json`, avec `"hierarchy": {"n_postes": 2, "n_batiments": 2}` et
    `"bootstrap": {"n_boot": 200, ...}`.
- **Durée estimée** : génération < 10 s ; évaluation des baselines < 30 s ; bootstrap < 30 s ; `cost_probe` ≈ 3 à
  6 min (TimesFM-3 dominant ; téléchargements et installation non comptés). **Total < 10 min**, conforme au budget C1.
  Le smoke hiérarchique doit tourner en < 30 s, sans torch.
- **Résultats suspects** :
  - un WQL relatif de J-1 < 0,5 ou > 2 à un niveau (générateur trop régulier ou cassé) ;
  - une cohérence non nulle pour J-1 et J-7 : ces baselines sont linéaires en y, donc cohérentes par construction, et
    leur cohérence doit valoir 0 à 1e-9 près ;
  - un MDE A/A non calculable ;
  - un coût de TimesFM-3 qui ferait dépasser 10 h au programme, ce qui déclenche l'ordre de coupe de B **avant** C2.

## 4bis. Limites déclarées (générateur v2)
- **Une seule réalisation des données** (seed 0) pour toutes les décisions. La non-dégénérescence (H10, T11) est
  vérifiée aussi sur la seed 1, sans entraînement (D7).
- Pas de vacances scolaires, pas de changement d'heure, pas de DR (R6).
- Parts des usages et planchers (H3ter) : ordres de grandeur, sources à vérifier ; un seul jeu de valeurs.
- **Pas de climatisation** ni d'autre usage estival thermosensible. En tertiaire, chauffage (base), éclairage et prises
  partagent la fenêtre d'occupation. Conséquence observée (relecture méthodologique, 2026-12-16) : en été, les prises
  tertiaires dominent le bâtiment (57 à 61 % de la charge) et leur corrélation avec le parent dépasse 0,95 pour 66 %
  (seed 0) et 93 % (seed 1) des bâtiments tertiaires, contre 5 % et 13 % des résidentiels. Le diagnostic de T11 est
  rapporté **par profil**.
- **Verdicts sur val-A dépendants de la réalisation des données** : 31 origines et une seule réalisation. Mesure de la
  relecture méthodologique : WQL relatif de J-1 face à J-7 (poste, bâtiment, bas) = 0,685 / 0,725 / 0,714 pour la seed
  0, et 1,036 / 0,886 / 0,746 pour la seed 1. Un verdict sur val-A peut changer selon la seed de données.
- Jours fériés présents dans les données mais non exposés aux modèles : l'erreur ces jours-là pèse de la même façon
  sur tous les bras. Métriques hors jours fériés en sensibilité (D5).

## 5. Périmètre
- **Inclus** : T1 à T11 ci-dessous.
- **Hors périmètre** :
  - squelette transformer, entraînement, sweep de LR, LightGBM (C2) ;
  - TiRex (C2) ; Toto-2.0 n'est utilisé que pour le test de padding ;
  - exécution de B sur val-B (C2) ; toute lecture du test ;
  - réconciliation probabiliste ; option de hiérarchie B ; covariables ;
  - toute modification de `make_household_load`, `temporal_split`, `rolling_day_ahead`, `benchmark.run`, `METRICS`,
    `configs/smoke.json` et `tests/reference_scores.json`.

## 6. Tâches

### T1 — Générateur hiérarchique (v2, relancé à zéro le 2026-12-16 selon D8)
- Fichiers : `src/toyforecast/hier_data.py`, `tests/test_hier_data.py`, `tests/conftest.py` (affichage des mesures)
- Interface : `make_hierarchy(n_postes=12, n_batiments=6, start="2025-05-01", n_days=730, seed=0) -> HierData`.
  `HierData` est une dataclass avec :
  - `values` : float64 [T, N] ; `index` : `DatetimeIndex` ; `S` : [N, n_bas] ;
  - `meta` : DataFrame avec `series_id`, `level`, `parent`, `poste`, `profile`, `usage` ;
  - `temperature` : [T, n_postes] ; `holidays` ; `events` : DataFrame ; `params` (paramètres tirés par bâtiment,
    diagnostic seulement).

  **Ce que voient les modèles (D5)** : `model_view()` renvoie seulement `values`, `index`, `S` et les colonnes
  `series_id`, `level`, `parent` et `poste` de `meta`. Les `series_id` sont **opaques** (`P00`, `P00-B0`,
  `P00-B0-U0`…`U3`) : l'usage n'apparaît que dans `meta.usage`, qui n'est pas exposé. Température, jours fériés,
  événements, `params`, `profile` et `usage` sont des données de diagnostic.

  **Robustesse (D6)** :
  - `ValueError` si `n_postes`, `n_batiments` ou `n_days` ne sont pas des entiers ≥ 1, si `n_days` < 7, ou si
    `start` n'est pas à minuit ;
  - une source d'aléa par composante (`np.random.SeedSequence(seed).spawn`) : `make_hierarchy(n_days=k)` est
    exactement le préfixe de `make_hierarchy(n_days=730)` (événements tirés par jour) ;
  - la « première année » vaut les 365 jours à partir de `start`, ou toute la période si elle est plus courte
    (règle écrite dans le docstring).
- Critères d'acceptation :
  - [ ] T1-CA1 : formes. N = 372, n_bas = 288, T = 35 040, 288 dernières lignes de S égales à l'identité. Formes
    exactes aussi pour (1, 1, 7), (2, 3, 30) et (1, 5, 10), avec un `start` bissextile (2024-02-20) (`-k shape`)
  - [ ] T1-CA2 : ‖S·values_bas − values‖_∞ ≤ 1e-9, aussi sur les dimensions réduites (`-k sums`)
  - [ ] T1-CA3 : valeurs finies et ≥ 0, sans NaN y compris sur les périodes courtes et les week-ends ; résidu
    strictement > 0 (`-k nonneg`)
  - [ ] T1-CA4 : reproductibilité. Même seed → égalité stricte ; seeds différentes → tableaux différents ; propriété
    de préfixe (`-k reproducible`)
  - [ ] T1-CA5 : **H10 (a) révisé et (c) satisfaits pour les seeds de données 0 et 1**. Valeurs mesurées affichées,
    y compris (d) et, à titre de diagnostic, la part enfant/parent > 0,95 par usage et par saison. Part moyenne de
    l'éclairage dans le bâtiment affichée par profil (attendu : 10 à 20 %) (`-k nondegenerate`)
  - [ ] T1-CA6 : les 22 jours fériés de H8 ; Pâques 2025-2027 ; plus `easter(2024) == 2024-03-31` (`-k holidays`)
  - [ ] T1-CA7 : thermosensibilité. Sur le train, la corrélation entre le chauffage et max(0, seuil_b − T_b filtrée)
    est > 0,5 pour au moins 90 % des bâtiments, et |corr(éclairage, T) − corr(chauffage, T)| > 0,2 pour au moins
    90 % des bâtiments (`-k usages`)
  - [ ] T1-CA8 : taux empiriques d'absence et de pic à ±4 écarts-types de Poisson des taux de H9 ; aucun pic pendant
    une absence ; `duration_steps` d'un événement tronqué comparé à une valeur attendue écrite en dur (`-k events`)
  - [ ] T1-CA9 : génération complète en < 10 s, valeur affichée (`-k timing`)
  - [ ] T1-CA10 : **tests de propriétés statistiques** (D6), qui doivent échouer si la constante correspondante est
    modifiée. Les sorties avec et sans bruit (`_generate(noise=False)`) partagent `params` et `events` ; le rapport
    bruité / non bruité a une espérance ≈ 1 et un écart-type de log cohérent avec H7bis. Sont aussi vérifiés :
    autocorrélations de H5 et H7bis ; température (minimum mi-janvier, moyenne ≈ 12 °C, minimum journalier vers
    5 h) ; éclairage résidentiel égal à son plancher en pleine journée d'été, et tertiaire égal à son plancher la
    nuit et les jours chômés ; base des prises tertiaires ; moyennes des parts de H4 par profil ; rapport week-end / semaine des prises résidentielles
    ≈ 1,15 avant bruit ; rapport hors occupation / occupation du chauffage ≈ 0,6 ; effet des jours fériés (tertiaire
    et résidentiel) ; effet des absences (éclairage au plancher, chauffage inoccupé). Tolérances justifiées en commentaire,
    avec la valeur observée à la seed 0 (`-k properties`)
  - [ ] T1-CA11 : `model_view()` ne contient aucun champ de diagnostic ; aucun `series_id` ne contient de nom
    d'usage (`-k model_view`)
  - [ ] T1-CA12 : entrées invalides → `ValueError` (`-k invalid`)
  - [ ] T1-CA13 : mesures affichées par `tests/conftest.py` (`pytest_terminal_summary`, lisant les
    `user_properties`), sans `UserWarning`. `python -m pytest -q -W error tests/test_hier_data.py` passe
    (`-k` : toute la suite)

### T2 — Splits, origines et garde du test
- Fichiers : `src/toyforecast/hier_split.py`, `tests/test_hier_split.py`
- Interface :
  - `SPLITS` (dates P6) ;
  - `origins(split, per_day) -> DatetimeIndex` ;
  - `subset_b(split)` ;
  - `windows(data, origins) -> (context [O, N, 336], target [O, N, 48])` ;
  - `day_blocks(split, block_days)` ;
  - `require_not_test(split, final_evaluation=False)`.
- Critères d'acceptation :
  - [ ] T2-CA1 : effectifs d'origines et de blocs exactement ceux de H11 et H12 (`-k counts`)
  - [ ] T2-CA2 : pour tout split et toute origine, dernière cible < fin du split, et contexte entièrement antérieur à
    l'origine (`-k boundaries`)
  - [ ] T2-CA3 : `windows` lève une erreur si une cible dépasse la fin du split (`-k guard_targets`)
  - [ ] T2-CA4 : toute fonction d'évaluation ou de décision (T4, T5, T6, runner) appelée sur `"test"` sans
    `final_evaluation=True` lève une erreur. Le test **cherche ces points d'entrée et les appelle tous**, cibles
    comprises (`-k no_test_read`)
  - [ ] T2-CA5 : anti-fuite. Perturber toutes les valeurs à partir de l'origine ne change pas le contexte extrait,
    ni la prévision de J-1 et de J-7 (`-k leakage`)

### T3 — Baselines multi-séries en quantiles dégénérés
- Fichiers : `src/toyforecast/hier_models.py`, `tests/test_hier_models.py`
- Interface : `predict(name, context) -> array [O, N, 48, 9]` pour `persistence_j1` (y[o + k − 48]) et `naive_j7`
  (y[o + k − 336]).
- Critères d'acceptation :
  - [ ] T3-CA1 : sur une hiérarchie de test, les prévisions égalent les valeurs décalées, pour les 9 quantiles (`-k shift`)
  - [ ] T3-CA2 : J-1 et J-7 sont cohérentes (cohérence ≤ 1e-9) (`-k coherent`)
  - [ ] T3-CA3 : sur une série et un jour, elles coïncident avec `Persistence` et `WeeklyNaive` de l'ancien chemin
    (`-k legacy`)

### T4 — Métriques hiérarchiques
- Fichiers : `src/toyforecast/metrics_hier.py`, `tests/test_metrics_hier.py`
- Interface :
  - `score_cube(pred, target, meta, scale, split) -> ScoreCube`, où le cube contient, par [seed, série, jour], la somme
    des pinball sur les 9 quantiles, Σ|e|, Σe², Σ|y|, Σy et le nombre de points ;
  - fonctions d'agrégation `wql_rel`, `mase`, `nrmse`, `coherence`, `wql_by_step` et `geo_mean_levels`.
- Critères d'acceptation :
  - [ ] T4-CA1 : identité dégénérée, WQL = Σ|e| / Σ|y| à 1e-12 près (`-k degenerate`)
  - [ ] T4-CA2 : WQL relatif de J-7 = 1 exactement ; une prévision parfaite donne 0 (`-k wql`)
  - [ ] T4-CA3 : l'échelle du MASE ne dépend que du train (perturber val ou test ne la change pas) et égale la MAE de
    J-7 calculée à la main (`-k mase`)
  - [ ] T4-CA4 : moyennes géométriques sur des valeurs connues (`-k geomean`) ; NRMSE et cohérence sur des cas faits à
    la main (`-k nrmse or coherence`)
  - [ ] T4-CA6 (D5) : chaque métrique peut être calculée **hors jours fériés** : sont exclues les origines dont au
    moins une cible tombe un jour férié. Rapportée en sensibilité (`-k holidays_excluded`)
  - [ ] T4-CA5 : erreur par pas, 48 valeurs, dont la moyenne des numérateurs et dénominateurs reconstitue le WQL global
    (`-k by_step`)

### T5 — Bootstrap, fonction de décision, MDE, Holm — **TRANSFÉRÉ au projet B (plan v4), si §0 validé**
- **SUSPENDU le 2026-12-16** (décision de l'utilisateur) : ne pas lancer avant la révision du périmètre du programme.
- Fichiers : `src/toyforecast/stats.py`, `tests/test_stats.py`
- Interface :
  - `paired_bootstrap(cubes: dict[arm, ScoreCube], metric, n_boot=5000, block_days=2, seed) -> BootResult`, avec g
    ponctuel et g* par niveau et agrégé, selon H13 et H14 (seeds × postes × blocs) ;
  - `ci`, `pvalue` ;
  - `holm(pvalues, alpha=0.05)` ;
  - `decide(boot, flops_ratio=None, holm_rejected=None) -> {"verdict": "retenu"|"rejeté"|"non concluant",
    "flops_control_required": bool, "details": ...}`, critère §4 et H16 ;
  - `mde(boot_aa, alpha, power=0.8)`, selon H15.
- Critères d'acceptation :
  - [ ] T5-CA1 : deux bras identiques donnent g* = 0 pour toutes les réplications ; un bras artificiellement meilleur
    de 5 % sur toutes les séries est « retenu » ; un bras dégradé de 5 % à un seul niveau est « rejeté » (dégradation
    avérée) ; un effet de 1 % est « non concluant » (`-k decide`)
  - [ ] T5-CA2 : `flops_control_required` est vrai si et seulement si flops_ratio > 1,20 (`-k flops`)
  - [ ] T5-CA3 : Holm sur un exemple de référence ([0,01 ; 0,04 ; 0,03] à α = 0,05 → seul le premier est rejeté)
    (`-k holm`)
  - [ ] T5-CA4 : appariement. Deux bras évalués dans un même appel reçoivent les mêmes postes, blocs et indices de
    seeds (`-k paired`) ; même seed → même résultat (`-k reproducible`)
  - [ ] T5-CA5 : calibration A/A sur données simulées sans effet (200 répétitions, petite hiérarchie, n_boot = 500 en
    test) : taux de rejet de l'IC à 95 % ∈ [0,02 ; 0,10] (`-k calibration`, < 30 s)
  - [ ] T5-CA6 : MDE(α) décroissant en α ; MDE(0,025) > MDE(0,05) ; formule de H15 vérifiée ; la métrique (WQL ou
    MASE) se passe en argument (`-k mde`)
  - [ ] T5-CA7 : la sensibilité aux blocs de 7 jours se paramètre et se rapporte (`-k block7`)

### T6 — Réconciliation sur la médiane : BU, MinT-shrink, sensibilités — **TRANSFÉRÉ au projet B (plan v4), si §0 validé**
- **SUSPENDU le 2026-12-16** (décision de l'utilisateur) : ne pas lancer avant la révision du périmètre du programme.
- Fichiers : `src/toyforecast/reconcile.py`, `tests/test_reconcile.py`
- Interface :
  - `bottom_up(yhat_bas, S)` ;
  - `mint_fit(residuals [31, 48, N], S, variant="shrink"|"s1"|"wls"|"s3") -> MintModel` (normalisation par pas k̂_h,
    48 pas regroupés, sans centrage, division par n, λ de Schäfer-Strimmer borné à [0, 1], cible diagonale, plancher
    H20, compteur d'activations) ;
  - `MintModel.apply(yhat [.., N]) -> ỹ` ;
  - `lambda_`, `floor_activations`.
- Critères d'acceptation :
  - [ ] T6-CA1 : BU donne une prévision cohérente, avec un bas inchangé (`-k bu`)
  - [ ] T6-CA2 : MinT donne une prévision cohérente à 1e-9 près (`-k coherent`) ; avec W = I, on retrouve OLS
    S(SᵀS)⁻¹Sᵀ (`-k ols`) ; G est invariante à W → cW (`-k invariance`)
  - [ ] T6-CA3 : **repli décidé par l'utilisateur (2026-12-15), R n'étant pas disponible** (pas de paquet apt).
    `hts` (GPL-3) n'est ni utilisé ni copié. Deux volets :
    - (a) **tests de propriétés** (obligatoires) : sorties exactement cohérentes ; projecteur (une prévision déjà
      cohérente est inchangée, à 1e-9 près) ; invariance à W → c·W ; W = I ≡ OLS ; λ = 1 ≡ WLS-var (W diagonale) ;
      λ ∈ [0, 1] (`-k properties`) ;
    - (b) **oracle Nixtla `hierarchicalforecast`** (Apache-2.0), installé dans un environnement jetable, hors
      dépendances du dépôt. Le cas construit utilise des résidus de **moyenne exactement nulle par série**, ce qui
      neutralise la divergence de centrage. Les entrées sont stockées dans `tests/data/mint_oracle_inputs.npz`, et la
      version de Nixtla et les sorties (λ, matrice de réconciliation) dans `tests/data/mint_oracle_nixtla.json`.
      L'écart de diviseur (n contre n − 1) ne change pas la matrice de réconciliation (invariance d'échelle). Critères :
      matrices de réconciliation égales à 1e-8 près, et λ égaux à 1e-6 près (tolérance déclarée ; l'écart résiduel
      éventuel est expliqué dans le compte rendu) (`-k nixtla`). **Si Nixtla ne peut pas être installé, le volet (a)
      suffit pour clore C1**, et l'absence d'oracle externe est consignée comme limite dans cette spec et dans le
      CHANGELOG.
  - [ ] T6-CA4 : multiplier les résidus du pas h par c_h ne change ni Ŵ ni λ après normalisation par pas
    (`-k step_norm`)
  - [ ] T6-CA5 : s1 = médiane des 48 λ_h calculés sur 31 vecteurs ; s2 = W diagonale non centrée ; s3 = 3 tranches de
    16 pas (`-k sensitivities`)
  - [ ] T6-CA6 : sur une W rendue singulière, le plancher s'active et est compté ; un échec de Cholesky résiduel lève
    une erreur explicite (`-k posdef`)
  - [ ] T6-CA7 : la fonction n'accepte que des résidus de val-A (garde de split) (`-k split_guard`)

### T7 — Runner hiérarchique et journal `experiments/runs.csv`
- Fichiers : `src/toyforecast/run_experiment.py` (aiguillage par `kind`), `src/toyforecast/hier_run.py`,
  `src/toyforecast/runlog.py`, `configs/c1-socle.json`, `configs/smoke_hier.json`, `.gitignore`,
  `tests/test_hier_run.py`
- Contenu :
  - Sans `kind`, ou avec `kind: "legacy"`, le chemin actuel est inchangé (`REQUIRED`, `registry.csv`, `best_nMAE`).
  - `kind: "hier"` génère, évalue sur `eval_splits`, écrit `results/<exp_id>/` (config, résultats par niveau et
    agrégés, résultats par pas, meta avec versions et hash d'environnement), ajoute **une ligne par run** dans
    `experiments/runs.csv` et une ligne dans `registry.csv`, avec `best_model` et `best_nMAE` vides (champ documenté).
  - Le `run_id` est un UUID4 court, distinct de l'`exp_id`. L'`exp_id` reçoit un suffixe anti-collision s'il existe
    déjà.
  - `.gitignore` : `results/` et `data/generated/`.
- Colonnes de `runs.csv` :
  - identification : `run_id, exp_id, date, commit, dirty, config_path, config_hash, cycle, axis, arm, model, seed, lr,
    eval_split` ;
  - budget : `n_params, tokens_seen, tokens_per_param, flops_train` ;
  - environnement : `wall_time_s, device, hardware, torch_threads, python_version, torch_version, packages, env_hash` ;
  - métriques : `wql_rel_{poste,batiment,bas,agg}, mase_{poste,batiment,bas,agg}, nrmse_{poste,batiment,bas,agg},
    coherence_{poste,batiment}`.

  Pour les baselines : `n_params = 0`, `tokens_seen = 0`, `tokens_per_param` vide. Le format est documenté dans le
  docstring de `runlog.py` (définition de « tokens vus » : patchs d'entrée et de sortie traités pendant l'entraînement).
- Critères d'acceptation :
  - [ ] T7-CA1 : `python -m pytest -q` passe, avec `tests/reference_scores.json` et `tests/test_oracle.py` inchangés
    (`git diff --exit-code tests/reference_scores.json tests/test_oracle.py`)
  - [ ] T7-CA2 : `python -m toyforecast.run_experiment configs/smoke.json` est inchangé et tourne en < 30 s
  - [ ] T7-CA3 : `python -m toyforecast.run_experiment configs/smoke_hier.json` tourne en < 30 s, sans torch
    importé (`-k smoke_hier`, vérifie `"torch" not in sys.modules`)
  - [ ] T7-CA4 : deux runs lancés dans la même seconde ont des `run_id` et des `exp_id` distincts (`-k collision`)
  - [ ] T7-CA5 : `runs.csv` contient exactement les colonnes ci-dessus ; l'en-tête est écrit une seule fois
    (`-k runlog`)
  - [ ] T7-CA6 : une config avec `eval_splits: ["test"]` sans `final_evaluation` est refusée avant tout calcul
    (`-k refuse_test`)
  - [ ] T7-CA7 : deux exécutions `hier` identiques donnent des métriques identiques (baselines numpy, égalité stricte)
    (`-k reproducible`)

### T8 — Extra `[tsfm]` et tests marqués `tsfm`
- Fichiers : `pyproject.toml` (extra `[tsfm]` épinglé selon H22 ; marqueur `tsfm` déclaré ; `addopts = "-m 'not tsfm'"`),
  `src/toyforecast/tsfm_adapters.py` (chargement de Chronos-2, Chronos-3-tiny, TimesFM-3 et Toto-2.0-4m ; contexte de
  336 ; extraction des 9 quantiles ; padding documenté), `src/toyforecast/torch_utils.py` (H23),
  `tests/test_tsfm.py` (marqueur `tsfm`, `pytest.importorskip`)
- Installation : `pip install -e ".[tsfm]" --extra-index-url https://download.pytorch.org/whl/cpu`, **sur demande
  d'autorisation**. En cas d'échec de résolution, extra `[bench]` dans un `.venv-bench` séparé, et l'échec est consigné.
- Critères d'acceptation (`python -m pytest -m tsfm -v`, sortie consignée dans le compte rendu et le CHANGELOG) :
  - [ ] T8-CA1 : Chronos-2 et Chronos-3-tiny se chargent avec `chronos-forecasting==3.0.0` et la classe de pipeline
    attendue (`-k chronos_load`)
  - [ ] T8-CA2 : indépendance au batch. Pour Chronos-2 et Chronos-3-tiny en univarié, avec `cross_learning=False`
    explicite, la prévision d'une série reste dans `allclose(rtol=1e-4, atol=1e-4·mean|y_ctx|)` quand on change
    `batch_size` (1, 8, 31) et la composition du batch. Contrôle positif : avec `cross_learning=True`, Chronos-3 sort
    de la tolérance ; si ce n'est pas le cas, le test signale « contrôle positif non concluant » sans échouer
    (`-k batch_independence`)
  - [ ] T8-CA3 : padding de Toto-2.0-4m. Un contexte de 336 complété à gauche à 352 avec `target_mask=False` donne une
    sortie finie de forme (9, 48). Remplacer les 16 valeurs de padding (zéros, puis bruit aléatoire) laisse la
    prévision dans `allclose(rtol=1e-6, atol=1e-6·mean|y_ctx|)` (`-k toto_padding`)
  - [ ] T8-CA4 : même appel répété → écart relatif ≤ 1e-6, tolérance (a) (`-k repeat`)
  - [ ] T8-CA5 : TimesFM-3 se charge sur CPU et renvoie (9, 48) sur un contexte de 336 ; ses poids sont dans le cache
    HF hors dépôt (`git status` propre) (`-k timesfm`)
  - [ ] T8-CA6 : la suite par défaut (`python -m pytest -q`) ne collecte aucun test `tsfm` et reste < 120 s

### T9 — `cost_probe` — **TRANSFÉRÉ au projet B (plan v4), si §0 validé**
- Fichiers : `src/toyforecast/cost_probe.py` (appelé par le runner, `kind: "cost_probe"`), `configs/c1-cost-probe.json`,
  `tests/test_cost_probe.py` (la partie sans torch, comme l'extrapolation, est testée hors marqueur)
- Contenu : mesures (i) à (v) du §4 ; **aucun scoring** (les cibles ne sont pas lues : `windows` est appelée en mode
  `context_only`). Extrapolation au budget B de C2 et de C5, comparée au plan (≈ 1 h et ≈ 1,4 h) ; sortie « dans le
  budget / ordre de coupe nécessaire (étape n) ».
- Critères d'acceptation :
  - [ ] T9-CA1 : `python -m toyforecast.run_experiment configs/c1-cost-probe.json` se termine en < 10 min et écrit les
    mesures et l'extrapolation dans `results/<exp_id>/` et une ligne par mesure dans `runs.csv`
  - [ ] T9-CA2 : un test vérifie que `cost_probe` n'accède jamais aux cibles (`-k no_targets`)
  - [ ] T9-CA3 : extrapolation testée sur des temps fictifs (`-k extrapolation`)

### T10 — Mise à jour des règles (accords P9 et v3.4)
- Fichiers : `.claude/rules/data.md`, `.claude/rules/compute.md`, `CLAUDE.md` (section Commandes)
- Contenu :
  - `data.md` : générateur hiérarchique `make_hierarchy` autorisé ; normalisation par instance sur le contexte seul
    autorisée ; échelle du MASE calculée sur le train ; ajout de `src/toyforecast/hier_*.py` aux `paths`.
  - `compute.md` : extra `[tsfm]` (avec l'index CPU) ; `experiments/runs.csv` écrit par le runner seul ; marqueur
    `tsfm` ; tolérances (a), (b) et (c), avec « aucune garantie entre machines ».
  - `CLAUDE.md` : commandes `pytest -m tsfm` et smoke hiérarchique.
- Critères d'acceptation :
  - [ ] T10-CA1 : diff relu par l'utilisateur avant le commit (accord explicite au moment de `/pipeline`)

### T11 — Diagnostic du générateur (demandé à la validation)
- Fichiers : `src/toyforecast/hier_diagnostics.py` (appelé par le runner pour `kind: "hier"`),
  `tests/test_hier_diagnostics.py`
- Contenu, écrit dans `results/<exp_id>/diagnostics/` :
  - (a) un bâtiment tiré au hasard avec une seed déclarée, sur une semaine d'hiver (du lundi 2026-01-12 au dimanche
    2026-01-18, dans le train) et une semaine d'été (du lundi 2025-07-07 au dimanche 2025-07-13). Pour chaque usage,
    plus le résidu et le parent : séries en CSV, plus une figure SVG construite sans dépendance (polylignes écrites en
    numpy et en texte, aucun ajout de matplotlib) ;
  - (b) le tableau des corrélations de Pearson entre usages et avec le parent, sur les séries normalisées (chaque
    série divisée par sa moyenne du train), calculées sur le train par bâtiment puis moyennées sur les 72 bâtiments
    (moyenne et écart-type). Il contient aussi la corrélation de **chaque usage et du résidu avec le bâtiment parent**,
    calculée séparément en **hiver** (2025-12-01 → 2026-02-28) et en **été** (2025-06-01 → 2025-08-31), deux
    périodes du train. Pour chaque usage et chaque saison, la part des bâtiments où cette corrélation dépasse 0,95 est
    rapportée. Si elle dépasse 10 %, une **alerte** est écrite dans le diagnostic et dans la sortie console. Depuis la
    révision de H10 (a) (2026-12-16), c'est un **diagnostic sans seuil** : un enfant qui domine le bâtiment lui est
    corrélé de façon réaliste. L'alerte signale le cas, l'utilisateur juge ;
  - (c) les valeurs mesurées des critères H10 (a) à (d), face à leur seuil, pour les seeds de données 0 **et 1** (D7).
- Critères d'acceptation :
  - [ ] T11-CA1 : les fichiers (a), (b) et (c) sont produits par `configs/c1-socle.json` ; le SVG est un XML valide
    (`-k diagnostics`)
  - [ ] T11-CA2 : le diagnostic ne lit que le train (`-k train_only`)
  - [ ] T11-CA3 : (a), (b) et (c) sont présentés à l'utilisateur à la clôture de C1 (`/analyse`), qui juge du
    réalisme de la hiérarchie

## 7. Critères globaux
- [ ] `ruff check src tests` ne signale rien
- [ ] Smoke run (`configs/smoke.json`) OK et < 30 s sur dépôt propre ; `configs/smoke_hier.json` OK et < 30 s
- [ ] `tests/reference_scores.json` inchangé
- [ ] `python -m pytest -q` < 120 s ; `python -m pytest -m tsfm` vert, sortie consignée (réponse 3)
- [ ] `configs/c1-socle.json` exécuté : J-1 et J-7 scorés à tous les niveaux sur val-A et val-B ; WQL relatif de J-7
  = 1 ; cohérence des baselines = 0
- [ ] `configs/c1-cost-probe.json` exécuté : coûts de B et de l'attention de groupe mesurés ; verdict de budget explicite
- [ ] Aucune lecture du test (T2-CA4, T7-CA6)

## Annexe A — Bullet points `/spec` du plan (§6 C1, recopiés)
- Générateur hiérarchique : option A (12 × 6 × 4 = 372 séries), dimensions paramétrables (B non implémentée). Bâtiment =
  Σ sous-compteurs + résidu, poste = Σ bâtiments, sommes exactes (test à 1e-9 près). Début 2025-05-01, 730 jours, pas
  de 30 min, seed explicite.
- Hétérogénéité : profils résidentiel et tertiaire (mélange par poste) ; température synthétique commune avec bruit
  local, qui pilote la thermosensibilité, stockée mais non exposée aux modèles ; pas de DR.
- Matrice S et métadonnées par série (niveau, parent, profil) exposées.
- Splits train / val-A / val-B / test (dates P6) et rôle de chacun (P5), avec un test qui vérifie qu'aucune fonction de
  décision ne lit le test — cibles comprises (règle origine + horizon ≤ fin du split). Origines : 4 par jour sur val-B
  et test (P7), sous-ensemble B défini.
- Métriques et agrégation : définitions exactes du §4 (WQL relatif à J-7, MASE m = 336, NRMSE, moyennes géométriques,
  cohérence).
- Inférence et décision : bootstrap hiérarchique seeds × blocs de 7 jours (§4) ; fonction de décision qui renvoie
  retenu / rejeté / non concluant selon le critère du §4, avec contrôle à FLOPs égaux signalé ; fonction d'effet minimal
  détectable (test A/A, puissance 80 %, §4) ; correction de Holm pour C3 (ii). *(Amendé par la réponse 6 : postes ×
  blocs de 2 jours, ≥ 5 000 tirages ; voir H12 à H15.)*
- Réconciliation sur la médiane : BU et MinT (shrink), covariance estimée sur les résidus de val-A seulement, selon la
  ligne « Estimation MinT » du §4 ; sensibilités hors décision : λ sur 31 vecteurs, WLS diagonale, tranches de 16 pas.
- Éléments issus de la cartographie : identifiant de run distinct de l'`exp_id` ; aiguillage du runner par type
  d'expérience ; suite de tests < 120 s ; smoke hiérarchique réduit < 30 s, sans torch ; `results/` et données générées
  dans `.gitignore` ; `compute.md:8` étendu à `experiments/runs.csv` ; installation de `[tsfm]` sur demande
  d'autorisation.
- Reproductibilité sous torch : seed fixée, algorithmes déterministes, nombre de threads fixé, tolérance déclarée à
  l'avance ; chemin existant couvert par `tests/reference_scores.json` avec égalité stricte.
- Baselines J-1 et J-7 étendues à toutes les séries, en sortie quantile dégénérée (documenté).
- Journal `experiments/runs.csv` (P9), écrit par le runner : colonnes du §3 M3+, hash de config, bras, axe, cycle,
  split évalué, tokens vus, ratio tokens/paramètres.
- Mises à jour de règles de P9 (data.md, compute.md), avec accord.
- Test obligatoire du padding de Toto-2.0 ; chargement de Chronos-2 et Chronos-3-tiny avec `chronos-forecasting`
  3.0.0 ; test d'indépendance au batch de Chronos-2 et Chronos-3 en univarié.
- Implémentation du squelette : torch pur, sous réserve de l'API de `PyTorchModelHubMixin` (vérifiée, §2 q0).
- Contraintes : numpy et pandas seulement pour le socle ; smoke run < 30 s inchangé ; `tests/reference_scores.json`
  inchangé.
