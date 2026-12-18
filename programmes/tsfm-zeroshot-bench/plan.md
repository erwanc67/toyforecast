# Programme : Benchmark zero-shot des modèles de fondation (TSFM) pour la prévision énergétique locale

- Slug : `tsfm-zeroshot-bench` · Statut : **validé** (v2.1, 2026-12-16) ; **recadrage v3 en attente de validation** (2026-12-17) — Gate 0 validé — en cours : C1
- Créé le : 2026-12-15 · Dernière mise à jour : 2026-12-16
- Demande d'origine : annexe A (mission, recopiée telle quelle) ; annexe B (corrections et réponses de l'utilisateur,
  2e message) ; annexe C (proposition de configuration `.claude/` du nouveau dépôt, à valider) ; annexe D (sources de
  données et documents de référence, 3e message)

## 0. Recadrage de périmètre (v3, 2026-12-17) — méthodologie inchangée

**Nommage.** Pour ne pas entrer en collision avec les phases 0 à 3 de la mission (qui restent les étiquettes des cycles :
Phase 1 = tracer bullet C2, Phase 2 = C3 et C4, Phase 3 = C5), les deux périmètres demandés s'appellent ici **P1** et **P2**.

| | **P1 : engagé** (cycles C0 à C5) | **P2 : extension, planifiée, non engagée** (cycle C6) |
|---|---|---|
| Datasets | OPSD (6 foyers résidentiels) et EXPESIGNO (165 foyers) | Liander 2024 (candidat A) ; FeederBW ; extensions retenues au Gate 0 (GoiEner, HEAPO, Ausgrid ou Fluvius) ; LCL et Electricity UCI comme groupe contaminé connu |
| Modèles | Chronos-1 (T5), Chronos-2, Chronos-3 ; TimesFM 2.5 et 3 ; Toto 1.0 et 2.0. **Une taille par famille** (H11) | Modèles de diversité (Moirai 1.1 et 2.0, TiRex, TiRex-2, Sundial, TabPFN-TS, Kairos, TTM) ; Chronos-Bolt, TimesFM 1.0 et 2.0, `chronos-2-synth` ; optionnels (TS-ICL, Timestral, FlowState, Lag-Llama) ; **axe de taille** (Chronos-3 ×5, Toto 2.0 ×5, Bolt ×4) |
| Covariables | Quatre régimes 0 à 3, mais **2 et 3 seulement sur EXPESIGNO** (OPSD : 0 et 1) | Régimes sur les nouveaux datasets qui les fournissent (Liander 2024 : prévisions météo versionnées) |
| Baselines, tracer bullet, réglages gelés | Oui : toutes les baselines du §4, tracer bullet C2, tableau des réglages gelé | Réutilisés tels quels |
| Contamination | Tableau documentaire (E2) ; OPSD et EXPESIGNO « non vus » | **E12** (contrôle avant / après, Chronos-3 × FeederBW) |
| Questions | Q1, Q2b, Q2c, Q3, Q4 (sans axe de taille) | Q2a, Q5 (la partie E12) |
| Gates | 0, 1 (fin de C2), 2 (fin de C3) | Un gate d'ouverture (voir C6) |

**Ce que le recadrage retire de P1 (reporté en P2, pas supprimé).**
- Les datasets Liander, FeederBW et les extensions : les décisions du Gate 0 (Liander A avec protocole d'un an, FeederBW obligatoire,
  groupe contaminé LCL + Electricity UCI) sont conservées et passent en P2.
- Les modèles de diversité et les optionnels, Chronos-Bolt, TimesFM 1.0 et 2.0, `chronos-2-synth`. Conséquence : P1 n'a
  plus besoin des environnements Python 3.11 (TimesFM 1.0/2.0, MOMENT) ni de ceux de Moirai, Sundial, Kairos, TTM.
- L'axe de taille (Q2a, E6) : une seule taille par famille ; le front de Pareto (Q4, E11) ne compare donc que des systèmes.
- E12 (Q5) : P1 n'a aucun couple éligible (OPSD et EXPESIGNO ne recoupent la coupure d'aucun modèle). La contamination
  est rapportée par la documentation seulement (niveau L, E2), ce qui est dit dans le rapport.
- L'objectif de « 6 à 10 datasets » de la mission et la dérogation à un an de Liander (M4) : sans objet en P1, car OPSD
  et EXPESIGNO ont plus de deux ans.
- **Statistiques globales** : avec N = 2 datasets, Friedman + Nemenyi n'est pas informatif. Le plan prévoyait déjà de le
  produire même si N est trop petit, avec cette réserve (C2) ; en P1 il est rapporté « non applicable (N = 2) » et le
  classement repose sur les résultats par dataset, le bootstrap hiérarchique et le DM-HLN sur les tâches clés (2 en P1,
  une par dataset). Le classement global reste du ressort de P2.

**Ce que le recadrage ne retire pas.**
- Les corrections M1 à M10, les niveaux de preuve L / B / B-intra / A, le critère « domine », le pivot (skill vs seasonal
  naive journalier), le naïf probabiliste, la persistance Ensemble, M4 (train et val avant tous les blocs de test),
  M6 (niveaux 1 et 2), M10 (quantile 0,5).
- Les décisions du Gate 0 (1 à 16), le tableau des réglages d'inférence (`cross_learning=False`, `clip_nonnegative=False`
  partout, ≥ 100 échantillons), la procédure de δ, les règles EXPESIGNO / ELECTER, la limite de 1 500 h H100 (le besoin de P1 sera estimé au Gate 1 ;
  le plafond est partagé avec C6).
- Les cycles C0 à C5 et leurs critères de sortie, avec la portée P1. Les lots de C3 sont réduits à (a) noyau P1,
  (c) OPSD + EXPESIGNO, (d) covariables, agrégats, SLURM ; le lot (b) (diversité, optionnels) passe en C6.
- Le harness reste extensible : l'interface d'adaptateur et le schéma de données de C1 sont spécifiés pour tout le
  roster, pas seulement P1 (pas de refonte pour P2).

**Ce que P1 rend plus dépendant de questions ouvertes.** EXPESIGNO fait maintenant la moitié du benchmark :
- **H8** ([A] accord GAEL / [B] dépôt recréé) conditionne le réel de C2, tout E7c et E7c-placebo ;
- **H9** (ECMWF / MARS, requis au Gate 1) conditionne E7b-NWP ; sans lui, P1 rapporte seulement la météo observée,
  déclarée oracle (E7b) ;
- sans EXPESIGNO réel, P1 ne produit que des résultats OPSD et EXPESIGNO synthétique : le Gate 2 ne pourrait pas être franchi
  sur les volets DR et NWP.

**Relecture par `reviewer-programme` : seulement aux points de passage importants.**
- (1) **Avant le Gate 2** (fin de C3), sur le plan à jour et la liste figée des cellules du niveau 2 ;
- (2) **Avant C4**, sur la configuration de campagne (matrice de tâches, budget, ordre de lancement).
- Aucune relecture à chaque PR ni sur la spec du squelette de C1 : cela remplace la demande antérieure de relire la PR de
  la spec. La règle du skill `/programme` (relecture avant validation d'un plan) est appliquée à ces deux points seulement ;
  toute révision qui change le périmètre ou le critère « domine » reste soumise à la validation de l'utilisateur. Les reviewers de `/pipeline` (spec, méthodo, code) restent actifs
  tâche par tâche, car c'est ce qui garde le code correct.

**Hypothèse à valider (H11).** Toto : « Toto » est lu comme **Toto 1.0 et Toto 2.0**. Tailles par défaut : Chronos-1
T5-base, Chronos-3 base, Toto 2.0 313m. Ce sont les tailles retenues dans la proposition de roster de l'inventaire (§2.2) pour le niveau 1.
Corrige-les si tu veux d'autres tailles.

## 1. Objectif et livrables

**Objectif.** Construire un benchmark zero-shot reproductible, extensible et statistiquement rigoureux des TSFM sur des
données électriques locales (foyer, bâtiment, départ BT/HTA, poste, petit agrégat), consommation surtout, production en
second. Il sert un papier de journal (benchmark multi-architectures, puis volet PEFT), l'audit de contamination
TSFMAudit, et fournit des courbes descriptives erreur–taille et erreur–coût par famille, une des entrées du
dimensionnement AI.Grids (pas une loi d'échelle causale, cf. E6).

**Ce que le programme ne produit pas.** Aucune affirmation causale sur un élément d'architecture : la question causale
« quel élément d'architecture aide » appartient au programme `tsfm-tiny-archi` (niveau A, ablations contrôlées). Aucun
fine-tuning ni PEFT ; le harness doit seulement permettre de brancher plus tard un bras « adapté » sans refonte.

**Hébergement.** Le harness vit dans un **nouveau dépôt dédié `tsfm-energy-bench`** (réponse 1). Le dépôt
`toyforecast` garde ce plan et le livrable de Phase 0 (`docs/phase0_inventory.md`). La configuration `.claude/` du
nouveau dépôt est reprise de `toyforecast` et adaptée selon l'annexe C, à valider **avant** la création du dépôt.

**Livrables**
1. `docs/phase0_inventory.md` (dans `toyforecast`) : fiches modèles, fiches datasets, tableau de contamination,
   recommandation de socle, questions et hypothèses à valider (C0, Gate 0).
2. Dépôt `tsfm-energy-bench` : adaptateurs de données (schéma canonique), adaptateurs de modèles (interface unique),
   registre des modèles avec capacités, configs déclaratives, stockage Parquet des prévisions brutes et des métriques,
   métriques recalculables sans relancer les modèles, statistiques, génération de scripts SLURM avec reprise, tests.
3. Résultats du tracer bullet et estimation du budget GPU (Gate 1) ; point d'étape mini-tâche (Gate 2).
4. `docs/benchmark_report.md` (dans `tsfm-energy-bench`) et un script unique qui regénère toutes les figures et tous les
   tableaux à partir des configs et des prévisions stockées.

## 2. Questions de recherche

- **Q1** : quel système obtient le meilleur skill score relatif au seasonal naive journalier, avec quel intervalle de
  confiance, par dataset, niveau d'agrégation, horizon et saison ? Un modèle « domine » selon le critère du §4.
- **Q2a** [P2] (taille, intra-famille) : dans une famille multi-tailles (Chronos-3, Toto 2.0 au minimum), comment l'erreur et
  le coût d'inférence évoluent-ils avec le nombre de paramètres ?
- **Q2b** (covariables et multivarié, à poids fixés) : pour un modèle donné qui les supporte nativement, que change le
  fait de lui fournir des covariables (calendaires, météo observée, NWP si disponible, alertes DR) ou un contexte
  multivarié, toutes choses égales par ailleurs (mêmes poids, mêmes origines, même contexte cible, mêmes réglages
  d'inférence et même composition des groupes) ?
- **Q2c** (familles d'architecture, descriptif) : comment les systèmes se classent-ils une fois regroupés par famille
  d'architecture ? Réponse descriptive, sans attribution causale (M1).
- **Q3** : le classement en qualité probabiliste (CRPS/WQL, couverture et largeur des intervalles 80 % et 90 %)
  concorde-t-il avec le classement en qualité ponctuelle ?
- **Q4** : quel est le front de Pareto erreur / coût (paramètres, mémoire maximale, latence par prévision sur CPU et GPU,
  heures GPU) ?
- **Q5** [P2 pour E12 ; E2 documentaire en P1] : quels couples (modèle, dataset) présentent un risque de contamination d'après la documentation des corpus, et
  les écarts observés sont-ils compatibles avec ce risque (contrôle temporel avant / après la date de coupure, M2) ?

## 3. Corrections méthodologiques

Toutes acceptées par l'utilisateur le 2026-12-15 (annexe B), avec deux précisions (M5, M9).

| # | Problème relevé | Correction proposée | Décision de l'utilisateur |
|---|---|---|---|
| M1 | Attribuer l'écart à l'architecture à partir d'un benchmark de systèmes pré-entraînés (niveau B) est confondu (données, taille, budget, tokenisation). | Q2 découpée : Q2a taille intra-famille formulée « dans la famille F… » (les tokens et le calcul d'entraînement varient avec la taille) ; Q2b covariables et multivarié = activation d'une entrée à poids fixés, comparaison contrôlée sur un seul facteur à l'inférence, affirmation limitée à « fournir X à M… », rien sur le mécanisme interne ; Q2c architecture = description, sans causalité. Question causale renvoyée à `tsfm-tiny-archi`. | acceptée |
| M2 | Comparer les scores « vu » / « non vu » confond contamination et difficulté du dataset. | (i) skill scores relatifs au naïf ; (ii) contrôle temporel intra-dataset : origines avant / après la date de coupure du corpus du modèle, quand la période du dataset la chevauche ; (iii) on rapporte un **risque**, pas un biais démontré. | acceptée |
| M3 | Point de contrôle OPSD « à ±1 point, protocole identique » sans description du protocole d'origine. | Récupérer le script ou la config d'origine. À défaut : contrôle **indicatif** (écart et causes candidates présentés), pas critère d'acceptation. | acceptée ; script d'origine introuvable → **protocole reconstruit `opsd_checkpoint_v0` déclaré comme référence**, contrôle indicatif (H1, annexe D) |
| M4 | Baselines entraînées + holdout saisonnier : risque de fuite si des données d'entraînement suivent un bloc de test. | Par dataset : train puis val strictement avant **tous** les blocs de test ; holdout saisonnier à l'intérieur de la période de test (≈ 2 ans de données requis) ; hyperparamètres sur val ; budget d'entraînement déclaré. | acceptée (les datasets d'un an n'ont pas de holdout saisonnier pour les baselines entraînées) |
| M5 | Friedman/Nemenyi sur des tâches non indépendantes (pseudo-réplication) ; Nemenyi peu puissant avec ~30 modèles. | Blocs du classement global = datasets (ou dataset × horizon), N déclaré ; bootstrap hiérarchique (séries dans dataset) ; DM avec correction HLN et Holm ; variance due à la graine d'échantillonnage rapportée à part. | acceptée, **avec précision** : avec 6 à 10 blocs, la faible puissance du Friedman global est **déclarée** dans le rapport, et les résultats **par dataset** sont donnés systématiquement en plus du classement global. |
| M6 | Explosion combinatoire de la grille, sans échéance. | Matrice de tâches en niveaux. **Niveau 1** (complet) : tous les modèles × datasets du noyau × 24 h × individuel et un agrégat × univarié × holdout saisonnier. **Niveau 2** : balayage de contexte, régimes de covariables, horizons court et long, autres agrégats, sur un sous-ensemble déclaré. Cellules absentes documentées. | acceptée |
| M7 | NRMSE / moyenne instable ou indéfini (charge nette avec PV, moyenne ≈ 0). | Pivot = skill score relatif au seasonal naive ; NRMSE réservé au point de contrôle et à la comparaison avec les travaux antérieurs. | acceptée |
| M8 | `toyforecast` est un bac à sable (synthétique, numpy/pandas, CPU). | Nouveau dépôt dédié `tsfm-energy-bench` (réponse 1, annexe C). | acceptée |
| M9 | `tsfm-tiny-archi` a retiré Moirai 2.0 et TTM-r2 de sa liste B (Python 3.13 ; pas de contexte 336 ni de quantiles). | Réévaluation ici, avec environnements isolés ; TTM-r2 exclu des métriques probabilistes faute de quantiles en zero-shot. La décision de `tsfm-tiny-archi` reste inchangée pour ce programme-là. | acceptée, **avec précision** : environnements isolés, **Python 3.12 pour Moirai** si 3.13 bloque. |
| M10 | Prévision ponctuelle non définie (médiane ou moyenne). | Quantile 0,5 pour tous les modèles, déclaré ; moyenne des échantillons en sensibilité pour les modèles qui en produisent. | acceptée |

## 4. Inputs validés

Réutilisés par `/spec` : ne pas reposer ces questions.

| Rubrique | Valeur | Source |
|---|---|---|
| Échelle | Locale : foyer, bâtiment, départ BT/HTA, poste, petit agrégat. Pas la charge nationale. | utilisateur (mission §1) |
| Pas de temps | 15 min, 30 min ou 1 h selon le dataset | utilisateur (§1) |
| Horizons | 24 h (référence) ; court (4–6 h) et long (168 h) quand la résolution et la longueur le permettent (niveau 2) | utilisateur (§5), M6 |
| Contexte | 168 h par défaut ; balayage 24 / 48 / 168 / 336 / 672 h sur un sous-ensemble (niveau 2) ; modèle à contexte maximal inférieur tronqué et signalé ; modèle à branches de contexte fixes (TTM) : branche inférieure la plus proche, écart d'information déclaré, pas de padding par zéros ; TTM restreint aux métriques ponctuelles | utilisateur (§5) ; relecture |
| Origines | Rolling origin, stride 24 h, sur une période de test fixée par dataset ; holdout saisonnier (au moins hiver / été / mi-saison) en plus du split temporel simple ; aucune donnée de la période de test dans un contexte avant son origine | utilisateur (§5) |
| Splits des baselines entraînées | Train puis val strictement avant tous les blocs de test ; holdout saisonnier dans la période de test | M4 |
| Agrégation spatiale | Série individuelle et agrégats (somme de N séries, plusieurs N) quand le dataset s'y prête | utilisateur (§5) |
| Régimes de covariables | 0 univarié (tous) ; 1 calendaires ; 2 météo observée sur l'horizon = **oracle déclaré** (dérogation explicite à la règle « aucune fuite », borne supérieure ; exclu des affirmations « domine » et Pareto, proposé Q-G0-3) et NWP réellement émise avant l'origine : pour EXPESIGNO (Grenoble), ECMWF run 00z de J−1, échéances 24–47, pour une origine à J 00:00 locale (couvre J 00–23 UTC ; décalage de 1 à 2 h en bord de journée **déclaré** ; défaut proposé : premières heures de l'horizon sans NWP = valeurs masquées, ou échéances 22–23 si MARS les fournit ; conversion heure locale ↔ UTC testée sur les jours de changement d'heure) ; 3 DR (EXPESIGNO), covariable future connue **seulement si l'alerte a été émise avant l'origine** : alertes émises à J−1 19:00–19:30, donc utilisables pour une origine ≥ J−1 19:30 (en particulier J 00:00 locale), oracle pour une origine antérieure (H7 levé). Groupe Contrôle (aucune alerte reçue) = **test placebo** de la covariable DR. Régimes 1–3 seulement pour les modèles qui les supportent nativement ; encodage commun autant que l'API le permet, écarts documentés | utilisateur (§5) |
| Prévision ponctuelle | Quantile 0,5 pour tous ; moyenne des échantillons en sensibilité | M10 |
| Quantiles communs | 0,1 … 0,9 | utilisateur (§5) |
| Réglages d'inférence | Tableau par modèle, figé au Gate 0 (C2 pour Chronos-2), déclaré et écrit dans les métadonnées Parquet. Points déjà connus (`notes/tsfm-fiches-modeles-B.md`) : Chronos-2/3 **`cross_learning=False`** en régime univarié (Chronos-3 l'active par défaut ; Chronos-2 fusionne tout le batch sinon) ; TimesFM-3 `use_symmetric_averaging`, `make_positive` (**False sur les tâches de charge nette**, qui peuvent être négatives) ; padding Toto au multiple de 32 (test) ; rollout TiRex ; nombre d'échantillons des modèles génératifs (Chronos-1, Sundial, Lag-Llama, Moirai 1.1) | relecture, dépôt |
| Graines | 3 au minimum pour les modèles à échantillonnage et pour les baselines entraînées (LightGBM, PatchTST) ; une exécution pour un modèle déterministe, justifiée par écrit | methodo.md, relecture |
| Métriques ponctuelles | MAE, RMSE, NRMSE (défaut : RMSE / moyenne de la cible sur la fenêtre de test ; plus NRMSE / étendue), MASE, toutes en espace original | utilisateur (§5) ; **définition du NRMSE à valider au Gate 0** (H5) |
| Métriques probabilistes | CRPS ou WQL sur quantiles communs, pinball par quantile, couverture et largeur des intervalles 80 % et 90 % | utilisateur (§5) |
| Métriques énergie locale | Erreur d'amplitude et d'horaire du pic journalier ; EXPESIGNO : métriques restreintes aux fenêtres DR | utilisateur (§5) |
| Métrique pivot | Skill score relatif au **seasonal naive journalier** (erreur de base et naïf probabiliste : Q-G0-1) ; hebdomadaire rapporté | utilisateur (réponse 5), M7 |
| Cible PV | Consommation quand elle est séparée de l'injection ; charge nette = tâche distincte | utilisateur (réponse 5) |
| Agrégation entre séries | Distribution complète (médiane, IQR) | utilisateur (§5) |
| Agrégation entre tâches | Moyenne géométrique des erreurs relatives au seasonal naive journalier ; rangs moyens | utilisateur (§5) |
| Statistiques | IC bootstrap hiérarchique (séries dans dataset ; origines en sensibilité) ; tâches à une ou quelques séries (agrégats) : bootstrap par blocs d'origines ; DM-HLN par paires sur les tâches clés, appliqué à la perte moyenne entre séries par origine, correction de Holm (tâches clés et famille de Holm : **proposition à valider, Q-G0-2**) ; Friedman + Nemenyi, blocs = datasets (ou dataset × horizon), N et faible puissance déclarés ; résultats par dataset toujours rapportés ; plusieurs graines pour les modèles à échantillonnage | M5, utilisateur |
| **Critère « domine »** | Affirmé seulement sur les tâches clés (où le DM est calculé) ; ailleurs, différence de skill et IC rapportés sans le mot « domine ». M domine M' sur une tâche clé si : IC 95 % bootstrap de la différence de skill exclut 0 **et** DM-HLN corrigé Holm p < 0,05 **et** écart ≥ 2 points de skill | utilisateur (réponse 4) |
| Coût | Paramètres, mémoire maximale, latence par prévision (CPU et GPU), heures GPU | utilisateur (§5) |
| Équité des instants | Jamais de mélange d'ensembles d'instants dans E4 ou E5. Classement global (Friedman, moyenne géométrique) sur des blocs complets : les modèles absents de certaines cellules (baselines entraînées) en sortent et sont classés à part sur le sous-ensemble commun. Datasets d'un an : **proposition à valider (Q-G0-4)** : baselines entraînées absentes des cellules holdout saisonnier, documentées comme cellules absentes | relecture, M4 |
| Baselines | Seasonal naive jour et semaine, climatologie / profil moyen, ETS et AutoARIMA (statsforecast), LightGBM (calendaire + lags), un modèle profond from scratch (PatchTST ou équivalent) | utilisateur (§3) |
| Roster | Noyau : Chronos-1, Chronos-Bolt, Chronos-2, Chronos-3 (5 tailles) ; TimesFM-2.0, 2.5, 3 (1.0 si coût faible) ; Toto 1.0, Toto 2.0 (toutes tailles). Diversité à confirmer en C0 : Moirai 1.1 / 2.0, TiRex, Sundial, TabPFN-TS, Kairos, TTM. Optionnels : MOMENT, Lag-Llama, FlowState, TS-ICL (EDF), Timestral (Mistral) **seulement si les poids sont accessibles**, sans contournement | utilisateur (§3) |
| Axe taille | Toutes les tailles de Chronos-3 et Toto 2.0 au minimum | utilisateur (§3) |
| Environnements | Figés : version du paquet, révision HF des poids, version PyTorch, écrites dans chaque fichier de résultat ; un environnement isolé par famille si conflit, avec fichiers de verrouillage ; Python 3.12 pour Moirai si 3.13 bloque | utilisateur (§3, §6, M9) |
| Licences | TimesFM-3 : poids sous licence non commerciale (recherche autorisée, ni redistribution ni production, `notes/tsfm-fiches-modeles-B.md`) ; poids jamais versionnés ; mention dans le rapport | dépôt + utilisateur |
| Datasets du noyau | OPSD (Konstanz), EXPESIGNO, Liander 2024 (**source à choisir par l'utilisateur au Gate 0**), ELECTER (confidentiel) | utilisateur (§4) |
| Datasets d'extension | 6 à 10 au total, diversité d'échelle et de géographie ; > ~1 jour de préparation → reporté et signalé | utilisateur (§4) |
| ELECTER | Jamais commité ni copié dans un dépôt, log, artefact ou rapport partageable ; chemin par variable d'environnement ; le chargeur échoue proprement si elle est absente ; résultats agrégés et anonymisés. **Le pipeline tourne sans ELECTER** (défaut accepté) | utilisateur (§4, réponse 3) |
| Données brutes | Hors dépôt ; seuls les scripts de téléchargement et de préparation y sont | utilisateur (§6) |
| Contamination | Tableau modèle × dataset : `vu` / `non vu` / `inconnu`, avec source ; datasets publiés après la sortie d'un modèle marqués comme tels ; contrôle temporel (M2) | utilisateur (§4), M2 |
| Socle | fev / GIFT-Eval / maison : recommandation en C0, choix de l'utilisateur au Gate 0 | utilisateur (§6) |
| Point de contrôle OPSD | Chronos-2 zero-shot, contexte 168 h, horizon 24 h, split 80/20 → NRMSE médian ≈ 75,6 %. **Contrôle indicatif** tant que le protocole d'origine n'est pas fourni | utilisateur (§1, réponse 2 non complétée → défaut M3) |
| Calcul | Local CPU (fumée, petites tailles) ; Jean Zay H100 via SLURM pour les runs complets ; reprise sur interruption | utilisateur (§1, §6) |
| Budget GPU | **Plafond 1 500 h H100 pour cette mission** (défaut, valeur à confirmer, H3) ; estimation détaillée soumise au Gate 1 | défaut accepté |
| Échéance | **Pas d'échéance dure** (défaut, à confirmer, H4) | défaut accepté |
| Ordre de coupe | (1) modèles optionnels, (2) niveau 2, (3) datasets d'extension | utilisateur (réponse 6) |
| Lien avec `tsfm-tiny-archi` | Programmes indépendants ; le harness pourra servir à son cycle C2 sur décision de l'utilisateur | utilisateur (réponse 8) |
| Gates | Gate 0 (fin C0), Gate 1 (fin C2), Gate 2 (fin C3) : arrêt et validation explicite de l'utilisateur ; aucun passage de phase sans accord | utilisateur (§7) |

### Hypothèses à valider (réponses laissées « à compléter » dans le 2e message)

| # | Point | Défaut appliqué | Conséquence si non levé |
|---|---|---|---|
| H1 | Protocole OPSD d'origine | **Levé** (cible du contrôle = `grid_import`, décision du 2026-12-16 ; benchmark principal : T-ctrl `grid_import` et T-cons en tâches séparées, fragilité du bootstrap sur 3 à 6 séries déclarée) : protocole reconstruit `refs/opsd_checkpoint_v0.md` déclaré (6 foyers résidentiels, horaire, 80/20 par foyer, origines 00:00 Europe/Berlin, NRMSE poolé par foyer / moyenne, médiane sur 6 foyers, `cross_learning=False`). Reste ouvert : **cible du contrôle `grid_import` (charge nette d'autoconsommation pour les foyers PV) ou consommation** — défaut `grid_import` | Contrôle indicatif (M3) ; l'écart à 75,6 % est présenté avec ses causes candidates (protocole §7) |
| H2 | Accès aux données | OPSD : dépôt privé `erwanc67/tsfm-energy-data` (lecture seule, intégrité SHA256SUMS vérifiée avant usage). EXPESIGNO : **utilisable seulement après l'accord du responsable des données (GAEL)** ; d'ici là, harness testé sur OPSD et sur des **données synthétiques au format EXPESIGNO** (format décrit dans `NOTES_expesigno.md`). ELECTER : pipeline sans (accepté). Copie sur Jean Zay : à confirmer avec l'accord GAEL | Volet EXPESIGNO de C2 et piste DR **en attente de l'accord GAEL** ; aucune donnée EXPESIGNO copiée dans un autre dépôt, un log ou un rapport partageable |
| H3 | Budget GPU alloué à la mission | 1 500 h H100 | L'estimation du Gate 1 est comparée à ce plafond |
| H4 | Échéance | Pas d'échéance dure | Aucun ordre de coupe déclenché par le calendrier |
| H5 | Définition du NRMSE (moyenne de la cible sur la fenêtre de test ; version étendue) | Défaut du §5 de la mission | À valider au Gate 0 (fiche « métriques » de C0) |
| H6 | Stockage des prévisions brutes Parquet (hors dépôt ; emplacement local et Jean Zay) | Hors dépôt, emplacement à fixer | Le livrable 4 et la définition du « terminé » en dépendent ; à trancher avant C1 (Q-G0-7) |
| H8 | Stockage d'EXPESIGNO sur GitHub couvert par l'accord GAEL ? | **Levé le 2026-12-18 : option [A].** Les responsables ont donné leur accord pour le stockage sur GitHub ; dépôt `tsfm-energy-data` conservé, privé. Les fichiers bruts restent **non lus jusqu'à la fin de la spec du squelette** (consigne de l'utilisateur) ; ensuite lisibles dans `tsfm-energy-data`, sans copie ailleurs, dans un log ou un rapport partageable. Contrôle SHA256SUMS déjà fait (20/20) | Plus de blocage du réel EXPESIGNO ; reste l'interdiction de toute copie hors du dépôt de données |
| H9 | Météo ECMWF : emplacement et conditions d'accès MARS (réponse laissée « à compléter ») ; météo observée | Évaluer au Gate 1 les stations horaires Météo-France (données ouvertes) et ERA5 (Copernicus) | Régime 2 EXPESIGNO non spécifiable avant le Gate 1 |
| H10 | Exclusion de foyers EXPESIGNO | Liste du working paper non publiée, **ne pas la reconstituer** : critère déclaré à l'avance (seuil de couverture), effectif obtenu rapporté à côté des 165 du papier (indice : 78 Contrôle, 87 Engagement) | Fixé dans la spec C2 |
| H7 | Horodatage d'émission des alertes DR | **Levé** : SMS à J−1 19:00–19:30 ; 27 alertes (21 orange 18:00–20:00, 6 vertes 12:00–15:00, jours ouvrés) ; seul le groupe Engagement les a reçues | Origine J 00:00 locale : covariable ex ante ; origine < J−1 19:30 : oracle |

## 5. Matrice de preuves

Niveaux : L littérature ; B benchmark de systèmes ; **B-intra** = comparaison à un seul facteur d'entrée, à poids fixés,
au sein d'un même système (accepté en M1) : elle autorise « fournir X à M change l'erreur de M de … », rien sur le
mécanisme interne ni sur d'autres modèles.

| # | Affirmation visée | Niveau exigé | Cycle | Statut | Preuve |
|---|---|---|---|---|---|
| E1 | « Le roster et les datasets retenus, leurs licences et leurs capacités sont ceux de `docs/phase0_inventory.md`. » | L (sources primaires) | C0 | à faire | — |
| E2 | « Le risque de contamination du couple (M, D) est `vu` / `non vu` / `inconnu` d'après la documentation du corpus de M. » | L | C0 (tableau), mis à jour en C4 | à faire | — |
| E3 | « Avec le protocole déclaré `opsd_checkpoint_v0`, Chronos-2 zero-shot sur OPSD (168 h → 24 h) obtient un NRMSE médian de X sur 6 foyers, à comparer, à titre indicatif, aux 75,6 % antérieurs. » | B | C2 | à faire | — |
| E4 | « Le modèle M obtient un skill de X [IC 95 %] relatif au seasonal naive journalier sur la tâche T. » | B | C4, C5 | à faire | — |
| E5 | « Sur la tâche T (ou le dataset D), M domine M' » au sens du critère du §4. Classement global : Friedman + Nemenyi sur datasets, puissance déclarée ; **en P1 (N = 2) : non applicable, résultats par dataset seulement**. | B | C5 | à faire | — |
| E6 [P2] | « Dans la famille F (Chronos-3, Toto 2.0), l'erreur passe de X à Y entre les tailles a et b, pour un coût d'inférence de … » (pas d'effet causal de la taille seule : tokens et calcul d'entraînement varient). | B (intra-famille) | C4, C5 | à faire | — |
| E7a | « Fournir à M les covariables calendaires change son erreur de X % [IC] sur T. » | B-intra | C4, C5 | à faire | — |
| E7b [P1 ; NWP conditionné à H9] | « Fournir à M la météo observée sur l'horizon (oracle, non disponible en opération) change son erreur de X % [IC] sur T ; fournir la NWP émise avant l'origine la change de Y % [IC]. » | B-intra | C4, C5 | à faire | — |
| E7c [P1, conditionné à H8] | « Pour les foyers du groupe Engagement, fournir à M les alertes DR émises avant l'origine (origine J 00:00 locale) change son erreur, sur les fenêtres DR de T, de X % [IC] (n événements). » Exploratoire si n est trop faible (compté en C0 sur 27 alertes). Conditionné à l'accord GAEL (H2). | B-intra | C4, C5 | à faire | — |
| E7c-placebo | Critère **principal** fixé à l'avance : l'effet de la covariable DR chez Engagement moins le même effet chez Contrôle, IC 95 % qui exclut 0. Critère **placebo** : équivalence de l'effet chez Contrôle à 0 dans une marge δ fixée au Gate 0 (IC 90 % inclus dans ±δ, TOST) ; « non concluant » si l'IC du placebo est plus large que l'effet observé chez Engagement. Formulation : « un effet placebo non nul indique que le gain lié à la covariable DR chez M n'est pas propre au groupe Engagement » ; affectation aléatoire Contrôle / Traité confirmée (working paper, section 1 ; analyse d'origine en différence de différences), donc la différence Engagement − Contrôle se lit comme l'effet de l'alerte sur l'apport de la covariable ; limite déclarée : échantillon non représentatif de la population. | B-intra | C4, C5 | à faire | — |
| E8 | « Fournir à M un contexte multivarié (groupe de séries) change son erreur de X % [IC] sur T. » | B-intra | C4, C5 | à faire | — |
| E9 | « Regroupés par famille d'architecture, les systèmes se classent ainsi … » (descriptif ; nombre de systèmes par famille donné ; aucun test entre familles ; aucune conclusion au niveau « famille »). | B | C5 | à faire | — |
| E10 | « Le classement probabiliste (CRPS/WQL) concorde / diverge du classement ponctuel » : tau de Kendall [IC bootstrap], critère fixé au Gate 0 ; calibration (couverture 80 % et 90 %). | B | C5 | à faire | — |
| E11 | « M est sur le front de Pareto erreur / coût pour … » | B | C5 | à faire | — |
| E12 [P2] | « Pour M sur D (public avant la date de coupure de M), la différence de skill (après − avant la coupure), nette de la même différence pour les baselines et les modèles “non vu” sur les mêmes origines (différence de différences), vaut X [IC 95 %]. Une valeur positive est compatible avec un risque de contamination ; une valeur nulle ne l'exclut pas. » Critère fixé à l'avance : IC qui exclut 0. Éligibilité **par segment** : la partie de D antérieure à la coupure de M était publique avant cette coupure, et les origines « après » proviennent de données publiées après (datasets publiés par versions ou en flux). Groupe de comparaison fixé au Gate 0 (défaut : seasonal naive et modèles « non vu » sur les mêmes origines) ; hypothèse de tendances parallèles déclarée ; écart date de coupure / date de sortie de M rapporté. Datasets publiés en une fois après la sortie de M exclus (ne peuvent pas avoir été vus). **Si aucun couple n'est éligible : E12 « non statuable », écrit tel quel.** | B | C4, C5 | à faire | — |

## 6. Cycles

| Cycle | Objectif (une décision) | Dépend de | Commandes | Budget | Critère de sortie | État |
|---|---|---|---|---|---|---|
| C0 | Phase 0 : roster, datasets (dont source Liander), tableau de contamination, socle, définitions de métriques → **Gate 0** | — | /research ×5, consolidation dans `docs/phase0_inventory.md` | ≈ 3 à 5 h d'agents, aucun calcul | Rapport complet ; chaque fait sourcé ou « à vérifier » ; questions du Gate 0 posées ; validation de l'utilisateur | à faire |
| C1 | Dépôt `tsfm-energy-bench` créé avec la configuration `.claude/` validée (annexe C) | C0 (Gate 0), annexe C validée | création par l'utilisateur, /spec, /pipeline | ≈ 1 h, aucun calcul | Dépôt créé par l'utilisateur ; config copiée et adaptée ; hook git testé ; tests du squelette verts | à faire |
| C2 | [P1] Phase 1, tracer bullet : harness de bout en bout validé (ou écart OPSD expliqué) → **Gate 1** | C1 ; accord GAEL pour EXPESIGNO réel | /spec, /pipeline, /analyse | CPU local ; Chronos-2 et un decoder-only sur OPSD et sur EXPESIGNO synthétique (réel après accord GAEL), 1 tâche ; < 10 min par run sinon accord | Tests verts ; toutes les métriques et les tests statistiques produits ; une figure ; E3 rapporté ; budget GPU de C3–C4 estimé | à faire |
| C3 | [P1] Phase 2a : tous les adaptateurs du noyau P1 (modèles et datasets validés) passent la mini-tâche → **Gate 2** | C2 (Gate 1) | /spec par famille ou lot, /pipeline | CPU local + quelques heures GPU de test (< 2 % du plafond) | Chaque adaptateur passe le test de cohérence sur la mini-tâche ou a une raison d'absence écrite ; scripts SLURM générés et testés sur un job court | à faire |
| C4 | [P1] Phase 2b : campagne Jean Zay (relecture `reviewer-programme` avant lancement) (niveau 1 puis niveau 2 selon le budget) | C3 (Gate 2), accord sur le budget | /spec (config de campagne), /pipeline (exécution) | ≤ plafond GPU (H3), estimation validée au Gate 1 et revue au Gate 2 | Toutes les cellules du niveau 1 présentes ou documentées ; prévisions brutes et métriques en Parquet avec métadonnées | à faire |
| C5 | [P1] Phase 3 : analyse et rapport | C4 | /analyse, /spec (script de figures), /pipeline | CPU (recalcul des métriques) | `docs/benchmark_report.md` ; figures regénérées par un script unique ; E4 à E12 statués ; définition du « terminé » (mission §8) remplie | à faire |
| C6 | **[P2, planifié, non engagé]** Extension : Liander, FeederBW, extensions, modèles de diversité, axe de taille, E12 → gate d'ouverture | C5 (résultats P1) et décision de l'utilisateur | /research complémentaires si besoin, /spec, /pipeline, /analyse | à estimer après le Gate 1 ; plafond de 1 500 h H100 partagé avec P1 | Défini à l'ouverture : mise à jour du plan (v4), relecture `reviewer-programme`, validation de l'utilisateur | non lancé |

### C0 — Phase 0 : inventaire et faisabilité (aucun code de benchmark)
- Décisions attendues au **Gate 0** (par l'utilisateur) :
  1. roster final (noyau, diversité, optionnels), avec retraits motivés et environnement isolé par famille ;
  2. sélection de 6 à 10 datasets, dont **la source Liander 2024** (choix entre les candidats présentés, sans
     préselection) ; datasets reportés (> 1 jour de préparation) ;
  3. socle : fev / GIFT-Eval / maison ;
  4. définition du NRMSE (H5) et des métriques probabilistes (CRPS par échantillons ou WQL sur quantiles communs) ;
  5. modèle decoder-only du tracer bullet (C2) ;
  6. date de coupure à retenir par modèle pour le contrôle temporel (M2) et datasets qui le permettent ;
  7. levée de H1 à H7 si possible ;
  8. métriques de base du skill pivot (ponctuel et probabiliste) et naïf probabiliste de référence (Q-G0-1) ;
  9. tâches clés du DM-HLN et famille de Holm (Q-G0-2) ; critère de concordance de E10 ;
  10. période de test et blocs saisonniers de chaque dataset ; N de l'agrégat du niveau 1 ; nombre d'alertes DR dans la période de test et **n minimal** pour que E7c ne soit pas exploratoire ; marge δ du placebo ; groupe de comparaison de E12 ;
  11. nombre d'échantillons par modèle génératif ;
  12. validation de l'annexe C et stockage des prévisions (H6), prérequis de C1.
- Inputs pré-rédigés (la note `notes/tsfm-fiches-modeles-B.md` du 2026-12-15 est réutilisée et mise à jour, pas refaite) :
  - `/research Fiches des TSFM candidats au benchmark zero-shot énergie locale, à partir des sources primaires (dépôt GitHub, model card et API Hugging Face, PyPI, papier) : Chronos-1 (T5, toutes tailles), Chronos-Bolt, Chronos-2, Chronos-3 (5 tailles) ; TimesFM 1.0, 2.0, 2.5, 3 ; Toto 1.0, Toto 2.0 (4m, 22m, 313m, 1B, 2.5B) ; Moirai 1.1 et 2.0 ; TiRex et TiRex-2 ; Sundial ; TabPFN-TS ; Kairos ; TinyTimeMixer (r2, r2.1, r3) ; optionnels MOMENT, Lag-Llama, FlowState, TS-ICL (EDF R&D), Timestral (Mistral) — pour ces deux derniers, dire seulement si des poids sont publiquement accessibles, sans chercher de contournement. Pour chacun : architecture (encoder-only, decoder-only, enc-dec, xLSTM, MLP-Mixer, SSM, génératif…), tailles et paramètres, contexte maximal, horizon en une passe, covariables passées / futures connues, multivarié ou mode groupé et manière de l'appeler, sortie (quantiles : lesquels ; échantillons), licence des poids et du code, version exacte et révision HF, paquet, versions Python et PyTorch requises, conflits de dépendances prévisibles (environnement isolé nécessaire ?), date de publication des poids, corpus de pré-entraînement documenté et date de coupure des données. Réutiliser et mettre à jour notes/tsfm-fiches-modeles-B.md. Marquer « à vérifier » tout ce qui n'est pas confirmé par une source primaire.`
  - `/research Fiches des datasets candidats de consommation et de production électrique à l'échelle locale : OPSD Household data (Konstanz : foyers, colonnes, résolutions, compteurs cumulatifs, PV), Liander 2024 (recenser TOUS les jeux Liander/Alliander candidats, dont le jeu benchmark sur Hugging Face utilisé par OpenSTEF avec charges de départs, météo et prix, et Liander STORM ; ne pas en choisir un), FeederBW (Netze BW), Fluvius, GoiEner, Low Carbon London, SGSC, jeux réels de BuildingsBench (BDG-2…), Ausgrid Solar Home, et d'autres jeux ouverts pertinents à identifier. Pour chacun : source et URL, licence, éditeur et date de publication, échelle (foyer, bâtiment, départ, poste), résolution, période, nombre de séries, couverture et taux de manquants connu, présence PV / VE / PAC, covariables (météo observée, NWP, prix, calendrier), métadonnées, possibilité d'agrégats, longueur suffisante pour train + val + holdout saisonnier (≈ 2 ans), effort de préparation estimé (≤ ou > 1 jour), présence connue dans des corpus de pré-entraînement. EXPESIGNO et ELECTER : fiche à partir des seules informations données par l'utilisateur, sans accès aux données.`
  - `/research Contamination : documentation des corpus de pré-entraînement de chaque modèle candidat (LOTSA, corpus Chronos et Chronos-2/3, corpus TimesFM, corpus Toto, BuildingsBench, GIFT-Eval pretrain, Monash, etc.) et croisement avec chaque dataset candidat, directement ou via une source qui le contient (ex. un jeu agrégé qui inclut London Smart Meters ou BDG-2). Produire le tableau modèle × dataset vu / non vu / inconnu avec la source de chaque case, la date de coupure des données de chaque modèle, et marquer les datasets publiés après la sortie du modèle. Signaler les datasets dont la période chevauche la date de coupure d'un modèle (contrôle temporel avant / après).`
  - `/research Socle d'évaluation : fev (AutoGluon), code de GIFT-Eval, wrappers officiels de chaque modèle, utilsforecast / statsforecast pour les métriques et les baselines. Pour chacun : ce qu'il couvre (définition des tâches, rolling origin, covariables passées / futures, multivarié, métriques ponctuelles et probabilistes, agrégation par moyenne géométrique des erreurs relatives, stockage des prévisions brutes), licence, maintenance, dépendances, compatibilité avec des environnements isolés par famille et avec SLURM, possibilité de recalculer les métriques sans relancer les modèles, de brancher plus tard un bras adapté (PEFT). Compromis fev / GIFT-Eval / maison. Implémentations disponibles et vérifiées pour : CRPS par quantiles ou échantillons, DM avec correction HLN, Holm, Friedman + Nemenyi et diagrammes de différence critique, bootstrap hiérarchique.`
  - `/research Littérature : benchmarks publiés de TSFM zero-shot sur la consommation électrique locale (foyer, bâtiment, départ, poste) — protocoles (contexte, horizon, origines, holdout saisonnier), métriques et normalisations (NRMSE par moyenne ou étendue, MASE, skill relatif au seasonal naive), résultats chiffrés, traitement de la contamination, effets des covariables et du mode multivarié mesurés à poids fixés. Objectif : positionner le papier, éviter de refaire un résultat publié, et fixer une définition de NRMSE comparable à la littérature.`
- Critère de sortie : `docs/phase0_inventory.md` contient les fiches modèles et datasets, le tableau de contamination,
  la recommandation de socle, le tableau des réglages d'inférence par modèle, la liste numérotée des questions (dont la
  source Liander avec tous les candidats) et des hypothèses H1 à H7 ; chaque fait est sourcé ou marqué « à vérifier » ; l'utilisateur valide au Gate 0.
- Résultat :
  - [x] /research 1/5 (fiches modèles : 3 sous-agents doc-libs) et 2/5 (fiches datasets : litterature), lancés le
    2026-12-16, interrompus par la limite d'usage de l'API (HTTP 429), repris après sa levée (20 h UTC), terminés →
    `notes/tsfm-zs-fiches-modeles.md`, `notes/tsfm-zs-datasets.md`.
  - [x] /research 4/5 (socle) et 5/5 (littérature) : terminés → `notes/tsfm-zs-socle.md`, `notes/tsfm-zs-litterature.md`.
  - [x] /research 3/5 (contamination) : terminé → `notes/tsfm-zs-contamination.md` (OPSD non vu via LOTSA/GEP ;
    seul couple E12 sur coupure publiée : Chronos-3 × FeederBW).
  - [x] `docs/phase0_inventory.md` consolidé (2026-12-16) : 16 questions numérotées, H1–H10. **En attente du Gate 0.**

### Gate 0 — décisions de l'utilisateur (2026-12-17)
Détail des questions : `docs/phase0_inventory.md` §8.
1. Liander : **candidat A** (Liander 2024 / benchmark OpenSTEF, 55 cibles, 15 min, 2024). La lettre était laissée en blanc
   dans la réponse ; lue comme A d'après la description qui l'accompagne. Protocole dérogatoire à un an accepté : rolling
   origin sur 2024, **pas de holdout saisonnier pour les baselines entraînées** (M4, Q-G0-4).
2. Roster : proposition du §2.2, avec TS-ICL (non commerciale) et Timestral (Modified MIT) en optionnels.
3. Extensions : proposition du §3.2, **FeederBW obligatoire** (seul couple solide pour E12 : Chronos-3 × FeederBW, saison contre saison).
4. Socle hybride accepté ; les nouvelles dépendances sont listées dans C1.
5. Decoder-only du tracer bullet : **TimesFM 2.5**.
6. Tableau des réglages du §6 accepté. Règles générales : prévision indépendante du batch (`cross_learning=False`) ;
   **`clip_nonnegative=False` partout** ; réglages écrits dans les métadonnées.
7. NRMSE : défaut du plan (RMSE / moyenne de la cible), pour le point de contrôle uniquement ; le pivot est le skill sur MAE (H5 levé).
8. Persistance Ensemble BuildingsBench : **ajoutée aux baselines obligatoires**.
9. Groupe contaminé connu : **LCL + Electricity UCI**.
10. Périodes de test et taille des agrégats : défauts acceptés (spec C2).
11. Modèles génératifs : même nombre d'échantillons pour tous, **au moins 100** ; quantiles calculés à partir des échantillons.
12. DR : alertes orange (21) = analyse principale ; vertes (6) = exploratoire seulement. δ du placebo fixé **avant toute
    lecture des données**, à la moitié de l'effet estimé dans le working paper. **Valeur chiffrée non encore établie** :
    l'effet estimé n'est ni dans `NOTES_expesigno.md` ni dans le plan, et je n'ai pas le working paper → demandé à l'utilisateur.
    **Relevé du 2026-12-17** (`expesigno/docs/expesigno-working-paper.pdf`, documentation lue avec l'accord de l'utilisateur ;
    aucun fichier brut lu). Estimateur : différence de différences, effets fixes foyer et temps, erreurs groupées par foyer.
    Table 4 (p. 14 du PDF), variable log(kWh) : Treated × Orange = **−0,2140** (30 min, p < 0,05, erreur 0,0841) et −0,1720
    (total 18 h–20 h, p < 0,10) ; Treated × Green = +0,1710 (30 min, p < 0,10) et +0,1800. Table 5 (p. 15) : vague 1 orange
    −0,2360, vague 3 orange −0,1970. Résumé du papier : « −21 % » et « +17 % » (coefficients log lus comme des pourcentages ;
    exp(−0,214) − 1 ≈ −19,3 %). **Non fixé** : l'effet est un effet sur la consommation en log-points, alors que l'effet de
    E7c est un effet sur le skill de prévision ; l'échelle de δ et le coefficient retenu sont à trancher par l'utilisateur.

    **Décision du 2026-12-17 : δ retenu (procédure, valeur à calculer)**
    - Coefficient : Table 4, 30 min, orange, **−0,2140**, soit **−19,3 %** (exp(−0,214) − 1), pas le « −21 % » du résumé.
      Sensibilités : total sur la plage (−0,172) ; par vague (−0,236 ; −0,197). Alertes vertes (+0,171) : **exploratoires
      seulement**.
    - Échelle : δ en **points de skill**, non en log-points. Procédure fixée avant toute lecture de données réelles :
      1. série synthétique (bruit et saisonnalité du jeu synthétique du tracer bullet), effet −19,3 % injecté sur
         18 h–20 h les jours d'alerte orange ;
      2. gain de skill d'un prévisionniste qui connaît l'effet contre un qui l'ignore = **plafond atteignable** ;
      3. **δ = moitié du plafond**, écrit dans ce plan **avant l'accès aux fichiers bruts**.
    - E7c rapporte le skill sur la fenêtre **18 h–20 h** et sur la **journée entière**, avec **un δ pour chacun**.
    - Limite déclarée : le coefficient vient du working paper, c'est-à-dire des **mêmes foyers que ceux prévus** pour le
      benchmark (165 foyers, jeu EXPESIGNO). δ n'est donc pas indépendant des données évaluées ; il est fixé sur une
      simulation, pas sur leurs séries.
    - **Fenêtre verte : deux sources, vérifiées le 2026-12-18.** (i) **12 h–15 h** : texte du SMS (working paper §3.1, p. 5–6),
      document de conception (`expesigno-design-full-english.pdf`), diapositives du terrain et tableaux d'engagements ;
      l'analyse « 12 am to 15 pm » du §4.1.1 (p. 11) ; le profilage du fichier des alertes (`NOTES_expesigno.md`, sans relecture
      du fichier brut à ce stade) donne la même fenêtre. (ii) **12 h–17 h** : seulement les en-têtes de colonnes des Tables 3
      et 4 (« 12 am to 5 pm ») ; le texte du même papier dit 15 h : incohérence interne du papier, non expliquée. **Usage retenu :**
      la fenêtre **annoncée, 12 h–15 h**, définit la covariable DR et les fenêtres d'évaluation ; **12 h–17 h** n'est qu'une
      étiquette de la régression du papier (effet vert +0,171, exploratoire) et ne sert à aucune évaluation. Orange : 18 h–20 h
      partout, sans écart.
    - Hypothèses de bruit de la simulation : **à écrire ici**, avec le jeu synthétique du tracer bullet, avant tout calcul de
      δ. Elles ne sont pas fixées aujourd'hui (le jeu synthétique n'existe pas encore : spec C2) ; aucune valeur
      n'est supposée en attendant. Le plafond dépend directement de ces choix.
    - Statut : **δ non calculé** (en attente de la spec C2 et de la simulation).

    **Pré-enregistrement du 2026-12-18 (avant tout calcul de δ).**
    - **Scénario de référence : bruit ×1** (valeurs provisoires ci-dessous). δ est calculé aussi pour **×0,5** et **×2**,
      rapportés comme sensibilités ; le δ retenu pour E7c est celui de ×1. Aucun autre scénario ne sera ajouté ni
      choisi après avoir vu les résultats.
    - « Bruit ×k » multiplie les trois écarts-types de bruit (niveau foyer, AR(1), bruit blanc) par k ; le coefficient AR φ, le facteur week-end et
      l'amplitude de la saison ne changent pas.
    - **Valeurs provisoires « à valider »** : σ niveau foyer = 0,5 ; AR(1) φ = 0,6 et σ = 0,25 ; bruit blanc σ = 0,15 ;
      week-end ×1,1 ; saison 20 %. Lecture retenue pour σ de l'AR(1) : écart-type **stationnaire** de la composante
      (l'innovation vaut σ·√(1−φ²)) : hypothèse à valider.
    - **Ancrage dans le working paper** (Table 2, p. 11 du PDF ; consommation mensuelle de septembre 2019) : moyenne 255,16
      (Contrôle) et 247,65 (Traités) kWh, écart-type 240,40 et 211,10 entre foyers. Cela donne un niveau moyen d'environ 350 W
      (≈ 250 kWh / 720 h) et un coefficient de variation de 0,94 et 0,85 entre foyers, soit un σ de loi lognormale de **0,80
      et 0,74** (σ = √ln(1 + CV²)). Le σ niveau foyer provisoire de 0,5 est donc **inférieur** à l'ancrage ; le scénario
      ×2 (σ = 1,0) encadre cette valeur, ×1 ne l'atteint pas. Ces écarts-types portent sur un mois, chauffage compris, pas
      sur une charge de 30 min. **Aucun autre paramètre de bruit (AR, bruit blanc, week-end, saison) n'a de statistique
      descriptive dans le papier** : ils restent provisoires, non ancrés.
    - Le niveau moyen du jeu synthétique est fixé à 347 W (= 250 kWh / 720 h, ancrage ci-dessus).
13. Prévisions brutes hors dépôt (`$WORK` / `DATA_ROOT`) : défaut accepté (H6 levé).
14. EXPESIGNO : **[A] / [B] non choisi** (réponse laissée telle quelle) → H8 reste ouvert, fichiers bruts toujours non lus.
15. ECMWF : « [emplacement, conditions d'accès MARS] » laissé en blanc → H9 reste ouvert (requis au Gate 1).
16. ELECTER : hors mission pour l'instant, le pipeline tourne sans.

### C1 — Création du dépôt `tsfm-energy-bench`
- Décision attendue : dépôt prêt à recevoir les specs (configuration `.claude/` adaptée, squelette du paquet).
- Inputs pré-rédigés :
  - Création du dépôt **par l'utilisateur** (formulaire proposé par l'agent), privé par défaut, puis attaché à la session.
  - Copie et adaptation de la configuration selon l'annexe C **validée**.
  - `/spec` squelette :
    - paquet Python, gestion d'environnements par famille (uv + fichiers de verrouillage), Python 3.13 par défaut, 3.12 pour les familles qui l'exigent ;
    - schéma canonique des données (identifiant de série, UTC + fuseau local, cible, unité, résolution, niveau d'agrégation, covariables passées / futures connues, masque de manquants, métadonnées) — seulement les types et la validation ;
    - interface d'adaptateur de modèle (contexte + covariables + horizon + quantiles → quantiles et/ou échantillons) et registre des capacités — seulement l'interface ;
    - `.gitignore` : données, poids, prévisions brutes, résultats volumineux ;
    - tests du hook git.
- Critère de sortie : hook git testé (mêmes 13 commandes que dans `toyforecast`), tests verts, PR ouverte vers `main`.
- Résultat :
  - [x] Dépôt `erwanc67/tsfm-energy-bench` créé par l'utilisateur (privé), attaché et cloné (2026-12-17).
  - [x] Configuration `.claude/` copiée et adaptée (annexe C) : PR [erwanc67/tsfm-energy-bench#1](https://github.com/erwanc67/tsfm-energy-bench/pull/1). Le push direct sur `main` demandé d'abord a été refusé par `guard_git.py` ; l'utilisateur a choisi branche + PR.
  - [x] `/spec` du squelette rédigée (2026-12-18) : `specs/squelette.md`, statut **brouillon**, PR [erwanc67/tsfm-energy-bench#2](https://github.com/erwanc67/tsfm-energy-bench/pull/2). 6 tâches ; 8 hypothèses à valider (H-S1 à H-S8). Pas de `/pipeline` avant validation.
  - [ ] Critère de sortie (hook testé, tests verts) : non atteint.

### C2 — Phase 1 : tracer bullet
- Décision attendue : le harness est validé de bout en bout, ou l'écart au point de contrôle est expliqué → Gate 1.
- Inputs pré-rédigés :
  - `/spec` :
    - 2 modèles (Chronos-2 et le decoder-only choisi au Gate 0) × 2 datasets (OPSD ; EXPESIGNO **synthétique au format
      EXPESIGNO** tant que l'accord GAEL n'est pas obtenu, réel ensuite) × 1 tâche (24 h, contexte 168 h, univarié, séries
      individuelles) ;
    - données lues depuis `tsfm-energy-data` après vérification SHA256SUMS ; aucune donnée EXPESIGNO dans un dépôt, un log,
      une figure ou un rapport partageable ;
    - adaptateur EXPESIGNO : heure locale sans fuseau (convention fin d'intervalle à vérifier), jours de changement d'heure
      à 46 et 48 pas, sentinelle 2^21 − 1 → NaN, colonne vide, trous de l'index, 8 foyers exclus par le working paper
      (liste non publiée : critère d'exclusion par seuil de couverture déclaré à l'avance, effectif rapporté à côté des 165,
      H10) : règles explicites et testées, sur les données synthétiques qui reproduisent ces cas ;
    - adaptateurs de données OPSD et EXPESIGNO conformes au schéma canonique, avec règles documentées et testées pour trous, changements d'heure, doublons, valeurs négatives, aberrations ; aucune imputation silencieuse ; taux de manquants par série ;
    - baselines seasonal naive journalier et hebdomadaire au minimum ;
    - toutes les métriques du §4 et les statistiques (bootstrap hiérarchique, DM-HLN + Holm, Friedman/Nemenyi même si N est trop petit, signalé) ;
    - stockage Parquet une ligne par (modèle, tâche, série, origine) avec versions ; recalcul des métriques sans relancer les modèles ;
    - protocole OPSD = `refs/opsd_checkpoint_v0.md` (cible `grid_import` sauf décision contraire ; T-cons en tâche distincte ;
      sensibilités §6 du protocole ; dernière version 2.x de `chronos-forecasting` en sensibilité si possible) ; écart à
      75,6 % présenté avec ses causes candidates ;
    - une figure ; test d'intégration sur une mini-tâche ;
    - réglages d'inférence de Chronos-2 et du decoder-only figés et écrits dans les métadonnées (dont `cross_learning=False`) ;
    - mesure de latence et mémoire par modèle, et coût CPU des baselines entraînées, base des estimations.
  - `/analyse` : résultats, écart OPSD, estimation du budget GPU de C3–C4 (par modèle, taille, tâche, graine) présentée
    comme un **ordre de grandeur** (extrapolée de mesures CPU), révisée au Gate 2 sur un job GPU réel ; coût CPU des
    baselines entraînées (AutoARIMA, PatchTST, LightGBM × 9 quantiles).
- Critère de sortie : tests verts ; métriques et tests statistiques produits ; E3 rapporté (chiffré ou indicatif) ; budget
  GPU estimé et soumis. L'écart de E3 à 75,6 % est présenté au Gate 1 avec ses causes candidates, sans critère d'arrêt (M3, H1).
- Résultat :

### C3 — Phase 2a : tous les adaptateurs sur la mini-tâche
- Décision attendue : liste définitive des modèles et datasets qui entrent dans la campagne → Gate 2.
- Inputs pré-rédigés :
  - lots, chacun avec un point d'étape présenté à l'utilisateur : (a) modèles du noyau P1 ; (b) diversité et optionnels
    **[reporté en C6]** ; (c) datasets (OPSD et EXPESIGNO) ; (d) covariables, agrégats et SLURM ;
  - `/spec` par lot (un environnement isolé par famille si conflit) ;
  - régimes de covariables, tailles, balayage de contexte, agrégations : implémentés et testés sur la mini-tâche ;
  - test de cohérence par modèle : sortie de forme correcte, quantiles ordonnés, pas de fuite (test qui perturbe les données postérieures à l'origine et vérifie que la prévision ne change pas), **invariance de la prévision univariée à la composition du batch**, skill fini et plausible ; tableau des réglages d'inférence appliqué ;
  - génération des scripts SLURM à partir des configs, reprise sur interruption (cache des prévisions) ; **job court
    lancé par l'utilisateur sur Jean Zay** (le conteneur n'y a pas accès, `sbatch` est interdit à l'agent), logs rapportés.
- Critère de sortie : chaque adaptateur passe ou a une raison d'absence écrite ; budget GPU révisé sur le job réel ;
  **sous-ensemble du niveau 2 figé au Gate 2**, avant tout lancement de C4.
- Résultat :

### C4 — Phase 2b : campagne Jean Zay
- Décision attendue : jeu complet de prévisions brutes pour le niveau 1, puis le niveau 2 dans la limite du budget.
- Inputs pré-rédigés : `/spec` de campagne (matrice de tâches niveau 1 et niveau 2 telle que figée au Gate 2, graines,
  ordre de lancement selon l'ordre de coupe) ; `/pipeline` d'exécution ; contrôle du budget consommé à chaque lot.
- Critère de sortie : cellules du niveau 1 complètes ou documentées ; consommation GPU ≤ plafond ; aucune modification
  du protocole en cours de campagne sans révision du plan.
- Résultat :

### C5 — Phase 3 : analyse et rapport
- Décision attendue : statut de chaque affirmation E4 à E12.
- Inputs pré-rédigés : `/analyse` ; `/spec` du script unique de figures et de tableaux ; rapport avec résultats par
  dataset systématiques, puissance du Friedman global déclarée, tableau de contamination, licences (TimesFM-3), limites et
  menaces sur la validité.
- Critère de sortie : définition du « terminé » de la mission (§8) remplie ; liste des hypothèses vide ou acceptée.
- Résultat :

### C6 — [P2] Extension (planifiée, non engagée)
- Lancement : **seulement après les résultats de P1** (C5) et sur décision de l'utilisateur ; ce plan ne contient aucun engagement
  de calcul ni de budget pour C6.
- Périmètre prévu : datasets (Liander 2024 candidat A avec protocole à un an et sans holdout saisonnier pour les baselines
  entraînées ; FeederBW obligatoire ; extensions retenues au Gate 0) ; modèles de diversité et optionnels (TS-ICL, Timestral) ;
  axe de taille (Q2a, E6) ; contrôle avant / après E12 (Chronos-3 × FeederBW, saison contre saison ; couples conditionnels sur la
  borne de GiftEvalPretrain) avec le groupe contaminé LCL + Electricity UCI ; classement global Friedman + Nemenyi.
- Entrées disponibles : `docs/phase0_inventory.md` et les notes `notes/tsfm-zs-*.md` (fiches, réglages, contamination).
- Avant lancement : décisions de l'utilisateur (gate d'ouverture), mise à jour du plan (v4) avec relecture
  `reviewer-programme`, budget estimé sur les mesures réelles de P1.
- Résultat :

## 7. Budget et risques
- **Budget total estimé** : C0 ≈ 3 à 5 h d'agents, sans calcul ; C1 ≈ 1 h ; C2 CPU local (minutes par run) ; C3 CPU +
  < 30 h GPU de test ; C4 ≤ plafond (H3 : 1 500 h H100 par défaut), estimé au Gate 1 et révisé au Gate 2 ; C5 CPU.
- **Risques** :
  - R1 — Accord GAEL non obtenu (H2) : le tracer bullet se fait sur OPSD et sur EXPESIGNO synthétique ; le volet DR
    (E7c, E7c-placebo) est suspendu ; Gate 1 présenté comme partiel pour EXPESIGNO.
  - R2 — Script OPSD d'origine introuvable (H1) : protocole reconstruit, pas de critère d'acceptation chiffré ; le risque d'un harness « faux mais vert »
    est réduit par les tests à valeurs connues sur les métriques et les tests de fuite.
  - R3 — Conflits de dépendances (uni2ts, Toto 2.0 ≥ 3.12, granite-tsfm) : un environnement par famille ; un modèle non
    installable en moins d'une demi-journée est reporté et signalé.
  - R4 — Les grandes tailles (Toto 2.0 1B et 2.5B, Chronos-3 le plus grand) dépassent le budget : aucune coupe des
    tailles n'est prévue dans l'ordre de coupe validé ; si le cas se présente, décision de l'utilisateur au Gate 1 ou 2
    (Q-G0-6).
  - R5 — Faible puissance statistique du classement global (6 à 10 blocs) : déclarée ; les conclusions s'appuient sur les
    résultats par dataset (M5).
  - R6 — Contamination non documentée (cases « inconnu » nombreuses) : rapportée telle quelle ; E12 limité aux datasets
    publics avant la date de coupure et dont la période la chevauche ; dérive temporelle (COVID 2020, parc PV) contrôlée
    par la différence de différences.
  - R9 — Puissance du volet DR (27 alertes sur 2019–2021, une partie seulement en test) : compté en C0 ; E7c
    exploratoire si trop faible.
  - R7 — Évolution des modèles pendant le programme (nouvelles versions) : versions figées au Gate 0 ; tout ajout passe
    par une révision du plan.
  - R8 — Licence TimesFM-3 : poids jamais versionnés ni redistribués, cache hors dépôt.

## 8. Relecture du plan
- reviewer-programme, tour 1 : score 7/100 (0 bloquant, 6 majeurs, 11 mineurs), verdict À REVOIR. Traitement en v1 :
  réglages d'inférence et test d'invariance (C2, C3, §4) ; oracle météo déclaré, DR conditionné à l'émission avant
  l'origine (§4, E7a–c, H7) ; E12 en différence de différences avec critère préfixé ; équité des instants (§4) ;
  bootstrap par blocs pour les agrégats ; graines ; budget GPU en ordre de grandeur et job court lancé par
  l'utilisateur ; C3 en quatre lots ; règle TTM ; E9 et E10 ; puissance DR ; coût CPU des baselines ; niveau 2 figé au
  Gate 2 ; R4 retiré du plan et soumis à l'utilisateur ; H6, H7 et décisions 8 à 12 du Gate 0 ajoutées. Points
  restants : questions Q-G0-1 à Q-G0-8 (§8 bis). Tour 2 lancé.
- reviewer-programme, tour 2 (vérification ciblée des 6 majeurs, v2) : score 47/100, verdict À REVOIR. Majeurs 1, 2,
  3, 4, 6 corrigés ; 5 (E12) partiellement ; nouveau majeur : critère du placebo DR qui passait de lui-même à faible
  puissance. Traitement en v2.1 : E12 éligibilité par segment, groupe de comparaison, tendances parallèles, « non
  statuable » ; placebo en critère principal Engagement − Contrôle + équivalence δ ; « domine » réservé aux tâches clés ;
  classement global sur blocs complets ; arrêt OPSD retiré de C2 ; NWP premières heures ; `make_positive` ; 27 alertes ;
  n minimal et δ au Gate 0. Maximum de 2 tours atteint : les questions restantes vont à l'utilisateur.

## 8 bis. Questions ouvertes issues de la relecture (défauts proposés)
- **Décision du 2026-12-16 : défauts de Q-G0-1 à Q-G0-8 acceptés** ; δ du placebo, n minimal d'alertes et groupe de
  comparaison de E12 tranchés au Gate 0.
- Q-G0-1 : skill pivot ponctuel sur la **MAE** ; skill probabiliste sur le **CRPS/WQL** relatif à un naïf probabiliste =
  seasonal naive journalier + quantiles empiriques de ses résidus sur la période de val. Seuil « ≥ 2 points » appliqué
  au skill MAE.
- Q-G0-2 : tâches clés = 24 h, séries individuelles, univarié, une par dataset ; famille de Holm = toutes les paires
  d'une tâche.
- Q-G0-3 : météo observée conservée comme oracle déclaré, exclue des affirmations « domine » et Pareto.
- Q-G0-4 : datasets d'un an : baselines entraînées absentes des cellules holdout saisonnier (cellules documentées).
- Q-G0-5 : **répondue** (3e message) : alertes émises à J−1 19:00–19:30 ; groupe Contrôle en placebo (E7c-placebo).
- Q-G0-6 : en cas de dépassement de budget, couper des tailles intermédiaires (garder au moins 3 tailles par famille)
  ou toujours garder toutes les tailles ? Défaut : toutes les tailles, ordre de coupe inchangé.
- Q-G0-7 : stockage des prévisions brutes (H6) : défaut = hors dépôt, `$WORK` sur Jean Zay et `DATA_ROOT` local, seuls
  les résumés de métriques et manifestes versionnés.
- Q-G0-8 : ajouter la définition de B-intra à `methodo.md` dans `tsfm-energy-bench` (défaut : oui, en ajout, sans
  modifier les règles existantes).

## 9. Révisions
| Version | Date | Changement | Raison | Validé par l'utilisateur |
|---|---|---|---|---|
| v0 | 2026-12-15 | Brouillon initial | — | non |
| v1 | 2026-12-15 | Corrections issues de la relecture tour 1 (voir §8) ; questions Q-G0-1 à Q-G0-8 | Relecture | non |
| v2 | 2026-12-16 | H1 (protocole OPSD reconstruit déclaré), H2 (dépôt `tsfm-energy-data`, accord GAEL, EXPESIGNO synthétique), H7 levé (chronologie des alertes, origine J 00:00), placebo groupe Contrôle (E7c-placebo), alignement NWP ECMWF ; annexe D | Compléments de l'utilisateur | non |
| v2.1 | 2026-12-16 | Corrections de la vérification ciblée tour 2 (voir §8) | Relecture | **oui** (2026-12-16), annexe C comprise ; réponses : cible OPSD, affectation aléatoire, exclusions par critère déclaré (H10), météo observée à évaluer au Gate 1 (H9), Q-G0-1 à Q-G0-8 défauts acceptés ; H8 non tranché |
| v2.2 | 2026-12-17 | Décisions du Gate 0 (voir « Gate 0 — décisions ») ; H5, H6 levés ; H8, H9 ouverts ; δ du placebo : procédure fixée (plafond simulé, moitié), valeur à calculer | Gate 0 | **oui** (2026-12-17) |
| v3 | 2026-12-17 | Recadrage en deux périmètres (§0) : P1 engagé (C0 à C5), P2 planifié non engagé (C6) ; relecture `reviewer-programme` limitée à avant le Gate 2 et avant C4 ; H11 | Demande de l'utilisateur, méthodologie inchangée | **à valider** |

## Annexe A — Demande d'origine (recopiée telle quelle)

> # Mission : benchmark zero-shot des modèles de fondation pour la prévision énergétique locale
>
> Tu es chef de projet sur le dépôt `toyforecast`. Ce document décrit une mission complète. Lis-le en entier, puis commence par la **Phase 0**. Tu t'arrêtes à chaque **gate** pour me soumettre ton livrable : tu ne passes à la phase suivante qu'après mon accord explicite.
>
> Règle de conduite qui prime sur tout le reste : **quand une information te manque ou qu'un choix n'est pas tranché ici, tu me poses la question en conversation.** Une hypothèse silencieuse, même signalée dans un commentaire de code, est un défaut du livrable. Quand tu dois avancer malgré tout, tu prends le défaut indiqué dans ce document et tu le listes dans la section « Hypothèses à valider » de ton rapport de phase.
>
> ## 1. Contexte
>
> - Thèse « Flexibility-Aware Short-Term Local Energy Forecasting » (Centre PERSEE, Mines Paris – PSL ; projet Fine4Cast avec RTE ; projet AI.Grids).
> - Échelle visée : **locale** — foyer, bâtiment, départ BT/HTA, poste, petit agrégat. Pas la charge nationale.
> - Pas de temps : 15 min, 30 min ou 1 h. Horizons : de l'intrajournalier à une semaine, avec le **J+1 (24 h)** comme horizon de référence.
> - Résultats antérieurs à reproduire comme point de contrôle : sur OPSD (Konstanz), Chronos-2 zero-shot avec contexte 168 h, horizon 24 h, split 80/20 → NRMSE médian ≈ 75,6 %. Contexte optimal observé : 168 h. Variance du NRMSE entre foyers : 42 à 143 %. Le holdout saisonnier (3 saisons, stride 24 h) a donné les résultats les plus solides.
> - Calcul : poste local **sans GPU** (tests de fumée, petites tailles de modèles), et **Jean Zay (IDRIS), H100, ~10 000 h GPU** via GENCI pour les runs complets (SLURM).
> - Ce benchmark sert plusieurs sorties : un papier de journal (benchmark multi-architectures, futur volet PEFT), le dimensionnement d'un modèle de fondation léger (AI.Grids), et l'audit de contamination (TSFMAudit).
>
> ## 2. Objectif
>
> Construire un **benchmark zero-shot reproductible, extensible et statistiquement rigoureux** des modèles de fondation pour séries temporelles (TSFM) sur des données de consommation (et secondairement de production) électrique à l'échelle locale.
>
> Le benchmark doit permettre de répondre à ces questions :
>
> 1. Quels modèles dominent, et avec quelle marge significative, par dataset, niveau d'agrégation, horizon et saison ?
> 2. Quelle part de l'écart s'explique par l'**architecture** (encoder-only, decoder-only, encoder-decoder, xLSTM, MLP-Mixer, génératif…), par la **taille** (familles multi-tailles), par les **covariables** (aucune / calendaires / météo / événements DR) et par la **multivariété** ?
> 3. La qualité probabiliste (calibration, netteté) suit-elle la qualité ponctuelle ?
> 4. Quel coût de calcul (latence, mémoire, paramètres) pour quel gain ?
> 5. Les résultats sont-ils susceptibles d'être biaisés par la **contamination** (dataset présent dans le corpus de pré-entraînement) ?
>
> Hors périmètre de cette mission : fine-tuning et PEFT. Le harness doit toutefois être conçu pour qu'un bras « adapté » (LoRA, DoRA…) s'y branche plus tard sans refonte.
>
> ## 3. Modèles
>
> Le roster doit couvrir une **diversité d'architectures, de mécanismes et de fonctionnalités**, pas seulement les meilleurs scores des leaderboards. Ci-dessous ma liste de départ ; en Phase 0 tu vérifies chaque entrée (disponibilité des poids, licence, version exacte, dépendances, support des covariables et du multivarié, tailles) à partir des sources primaires (dépôt GitHub, model card Hugging Face, papier), et tu proposes ajouts et retraits argumentés.
>
> **Noyau obligatoire**
>
> | Famille | Versions à couvrir | Pourquoi |
> |---|---|---|
> | Chronos (Amazon) | Chronos-1 (T5), Chronos-Bolt, Chronos-2, Chronos-3 | Trajectoire d'une même lignée : tokenisation par quantification (enc-dec) → patchs encoder-only avec covariables et attention de groupe → pilotage par texte. Chronos-3 existe en 5 tailles. |
> | TimesFM (Google) | TimesFM-2.0, 2.5, 3 (1.0 si coût faible) | Decoder-only ; TimesFM-3 est multivarié natif avec covariables passées et passées-futures. **Attention : poids sous licence non commerciale** — acceptable pour la recherche, à mentionner dans le rapport. |
> | Toto (Datadog) | Toto 1.0, Toto 2.0 (4M → 2,5B) | Decoder-only, Apache 2.0, famille conçue pour étudier la mise à l'échelle. Toto 2.0 demande Python ≥ 3.12. |
>
> **Diversité architecturale (à confirmer en Phase 0)**
>
> - Moirai 1.1 / Moirai 2.0 (Salesforce, uni2ts) — attention : uni2ts épingle des versions anciennes de PyTorch, environnement isolé probable.
> - TiRex (NX-AI) — xLSTM, non-Transformer.
> - Sundial (THUML) — génératif, échantillonnage de trajectoires.
> - TabPFN-TS (Prior Labs) — modèle fondation tabulaire détourné pour la prévision.
> - Kairos — tokenisation adaptative multi-tailles, petits modèles.
> - TinyTimeMixer (IBM Granite) — MLP-Mixer léger ; déjà utilisé sur EXPESIGNO.
> - Optionnels selon disponibilité et intérêt : MOMENT, Lag-Llama, FlowState (SSM), modèles liés à AI.Grids (TS-ICL d'EDF R&D, Timestral de Mistral) **si et seulement si** des poids sont accessibles — sinon tu me le signales, tu ne cherches pas de contournement.
>
> **Baselines (obligatoires)** : seasonal naive (jour et semaine), climatologie / profil moyen, ETS et AutoARIMA (statsforecast), LightGBM avec variables calendaires et lags, et un modèle profond entraîné from scratch par série ou par dataset (PatchTST ou équivalent). Le **skill score relatif au seasonal naive** est la métrique pivot de comparaison entre datasets.
>
> **Axe taille** : pour Chronos-3 et Toto 2.0 au minimum, évaluer toutes les tailles disponibles pour tracer erreur vs nombre de paramètres (et vs coût d'inférence). Cet axe alimente directement le dimensionnement du modèle léger AI.Grids.
>
> Pour chaque modèle, l'environnement est **figé** : version du package, hash de commit ou de révision HF des poids, version PyTorch. Ces informations sont écrites dans chaque fichier de résultat.
>
> ## 4. Datasets
>
> **Noyau**
>
> | Dataset | Statut | Remarques |
> |---|---|---|
> | OPSD (Household data, Konstanz) | ouvert | Point de contrôle (cf. §1). Contient de la production PV pour certains foyers. |
> | EXPESIGNO | interne, pas de contrainte de confidentialité | 175 foyers, 30 min, 2019–2021, 28 événements DR (alertes vertes/orange). Seul dataset avec des événements de flexibilité étiquetés : il porte le volet « covariable DR ». |
> | Liander 2024 | ouvert | **Source exacte à me confirmer en Phase 0** (plusieurs jeux Liander/Alliander existent, dont un jeu benchmark sur Hugging Face utilisé par OpenSTEF avec charges de départs, météo et prix). Ne choisis pas seul. |
> | ELECTER (Enedis) | **confidentiel, sous accord** | Voir règles ci-dessous. |
>
> **Règles ELECTER** : les données ne sont jamais commitées, ni copiées dans un dépôt, un log, un artefact ou un rapport partageable. Le chemin d'accès est fourni par variable d'environnement et le chargeur échoue proprement si elle est absente. Les résultats publiés sur ELECTER sont agrégés et anonymisés (pas d'identifiant de compteur, pas de série brute dans les figures). Si tu n'as pas l'accès, le pipeline doit tourner sans ce dataset ; tu me demandes où et comment les données sont disponibles.
>
> **Extension** : en Phase 0, tu identifies d'autres datasets ouverts pertinents (consommation et production, échelle locale) et tu les classes selon : pertinence (échelle, résolution, durée, présence de PV/VE/PAC, météo, métadonnées), licence, effort de préparation, et **risque de contamination**. Pistes à évaluer, sans engagement :
>
> - FeederBW (Netze BW) — 200 départs BT, résolution 1 min, 2023–2025, PV, métadonnées, publié en 2026 : bon candidat « non contaminé ».
> - Fluvius — ~2 400 compteurs, 15 min, une année.
> - GoiEner (foyers espagnols, Scientific Data 2024).
> - Liander STORM (postes sources, 15 min).
> - Low Carbon London, SGSC, jeux réels de BuildingsBench (BDG-2, etc.) — probablement présents dans des corpus de pré-entraînement : utiles comme **groupe témoin** contaminé.
> - Production : Ausgrid Solar Home ou équivalent, PV d'OPSD, PV de FeederBW.
>
> Objectif : **6 à 10 datasets** au total, en privilégiant la diversité d'échelle d'agrégation et de géographie plutôt que le nombre. Un dataset qui demande plus d'environ une journée de préparation est reporté et signalé, pas forcé.
>
> **Schéma canonique** : chaque dataset passe par un adaptateur vers un format unique (identifiant de série, horodatage UTC + fuseau local, cible, unité, résolution, niveau d'agrégation, covariables connues dans le passé / connues dans le futur, masque de valeurs manquantes, métadonnées). Les adaptateurs documentent le traitement des trous, des changements d'heure, des doublons, des valeurs négatives (injection PV) et des aberrations. Aucune imputation silencieuse : la règle est explicite, appliquée de la même manière à tous les modèles, et le taux de données manquantes est rapporté par série.
>
> **Contamination** : pour chaque couple (modèle, dataset), tu indiques à partir de la documentation du corpus de pré-entraînement si le dataset (ou une source qui le contient) a été vu : `vu` / `non vu` / `inconnu`, avec la source. Ce tableau accompagne tous les résultats. Les datasets publiés après la sortie d'un modèle sont marqués comme tels.
>
> ## 5. Protocole d'évaluation
>
> **Tâches** (une tâche = dataset × résolution × horizon × niveau d'agrégation × régime de covariables) :
>
> - Horizons : 24 h (référence), plus un horizon court (ex. 4–6 h) et un long (ex. 168 h) quand la résolution et la longueur des séries le permettent.
> - Contexte : 168 h par défaut ; balayage court (ex. 24, 48, 168, 336, 672 h) sur un sous-ensemble, pour mesurer la sensibilité de chaque modèle. Les modèles dont le contexte maximal est inférieur sont tronqués et c'est signalé.
> - Agrégation : série individuelle, et agrégats (somme de N séries, plusieurs N) quand le dataset s'y prête.
> - Origines : rolling origin, stride 24 h, sur une période de test fixée par dataset ; découpage par **holdout saisonnier** (au moins hiver / été / mi-saison) en plus du split temporel simple. Aucune donnée de la période de test n'entre dans un contexte avant son origine.
>
> **Régimes de covariables** (piste séparée, seulement pour les modèles qui les supportent nativement — Chronos-2/3, TimesFM-3, Toto, Moirai… à vérifier) :
>
> 0. univarié pur (tous les modèles) ;
> 1. calendaires (heure, jour, jour férié) ;
> 2. météo observée (borne supérieure) et, si disponible, prévision NWP réellement émise avant l'origine ;
> 3. événements DR (EXPESIGNO uniquement), encodés comme covariable future connue.
>
> L'encodage des covariables est commun à tous les modèles autant que leur API le permet ; chaque écart est documenté.
>
> **Métriques** — toutes calculées dans l'espace original (pas normalisé) :
>
> - Ponctuelles : MAE, RMSE, **NRMSE** (normalisation à me faire valider en Phase 0 ; par défaut RMSE / moyenne de la cible sur la fenêtre de test, et rapporter aussi la version normalisée par l'étendue), MASE.
> - Probabilistes : CRPS (ou WQL sur quantiles fixes communs, ex. 0,1…0,9), pinball par quantile, couverture empirique et largeur des intervalles 80 % et 90 %.
> - Énergie locale : erreur sur l'amplitude et sur l'horaire du pic journalier ; pour EXPESIGNO, métriques restreintes aux fenêtres d'événements DR.
> - Agrégation entre séries : distribution complète (médiane, IQR), pas seulement la moyenne ; agrégation entre tâches par **moyenne géométrique des erreurs relatives au seasonal naive** et par rangs moyens.
> - Coût : paramètres, mémoire max, latence par prévision (CPU et GPU), heures GPU consommées.
>
> **Rigueur statistique** : intervalles de confiance par bootstrap sur les séries (et/ou les origines), tests de Diebold-Mariano par paires sur les tâches clés, test de Friedman + diagrammes de différence critique (Nemenyi) pour le classement global. Graines fixées pour tout modèle à échantillonnage, avec plusieurs graines pour estimer la variance due à l'échantillonnage.
>
> **Points de contrôle** : la reproduction du résultat OPSD du §1 (à ±1 point de NRMSE, à protocole identique) est un critère d'acceptation du harness. Si tu n'y arrives pas, tu t'arrêtes et tu me présentes l'écart et ses causes possibles.
>
> ## 6. Ingénierie
>
> - **Réutilise avant de construire** : en Phase 0, évalue si `fev` (AutoGluon), le code de GIFT-Eval, ou les wrappers de chaque modèle peuvent servir de socle pour l'évaluation et les métriques. Tu me proposes le choix avec ses compromis.
> - **Interface unique** : chaque modèle est un adaptateur implémentant la même interface (contexte + covariables + horizon + quantiles → quantiles et/ou échantillons), déclaré dans un registre (YAML ou équivalent) avec ses capacités (covariables, multivarié, contexte max, tailles).
> - **Environnements isolés** quand les dépendances entrent en conflit (un environnement par famille si nécessaire), avec fichiers de verrouillage.
> - **Configuration déclarative** : une expérience = un fichier de config ; tout run est rejouable à partir de la config + des hash enregistrés.
> - **Résultats** : prévisions brutes (quantiles) et métriques stockées en Parquet, une ligne par (modèle, tâche, série, origine), avec métadonnées de version. Les métriques se recalculent à partir des prévisions brutes sans relancer les modèles.
> - **Calcul** : tests de fumée et petites tailles en local CPU ; runs complets sur Jean Zay via scripts SLURM générés à partir des configs, reprise sur interruption (cache des prévisions déjà calculées). Tu estimes le budget GPU avant de lancer une campagne et tu me le soumets.
> - **Tests** : tests unitaires sur les adaptateurs de données (fuseaux, changements d'heure, trous) et sur les métriques (valeurs connues), test d'intégration de bout en bout sur une mini-tâche.
> - Les données brutes, ELECTER compris, restent hors du dépôt ; seuls les scripts de téléchargement et de préparation y sont.
>
> ## 7. Phases et gates
>
> **Phase 0 — Inventaire et faisabilité (aucun code de benchmark)**
> Livrable : un rapport `docs/phase0_inventory.md` contenant :
> - la fiche de chaque modèle candidat (architecture, tailles, contexte max, covariables, multivarié, sortie probabiliste, licence des poids et du code, version, dépendances, corpus de pré-entraînement, source vérifiée) et ta proposition de roster final ;
> - la fiche de chaque dataset candidat (source, licence, échelle, résolution, période, couverture, covariables, effort estimé, contamination) et ta proposition de sélection ;
> - le tableau de contamination modèle × dataset ;
> - ta recommandation de socle (fev / GIFT-Eval / maison) ;
> - la liste numérotée des questions qui me sont adressées et des hypothèses à valider.
> **Gate 0** : tu attends ma validation.
>
> **Phase 1 — Tracer bullet**
> Harness complet de bout en bout sur 2 modèles (Chronos-2 et un modèle decoder-only) × 2 datasets (OPSD et EXPESIGNO) × 1 tâche (24 h, contexte 168 h), avec toutes les métriques, les tests statistiques et une première figure. Critère d'acceptation : reproduction du point de contrôle OPSD et tests verts.
> **Gate 1** : tu me présentes les résultats et le budget GPU estimé pour la suite.
>
> **Phase 2 — Montée en charge**
> Ajout de tous les modèles et datasets validés, des régimes de covariables, des tailles, du balayage de contexte et des agrégations. Après chaque ajout de modèle, un test de cohérence sur la mini-tâche avant la campagne complète.
> **Gate 2** : point d'étape quand tous les adaptateurs passent la mini-tâche, avant de consommer le gros du budget GPU.
>
> **Phase 3 — Analyse et rapport**
> Livrable : `docs/benchmark_report.md` avec tableaux de résultats, diagrammes de différence critique, courbes erreur vs taille et erreur vs coût, analyses par saison / agrégation / horizon / covariables, calibration, tableau de contamination, limites et menaces sur la validité. Toutes les figures sont regénérables par un script unique.
>
> ## 8. Définition du « terminé »
>
> La mission est terminée quand : chaque modèle du roster validé a des prévisions sur chaque tâche qui lui est applicable (ou une raison documentée de l'absence) ; chaque chiffre du rapport se regénère à partir des configs et des prévisions stockées ; chaque comparaison mise en avant dans le rapport est accompagnée de son intervalle de confiance ou de son test ; le tableau de contamination est complet ; et la liste des hypothèses à valider est vide ou explicitement acceptée par moi.

## Annexe B — Corrections et réponses de l'utilisateur (2e message, résumé fidèle)

- Corrections M1 à M10 : toutes acceptées. Précisions : M5 (faible puissance du Friedman global déclarée ; résultats par
  dataset toujours donnés) ; M9 (Moirai 2.0 et TTM-r2 réévalués en environnements isolés, Python 3.12 pour Moirai si
  3.13 bloque).
- Réponse 1 : nouveau dépôt `tsfm-energy-bench`, reprenant la configuration `.claude/` de `toyforecast` adaptée (torch,
  données réelles ouvertes, scripts SLURM autorisés ; règles méthodologiques inchangées). Liste des fichiers copiés et
  des règles modifiées à proposer **avant** la création (annexe C). `toyforecast` garde le plan et la Phase 0.
- Réponse 2 : non complétée (« À COMPLÉTER ») → contrôle indicatif (H1).
- Réponse 3 : emplacement et format d'EXPESIGNO, copie sur Jean Zay, ELECTER : non complétés (H2) ; défaut accepté :
  pipeline sans ELECTER.
- Réponse 4 : critère « domine » accepté (IC 95 % excluant 0, DM-HLN + Holm p < 0,05, écart ≥ 2 points de skill).
- Réponse 5 : seasonal naive journalier en pivot, hebdomadaire rapporté ; PV : consommation quand séparée, charge nette en
  tâche distincte.
- Réponse 6 : échéance non complétée (H4) ; ordre de coupe accepté.
- Réponse 7 : plafond « 1 500 h / À COMPLÉTER » (H3) ; estimation détaillée au Gate 1.
- Réponse 8 : programmes indépendants ; le harness pourra servir au C2 de `tsfm-tiny-archi` sur décision de l'utilisateur.
- Ajout : la source Liander 2024 est une question du Gate 0, avec tous les candidats identifiés (dont le jeu benchmark
  Liander sur Hugging Face utilisé par OpenSTEF), sans en choisir un.

## Annexe C — Proposition : configuration `.claude/` de `tsfm-energy-bench` (à valider avant la création du dépôt)

**Copiés tels quels**
- `.claude/rules/methodo.md` (niveaux L/B/A, fuite, splits, équité, contamination) — **inchangé**, conformément à la
  réponse 1, sauf l'ajout éventuel de la définition de B-intra (Q-G0-8). Seule note : la règle « au moins 3 seeds » s'applique aux modèles à échantillonnage et aux baselines
  entraînées ; un modèle déterministe zero-shot a une seule exécution, ce qui sera justifié par écrit dans chaque spec
  (la règle prévoit déjà « ou une justification écrite »).
- `.claude/agents/` : `cartographe.md`, `doc-libs.md`, `litterature.md`, `reviewer-programme.md`, `reviewer-spec.md`,
  `reviewer-code.md`, `reviewer-methodo.md`.
- `.claude/skills/programme/` (SKILL.md, `checklist-inputs.md`, `plan-template.md`), `.claude/skills/research/`.
- `.claude/hooks/guard_git.py`, `.claude/hooks/post_edit.py` (ruff).
- `.github/pull_request_template.md`.

**Copiés et adaptés**
- `CLAUDE.md` : nouvelle description (benchmark TSFM sur données réelles), commandes (`uv`, environnements par famille,
  runner de benchmark, génération SLURM), emplacements (`src/`, `configs/`, `envs/`, `docs/`, `notes/`, `specs/`) ;
  règles d'or 1 à 7 conservées.
- `.claude/rules/compute.md` : CPU local pour la fumée et les petites tailles ; **GPU Jean Zay autorisé** via scripts
  SLURM générés depuis les configs ; l'agent **génère** les scripts mais **ne soumet jamais** un job sans accord
  explicite (la soumission se fait de toute façon depuis Jean Zay, hors de ce conteneur) ; budget GPU estimé avant toute
  campagne, accord requis au-delà de 10 min de CPU local ou de toute consommation GPU ; dépendances autorisées : numpy,
  pandas, pyarrow, **torch**, les paquets officiels des modèles du roster validé, statsforecast, lightgbm, scipy, et les
  dépendances du socle choisi au Gate 0 ; tout autre ajout demandé ; un environnement verrouillé par famille.
- `.claude/rules/data.md` : **données réelles ouvertes autorisées**, hors dépôt (`DATA_ROOT` par variable
  d'environnement), seuls les scripts de téléchargement et de préparation versionnés ; données brutes en lecture seule ;
  pas d'imputation silencieuse ; règles ELECTER de la mission recopiées (jamais dans un dépôt, log, artefact ou rapport
  partageable ; chargeur qui échoue proprement ; résultats agrégés et anonymisés) ; poids sous licence restrictive
  (TimesFM-3) jamais versionnés.
- `.claude/skills/spec/`, `.claude/skills/pipeline/`, `.claude/skills/analyse/` et `.claude/agents/implementer.md`,
  `analyste.md` : commande de smoke et de runner remplacées ; `/pipeline` ne committe **pas** les prévisions brutes ni les
  résultats volumineux (Parquet hors dépôt ou via un stockage à définir ; seuls les résumés de métriques et les
  manifestes de version sont versionnés) — **point à trancher par l'utilisateur** ; `/pipeline` s'arrête avant toute
  soumission SLURM.
- `.claude/hooks/stop_check.py` : la suite rapide seulement (tests marqués lents ou GPU exclus), délai de 120 s conservé.
- `.claude/settings.json` : chemins `gh api repos/<owner>/tsfm-energy-bench/...` ; commandes `uv run pytest`, runner ;
  mêmes interdits git ; **ajout en `deny`** : `sbatch` (soumission réservée à l'utilisateur).

**Non copiés**
- `CHANGELOG.md`, `experiments/registry.csv`, `results/`, `specs/`, `notes/`, `programmes/` (historique propre à
  `toyforecast` ; les notes utiles sont référencées par lien).

## Annexe D — Sources de données et documents de référence (3e message, 2026-12-16)

- Dépôt de données : `erwanc67/tsfm-energy-data` (privé), branche `main`, commit `9b4cdd2`, rattaché à la session en
  **lecture seule**. Intégrité vérifiée le 2026-12-16 : `sha256sum -c SHA256SUMS` → 20 fichiers sur 20 « OK ». Le fichier
  SHA256SUMS est dans le même dépôt : il détecte une corruption, pas une modification délibérée (à noter pour la
  reproductibilité : recopier les empreintes dans les manifestes de run).
- **Protocole OPSD** : `protocoles/opsd_checkpoint_v0.md`, sha256 `341d68c1…5d173d` (empreinte complète dans
  SHA256SUMS). Copie dans `programmes/tsfm-zeroshot-bench/refs/opsd_checkpoint_v0.md` (données ouvertes CC-BY, aucune
  donnée dans le fichier). Statut : proposition reconstruite, référence déclarée ; cible du contrôle `grid_import` à
  confirmer.
- **Notes EXPESIGNO** : `expesigno/NOTES_expesigno.md`, sha256 `ccab0cbb…ed391`. **Référencée, pas copiée** dans ce
  dépôt : elle contient des identifiants pseudonymisés de foyers (plages de codes, une colonne nommée), qui relèvent des
  données EXPESIGNO. Faits non identifiants repris dans ce plan : format (séparateur `;`, `NA`, pas de 30 min, heure
  locale sans fuseau, période 2019-07-18 → 2021-09-28), anomalies (sentinelle, colonne vide, trous, jours de changement
  d'heure), groupes Contrôle / Engagement, 27 alertes (21 orange 18:00–20:00, 6 vertes 12:00–15:00), chronologie des SMS
  (J−1 19:00–19:30), déclenchement des alertes orange sur les jours PP1/PP2 de RTE, périodes sans alerte, météo ECMWF.
- Écarts avec la mission, à garder en tête : 27 alertes (et non 28) ; 174 colonnes de foyers dont une vide, 165 foyers
  retenus par le working paper (et non 175).
- Météo EXPESIGNO : prévisions ECMWF (MARS, run 00z, échéances 24–47, Grenoble), hors du dépôt de données ; emplacement,
  licence et existence d'une météo observée à préciser **au Gate 1**.
