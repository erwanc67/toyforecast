# Programme : Architecture d'un squelette transformer pour un TSFM énergie léger et multi-échelle (rodage « Tiny »)

- Slug : `tsfm-tiny-archi` · Statut : validé (v3.7)
- Créé le : 2026-12-14 · Dernière mise à jour : 2026-12-15
- Demande d'origine : annexe A (première demande) et annexe B (corrections et réponses de l'utilisateur)

## 1. Objectif et livrables

**Objectif.** Figer, selon une démarche L → B → A, l'architecture d'un squelette transformer léger (≈ 2 M de paramètres)
destiné à la prévision court terme de la consommation à plusieurs niveaux d'agrégation spatiale : sous-compteur / résidu,
bâtiment, poste. Ce dépôt est un bac à sable (données synthétiques, CPU local). Le plan est écrit pour être transposé au
TSFM « Tiny » (AI.Grids, Pipeline B de la thèse), sur données réelles et sur Jean Zay.

Ce programme **ne traite pas** le dimensionnement : une étude séparée, menée ensuite, fixera la taille à architecture,
horizon (48) et contexte (336) figés ici. Il ne produit **aucune** affirmation sur « l'architecture d'un TSFM
généraliste ». Toute affirmation A est conditionnelle : échelle ≈ 2 M (contrôle à ≈ 1 M), corpus synthétique D, ratio
tokens/paramètres déclaré, ordre des axes (P3).

**Exigences d'architecture qui valent pour tous les cycles** (annexe B §0)
- **Backbone interchangeable** : tokenisation (patchs, normalisation par instance sur le contexte seul, encodages
  calendaires), tête quantile (9 quantiles) et loss pinball sont communes. Le backbone est un module remplaçable, pour
  qu'un jumeau MLP-Mixer (type TTM) puisse suivre plus tard la même méthodologie.
- **Canal de covariables futures connues** présent mais désactivé (DR et météo viendront plus tard), pour éviter une
  refonte à ce moment-là.
- **Device paramétrable** : le code ne fait aucune hypothèse sur le matériel, pour passer sur GPU sans modification.
- **Trajectoire** : multi-échelle (ce programme), puis multi-tâches ENR, puis multimodal. La solution retenue pour l'axe (c)
  doit pouvoir s'étendre à des tâches hétérogènes.

**Livrables**
1. Des notes dans `notes/` : littérature classée par force de preuve, définition de l'axe (a), fiches des modèles B.
2. Le socle : générateur hiérarchique synthétique ; protocole d'évaluation (métriques par niveau, bootstrap hiérarchique
   par blocs, fonction de décision, cohérence) ; réconciliation sur la médiane ; **journal de runs** réutilisable par
   l'étude de dimensionnement.
3. Un squelette de référence, avec la mesure de l'effet minimal détectable, et le benchmark B (zero-shot et références
   entraînées en domaine).
4. Les ablations A (axes c, b, a), le 2×2 conditionnel c × b, un contrôle d'échelle, et une **évaluation finale unique
   sur le test**.
5. Un rapport `/analyse` par cycle et une décision finale : la configuration figée pour l'étude de dimensionnement.

## 2. Questions de recherche
- **Q1 (L)** : que montrent les ablations publiées par les auteurs (Chronos-2, TimesFM-3, Toto-2.0, Moirai 2.0, TiRex,
  TTM-r2, travaux de prévision hiérarchique neuronale) sur les choix suivants : masque causal ou bidirectionnel ;
  décodage autorégressif ou en une passe ; attention de groupe ou inter-séries ; apprentissage conjoint de plusieurs
  niveaux d'agrégation ? Pour chacune : un seul facteur varie-t-il, à budget égal, et à quelle échelle ?
- **Q2 (B)** : sur D, en zero-shot, quels scores les TSFM existants obtiennent-ils à chaque niveau, en mode univarié et en
  mode groupé par sous-arbre ? Comment se situent-ils par rapport aux références entraînées en domaine (squelette,
  LightGBM) ?
- **Q3 (A, axe c)** : à FLOPs d'entraînement égaux et à tokens par niveau égaux, un modèle multi-tâches unique pour tous les niveaux
  fait-il mieux (WQL) que trois modèles par niveau ? Ensuite, sur l'architecture retenue, une réconciliation a posteriori
  de la médiane (BU, MinT) améliore-t-elle le MASE et la cohérence ?
- **Q4 (A, axe b)** : à budget égal, ajouter une attention de groupe à l'attention temporelle améliore-t-il le WQL ? Si le
  2×2 est déclenché, quelle est la meilleure des 4 cellules ?
- **Q5 (A, axe a)** : sur le facteur désigné en C0 (masque causal/bidirectionnel **ou** décodage AR/une passe, l'autre
  restant fixé), y a-t-il un effet à budget égal ?
- **Q6 (A, M1)** : l'effet de l'axe désigné à l'avance (§4) se maintient-il à ≈ 1 M ?

## 3. Corrections méthodologiques
| # | Problème relevé | Correction proposée | Décision de l'utilisateur |
|---|---|---|---|
| M1 | Les conclusions dépendent de l'échelle | Affirmations A conditionnelles ; comparaison refaite à une 2e taille pour un axe | Acceptée. Volume de données fixe. Toto-2.0 sert de repère d'échelle en L. **Voir P1** pour la 2e taille |
| M2 | Pas de critère de décision | Critère fixé avant tout run (§4) | Acceptée |
| M3 | « Budget égal » non défini | Paramètres ±5 %, mêmes tokens, FLOPs rapportés, contrôle à FLOPs égaux si l'écart dépasse 20 % | Acceptée. En plus : même budget de réglage pour chaque bras (sweep LR à 3 valeurs, sélection sur val-A, seed fixe), puis 5 seeds au meilleur LR |
| M3+ | Ajout de l'utilisateur | **Journal de runs** unique : config, nombre de paramètres, tokens vus, ratio tokens/paramètres, FLOPs, temps réel, matériel, seed, LR, métriques par niveau ; format repris par l'étude de dimensionnement | Ajout de l'utilisateur |
| M4 | Zero-shot et entraînement en domaine mélangés | B sert de repère, les protocoles sont rapportés côte à côte | Acceptée. Ajout de modèles pré-entraînés de taille comparable (Toto-2.0-4m/22m, TTM-r2 ≈ 1 M) **comme repères de systèmes**. Leur comparaison avec le squelette entraîné en domaine n'attribue l'écart ni au pré-entraînement ni à la taille (B). Une telle attribution demanderait une ablation A (même squelette, avec ou sans pré-entraînement), hors périmètre |
| M5 | Contamination | Test principal sur données synthétiques | Acceptée. Pour les jeux réels futurs : TSFMAudit |
| M6 | Pas de baseline de réconciliation | Réconciliation comparée au multi-tâches, mesure de cohérence | Acceptée, point central. Réconciliation et cohérence ‖S·ŷ_bas − ŷ_agrégé‖ normalisée **sur la médiane** seulement ; réconciliation probabiliste hors périmètre. **Voir P2** |
| M7 | OFAT ignore les interactions | 2×2 conditionnel c × b | Acceptée |
| M8 | Puissance statistique | 5 seeds, test apparié | Acceptée. Bootstrap par **blocs de jours contigus** ; voir §4 « Inférence » et le contrôle de l'effet minimal détectable en C2 |
| M9 | Versions incertaines | Vérification en C0 | Correction de l'utilisateur : TimesFM-3 (Google Research, 31/08/2026, 330 M, decoder-only, multivarié, covariables, poids non commerciaux à signaler) ; Toto-2.0 (Datadog, mai 2026, de 4 M à 2,5 Md). C0 revérifie |
| M10 | Dépendances | Extra `[tsfm]`, smoke run sans torch | Acceptée. toto2 demande Python ≥ 3.12 (environnement : 3.13). Environnement séparé si nécessaire |
| **P1** | 2e taille ×4 (≈ 8 M) incompatible avec le CPU (runs > 10 min, plafond de 10 h). 0,5 M (÷4) sortirait de la gamme Tiny (1 à 10 M) | Contrôle à **≈ 1 M (÷2)**, dans la gamme. Contrôle ×4 vers le haut sur Jean Zay avec l'étude de dimensionnement. Conséquence écrite à l'avance : si l'effet ne se maintient pas, le choix est marqué « dépendant de l'échelle, à retester dans l'étude de dimensionnement » | **Acceptée.** Le contrôle à ≈ 1 M vérifie la **stabilité du classement vers le bas**, pas son extrapolation vers le haut. Le contrôle ×4 (≈ 8 M, Jean Zay) est un **point ouvert explicite** (§7). E6 à E10 restent conditionnées à ≈ 2 M |
| **P2** | Le WQL n'est pas défini pour une médiane réconciliée. Mélanger les métriques rendrait la décision de C3 ambiguë | Séparer **deux décisions** dans C3. (i) Architecture (partage ou par niveau) : sur le **WQL**, bras non réconciliés, comme pour b et a. (ii) Post-traitement (aucun / BU / MinT), appliqué aux **deux** architectures : sur le **MASE de la médiane**, avec la cohérence rapportée. Si une réconciliation est retenue, l'architecture figée produit ses quantiles non réconciliés et une médiane réconciliée, déclarée comme telle (les quantiles ne sont pas cohérents). La translation des quantiles est rapportée à titre exploratoire seulement | **Acceptée.** La cohérence entre niveaux est rapportée **avec et sans** réconciliation, pour les deux architectures |
| **P3** | Les axes b et c sont testés avec (a) fixé : résultats conditionnels | Valeur de référence de (a) fixée en C0, conditionnalité écrite dans E6 à E9. Proposition : bidirectionnel, en une passe (type Chronos-2), **par simplicité**. L'argument « évite l'accumulation d'erreur AR » est à étayer en C0 (niveau L, en précisant si une ablation publiée le montre) ou à retirer | **Acceptée** (confirmation en C0). **Confirmée en C0 (2026-12-14)** : axe (a) = masque causal vs bidirectionnel ; décodage fixé en une passe avec tokens futurs masqués ; référence = bidirectionnel. Justification révisée : pas « par simplicité », mais (i) ablations partielles TiRex et Kairos en faveur d'une passe (L faible, gain surtout aux horizons longs), (ii) coût d'inférence, (iii) seule valeur compatible avec les deux masques. L'argument « évite l'accumulation AR » est conservé au niveau L faible, limité aux horizons longs (`notes/tsfm-masque-decodage.md`) |
| **P4** | En multi-tâches, la pondération et l'échantillonnage des niveaux peuvent favoriser un bras | Même nombre de tokens **par niveau** dans les bras 1 et 3 (1/3 du budget par niveau, échantillonnage stratifié par niveau). Loss en moyenne des pertes moyennes par niveau. Non réglé. Condition déclarée : le niveau poste ne compte que 12 séries, ce qui avantage structurellement le partage | **Acceptée**, avec un **suivi de la loss de validation (val-A) par niveau** dans le bras multi-tâches : le suréchantillonnage des 12 séries poste peut conduire à du surapprentissage à ce niveau, à signaler dans E6 s'il est observé |
| **P5** | *(bloquant du relecteur)* Décider C3 à C5 sur le test violerait « le test ne sert qu'à l'évaluation finale » | Validation coupée en deux. **val-A** : sweep LR, résidus pour MinT, early stopping éventuel. **val-B** : application du critère §4 pour toutes les décisions (C3, C4, 2×2, C5). **Test** lu **une seule fois**, à la fin de C5, toutes décisions figées, pour rapporter E6 à E11 | **Acceptée** |
| **P6** | Saisons des splits non définies : val et test risquaient de tomber hors chauffe | Début le **2025-05-01**, 730 jours. Train : 2025-05-01 → 2026-09-30 (518 j, un hiver complet). val-A : 2026-10 (31 j, mi-saison). val-B : 2026-11-01 → 2027-01-15 (76 j, chauffe). Test : 2027-01-16 → 2027-04-30 (105 j, chauffe puis fin de chauffe) | **Acceptée.** Les affirmations A déclarent que leurs conclusions valent **pour la saison de chauffe** |
| **P7** | Effet minimal détectable inconnu : avec environ 76 jours de val-B, un écart de 2 % pourrait être indétectable, et toutes les ablations finiraient « non concluantes » | **4 origines par jour** (00:00, 06:00, 12:00, 18:00) sur val-B et test, bootstrap par blocs de jours. L'effet minimal détectable est mesuré en C2 sur les 5 seeds de référence. S'il dépasse 2 %, révision avant C3 (plus de seeds, ou seuil revu) | **Acceptée**, avec la règle de repli de la porte C2 (voir C2) |
| **P8** | ≈ 2 M paramètres en ≈ 5 à 10 min CPU, c'est probablement ≪ 1 token par paramètre : un sous-entraînement marqué peut inverser les classements | Ratio tokens/paramètres journalisé. Courbe d'apprentissage de la référence en C2. Dans chaque ablation, contrôle de stabilité du classement à ×2 tokens (1 seed par bras). Condition écrite dans E6 à E10. Sinon : réduire la taille de référence ou allonger les runs au-delà de 10 min avec accord | **Acceptée** |
| **P9** | Lien avec les règles du dépôt : `data.md` impose `make_household_load` ; `compute.md` réserve `experiments/registry.csv` au runner | C1 met à jour `data.md` (générateur hiérarchique autorisé, **avec votre accord**). Le journal est un **nouveau fichier `experiments/runs.csv`**, une ligne par run, écrit par le runner seul. `registry.csv` reste une ligne par expérience. Également : préciser dans `data.md` que la normalisation **par instance sur le contexte seul** est autorisée (aucune fuite, mais contraire à la lettre de « stats sur le train ») ; inscrire l'extra `[tsfm]` (torch, lightgbm, paquets des modèles) dans `compute.md` | **Acceptée** pour les trois mises à jour de règles (générateur hiérarchique et normalisation par instance dans `data.md`, extra `[tsfm]` dans `compute.md`) |
| **P10** | *(relecture tour 2)* À paramètres totaux égaux et tokens par niveau égaux, le bras « par niveau » (3 × ≈ 0,67 M, T/3 tokens chacun) consomme ≈ **1/3 des FLOPs** du bras multi-tâches | Défaut : comparer à **paramètres égaux, FLOPs ≈ 1/3**, condition écrite dans E6. Option : un bras par niveau à FLOPs égaux (×3 tokens), ≈ +0,7 h. Réduction à ≈ 0,67 M par **d_model** (profondeur, têtes, rapport d_ff/d_model fixés) ; LR : sweep de 3 valeurs **par bras** (v3.1) | **Refusée → FLOPs égaux retenus (+0,7 h).** À paramètres égaux, le multi-tâches aurait ≈ 3× plus de capacité par série que chaque modèle par niveau, et un gain ne serait pas attribuable au partage. Chaque modèle par niveau a donc **la taille de la référence (≈ 2 M)**, avec T/3 tokens chacun (mêmes tokens par niveau, FLOPs totaux égaux, paramètres totaux ×3 déclarés). La comparaison à paramètres égaux (3 × ≈ 0,67 M, réduction par d_model) n'est faite **qu'après C5, si le budget le permet**, comme contrôle secondaire |

## 4. Inputs validés
Réponses et valeurs par défaut acceptées, réutilisées par `/spec` : ne pas reposer ces questions. Les lignes marquées (P…)
dépendent d'une proposition encore à décider.

| Rubrique | Valeur | Source |
|---|---|---|
| Cadre | Bac à sable : synthétique, CPU local, plan transposable. Jean Zay réservé à la suite. Aucune donnée confidentielle | utilisateur |
| Hiérarchie | Poste → bâtiment → {sous-compteurs + 1 nœud résidu « non sous-compté »}, avec des sommes exactes. **≥ 8 postes**. **Option A retenue** : 12 postes × 6 bâtiments × (3 + 1) = **372 séries**. L'option B (8 × 12 × 4 = 488) n'est plus à implémenter, sauf si le coût mesuré en C1 rend A impraticable (alors `/programme réviser`) | utilisateur |
| Hétérogénéité | Profils résidentiel et tertiaire ; thermosensibilité via une température synthétique, générée et stockée mais **non fournie** aux modèles | utilisateur |
| Période, splits (P6) | 2025-05-01 + 730 j ; train / val-A / val-B / test contigus, dates au §3 P6 ; identiques pour toutes les séries | P6 |
| Usage des splits (P5) | val-A : LR et résidus MinT ; val-B : toutes les décisions ; test : une seule lecture, en fin de C5 | P5 |
| Multi-échelle | Spatiale seulement, pas de 30 min | utilisateur |
| Contexte / horizon | 336 / 48, figés et repris par l'étude de dimensionnement ; horizon d'une semaine reporté (limite) | utilisateur |
| Axe (a) (C0) | Masque causal vs bidirectionnel ; **référence : bidirectionnel** ; décodage fixé en une passe avec tokens futurs masqués ; seules les positions futures sont supervisées dans les deux bras (objectif et supervision fixés) | utilisateur (C0) |
| Taille de patch | **P = 16** en entrée et en sortie, dans tous les bras (21 patchs de contexte, 3 patchs de sortie ; valeur de Chronos-2). Contrôle de robustesse à P = 8 **non retenu** (point ouvert, §7) | utilisateur (C0, 2026-12-15) |
| Attention de groupe (C0) | Design Chronos-2 : masque 2D construit à partir d'un `group_id` ; alternance attention temporelle / attention de groupe **à chaque bloc** ; RoPE dans le temps seulement, aucun encodage de position dans le groupe ; groupes de tailles hétérogènes dans un même batch ; l'attention de groupe s'applique aussi aux patchs futurs masqués. Groupes du plan inchangés (C4). **Limites déclarées** : biais d'attention parent/enfant et autres cadences (Toto 11:1, Toto 2.0 en dernière couche) hors périmètre | utilisateur (C0) |
| Tête multi-niveaux (C0) | Plongement de niveau additif sur les tokens ; normalisation par instance sur le contexte seul ; pinball 9 quantiles. Pondération P4 **déclarée comme condition** (aucune comparaison contrôlée publiée) | utilisateur (C0) |
| Estimation MinT (C0) | **Validée par l'utilisateur (2026-12-15), sous réserve de la vérification de l'estimateur en C0 3/4.** Résidus de la médiane (y − q0,5) de **chaque bras et chaque seed**, sur val-A (31 origines à 00:00 × 48 pas), vecteurs de 372 séries. **Normalisation par pas** : avant regroupement, les résidus du pas h sont divisés par leur échelle k̂_h = RMS des résidus sur toutes les séries et toutes les origines à ce pas (un scalaire par h), ce qui applique W_h = k_h·W de façon cohérente et évite que les pas lointains dominent. **Regroupement des 48 pas** (31 × 48 = 1 488 vecteurs normalisés) → une seule matrice W par bras et par seed, la matrice de réconciliation étant invariante à k_h. **Corrélation entre pas** : taille effective entre 31 et 1 488, intensité de shrinkage probablement sous-estimée (déclaré dans E6b). Estimation par horizon écartée (31 vecteurs pour 372 séries). **Sensibilités, hors décision et sans correction de Holm supplémentaire** : (s1) λ estimé sur 31 vecteurs indépendants (un par origine) au lieu des 1 488 ; (s2) WLS à W diagonale (variances seules) ; (s3) estimation par tranche de 16 pas. Si le verdict de E6b diffère entre MinT-shrink et (s1) ou (s2), il est **rapporté comme non robuste**. **Précisions validées après vérification de l'estimateur (2026-12-15, `notes/mint-shrink-estimateur.md`)** : λ de Schäfer-Strimmer, cible diagonale, borné à [0, 1] (comme hts, fabletools, Nixtla) ; **pas de centrage des résidus** (moments bruts, division par n), ni pour MinT ni pour la sensibilité WLS (comme hts, fabletools, FoReco ; Nixtla centre) ; s1 = **médiane des 48 λ_h**, chaque λ_h calculé sur les 31 vecteurs indépendants du pas h, puis W = λ·diag(Ŝ) + (1 − λ)·Ŝ avec Ŝ sur les 1 488 vecteurs ; **contrôle de définie positivité** avec plancher de diagonale déclaré, **nombre d'activations du plancher journalisé par bras et par seed**. La normalisation par pas et le regroupement des horizons sont une **extension maison** (aucune référence ne le fait). Toute divergence entre cette procédure et une implémentation de référence (papier, Nixtla, hts / fable) est signalée à l'utilisateur | utilisateur (C0) |
| Frontières des splits | **origine + horizon ≤ fin du split** : aucune cible ne déborde dans le split suivant (fenêtres d'entraînement dans le train, sweep LR et résidus MinT dans val-A, décisions dans val-B, rapport dans le test). Le contexte peut remonter dans les splits précédents (passé connu) | relecture tour 2 |
| Origines (P7) | val-A : 1 par jour à 00:00 (sweep LR, résidus MinT). 4 par jour (00:00, 06:00, 12:00, 18:00) sur val-B et test, identiques pour tous les modèles. Pour B : **sous-ensemble fixe** (1 origine par jour à 00:00) sur val-B et sur le test ; les modèles A y sont aussi scorés pour la comparaison avec B (les décisions A restent prises sur les 4 origines/jour) | P7 |
| Sortie | 9 quantiles (0,1 … 0,9) ; médiane = q0,5 | utilisateur |
| Covariables | Aucune. Canal de covariables futures connues présent et désactivé. Encodages calendaires identiques dans tous les bras | utilisateur |
| Fixés dans tous les bras | Patchs, normalisation par instance, tête quantile, loss pinball, calendaire, contexte et horizon, **batchs construits par sous-arbre de poste dès la référence C2** (même échantillonnage pour tous les bras de C3 à C5) | utilisateur + relecture |
| Stratégie de référence | Multi-tâches (un modèle pour tous les niveaux, plongement de niveau, P4). Elle sert directement de bras 3 en C3 | relecture |
| Métriques | **WQL** (9 quantiles), rapport WQL_modèle / WQL_J-7 par série. **MASE** sur la médiane, échelle = MAE du naïf saisonnier m = 336 (J-7) calculée **sur le segment train de chaque série** (définition classique, fixe, sans fuite), sans autre normalisation. **NRMSE** = RMSE / moyenne de y sur l'horizon, par série. Pour chaque métrique : moyenne géométrique sur les séries d'un niveau, puis moyenne géométrique des 3 niveaux (poids égal). Cohérence : ‖S·ŷ_bas − ŷ_agrégé‖₁ / ‖y_agrégé‖₁ sur la médiane, par niveau agrégé. **Erreur par pas d'horizon** (1 à 48) rapportée en plus du WQL (WQL par pas), pour tous les bras (décision C0) | défaut accepté + relecture + C0 |
| Gain | g = 1 − score_variante / score_référence, calculé sur val-B (décision) puis sur le test (rapport final). La **référence** est toujours la configuration courante retenue (au départ, la référence C2 : multi-tâches, sans post-traitement, (a) à sa valeur C0, sans groupe) | défaut + relecture |
| Inférence | Bootstrap hiérarchique apparié à **trois niveaux** : seeds (5, avec remise) × **postes (12 grappes, un poste tiré emporte son sous-arbre)** × **blocs de 2 jours** contigus non chevauchants (sensibilité : 7 jours) ; **≥ 5 000 tirages** ; IC à 95 % percentile ; p-valeurs bootstrap bilatérales pour Holm. Les mêmes tirages servent à tous les bras comparés. Blocs par split : val-A 16 (5 à 7 j), val-B 38 (11), test 53 (15) | relecture + utilisateur (v3.7, spec C1) |
| **Critère** | **Retenu** si g_agrégé ≥ 2 % (estimation ponctuelle), borne basse de l'IC(g_agrégé) > 0, et aucun niveau en **dégradation avérée** (g_niveau < −2 % **et** borne haute de l'IC(g_niveau) < 0). **Rejeté** si la borne haute de l'IC(g_agrégé) < 0 ou si un niveau est en dégradation avérée. **Non concluant** sinon : on **garde la référence**, en le déclarant comme un choix par défaut et non comme une preuve. **FLOPs** : si l'écart dépasse +20 %, la décision se prend sur le contrôle à FLOPs égaux, sans rejet automatique | défaut accepté + utilisateur + relecture |
| Comparaisons prédéclarées (variante vs référence) | C3 (i) : **par niveau (bras 1) vs multi-tâches (bras 3, réf.)**, WQL. C3 (ii) : sur l'architecture retenue, **BU vs aucun** et **MinT vs aucun** (réf.), MASE, correction de **Holm** sur ces 2 tests ; si les deux sont retenus, le plus grand g est pris (biais de sélection déclaré). C4 : avec groupe vs sans (réf.). C5 : alternative de l'axe (a) vs valeur C0 (réf.). Aucune autre paire n'est décisionnelle | relecture |
| Effet minimal détectable | Test **A/A** : 5 seeds supplémentaires de la référence ; MDE = plus petit g détectable à 80 % de puissance, MDE(α) = (z₁₋α/₂ + z₀,₈₀)·σ̂_g ; **porte de C2 sur le WQL à α = 5 %** (C3 (i), C4, C5 : tests uniques) ; pour C3 (ii), MDE sur le MASE à α/2 (Holm, 2 tests) **calculé et rapporté, sans être une porte** (v3.7) d'après la distribution bootstrap de la différence A/A sur val-B. **Repli si MDE > 2 %**, dans l'ordre et dans la limite du budget : (1) 8 origines par jour (toutes les 3 h ; inférence peu coûteuse, mais gain limité par la corrélation intra-jour) ; (2) seeds portés à 10 ; (3) sinon, **seuil de décision relevé au MDE** et déclaré dans toutes les affirmations A. On ne lance jamais C3 avec un seuil indétectable | relecture tour 2 + utilisateur |
| Contrôle ×2 tokens | 1 seed par bras, **diagnostic** (pas un résultat rapporté, justification methodo) : une instabilité n'est signalée que si le signe de g s'inverse **et** \|g×2\| > MDE. Runs à ×2 tokens autorisés jusqu'à 20 min | relecture tour 2 |
| Seeds | Sweep LR à 3 valeurs (seed fixe, val-A), puis 5 seeds au meilleur LR. Zero-shot déterministe : 1 run (le dire). Zero-shot échantillonné : 1 seed, sauf Toto-2.0-22m sur 3 seeds pour vérifier que la variance d'échantillonnage est négligeable (justification écrite) | utilisateur + relecture |
| Budget égal | Paramètres ±5 %, mêmes tokens (par niveau, P4), FLOPs rapportés. **Exception C3 (P10)** : FLOPs égaux et tokens par niveau égaux, paramètres totaux ×3 pour le bras par niveau. Règle d'ajustement : **largeur du FFN (d_ff)**, profondeur, d_model et têtes fixés | M3 + relecture |
| Taille | Référence ≈ 2 M ; contrôle d'échelle à ≈ 1 M (P1 : stabilité du classement vers le bas uniquement ; ×4 = point ouvert), sur un axe **désigné à l'avance** : (c) s'il est retenu, sinon (b), sinon (a). Si aucun n'est retenu, pas de contrôle (le dire). Réduction par **d_model** (profondeur fixe) ; 3 LR + 5 seeds par bras ; même volume de tokens (le ratio tokens/paramètres double : déclaré). « **Maintenu** » = même verdict du §4 et g de même signe, IC rapporté | utilisateur + P1 + relecture |
| Calcul | CPU local, device paramétrable ; ≈ 5 min visé, 10 min au maximum par run ; plafond du programme ≈ 10 h ; chaque lot est soumis avec une estimation mesurée | utilisateur |
| Dépendances | Extra `[tsfm]` (torch CPU, paquets des modèles, lightgbm), environnement séparé si nécessaire ; smoke run sans torch | utilisateur |
| Journal (P9) | `experiments/runs.csv` (une ligne par run, runner seul) | P9 |
| Axes (priorité) | (c) > (b) > (a). Patching et loss fixés | utilisateur |
| Benchmark B | **Liste confirmée en C0 (2026-12-15)** : Chronos-2, **Chronos-3-tiny** (≈ 24,7 M, `amazon/chronos-3-tiny`, mode texte non utilisé), TimesFM-3, Toto-2.0 (4m, 22m, 313m), TiRex si son coût CPU est raisonnable. Plus J-1, J-7, squelette de référence (en domaine) et LightGBM à lags (en domaine). Chronos-2, Chronos-3, TimesFM-3 et Toto en mode univarié **et** groupé par sous-arbre. **Retirés** : Moirai 2.0 (non installable sous Python 3.13) ; TTM-r2 (pas de contexte 336, donc information inégale, et pas de quantiles en zero-shot), qui reviendra avec le jumeau MLP-Mixer, hors de ce programme. Toto-2.0-4m reste le repère de taille comparable | utilisateur (C0) |
| Contexte des TSFM | 336 pas pour tous (comparaison à information égale) ; si 336 n'est pas multiple de la taille de patch d'un modèle, padding à gauche selon la convention du modèle, documenté par modèle | relecture tour 2 |
| Ordre de coupe (si budget) | **B est réduit avant toute ablation** (B est une référence non causale). 1. Sous-échantillon d'origines (ex. 1 jour sur 2) pour TimesFM-3 et Toto-313m : ces modèles sont comparés sur ce sous-échantillon, où **tous** les autres modèles sont aussi scorés ; 2. retrait de Toto-313m groupé, puis de TimesFM-3 groupé, puis de **Chronos-3-tiny groupé** ; 3. retrait de TiRex. **Chronos-3-tiny en mode univarié n'est jamais coupé** (modèle le moins coûteux de B, référence actuelle de la famille Chronos). Ensuite seulement : 2×2, puis contrôle ×2 tokens limité à l'axe (c). C3 et C4 ne sont jamais réduits pour faire place à B | utilisateur + relecture |
| Contamination | Nulle par construction (synthétique). TSFMAudit pour le réel | utilisateur |
| Licences | Vérifiées en C0 (`notes/tsfm-fiches-modeles-B.md`). TimesFM-3 : poids sous TimesFM Non-Commercial License v1.0, usage recherche autorisé, **ni redistribution des poids ou d'un dérivé (fine-tuning compris), ni production** : poids gardés dans un cache hors dépôt, jamais versionnés ni publiés. Chronos-2, Chronos-3, Toto-2.0 : Apache-2.0 ; TiRex : NXAI Community License ; LightGBM : MIT | utilisateur + C0 |

## 5. Matrice de preuves
Condition commune à tous les E de niveau A, dite « conditions D » : ≈ 2 M de paramètres, corpus synthétique D (hiérarchie
retenue en C1), contexte 336, horizon 48, ratio tokens/paramètres déclaré, décision sur val-B, chiffres rapportés sur le
test, **conclusions valables pour la saison de chauffe** (val-B et test en chauffe, P6). L'extrapolation au-dessus de ≈ 2 M
n'est pas couverte (contrôle ×4 : point ouvert, P1).

| # | Affirmation visée | Niveau | Cycle | Statut | Preuve |
|---|---|---|---|---|---|
| E1 | « Les auteurs de M rapportent que [élément] aide, [à budget égal ou non], à l'échelle S » — une ligne par élément, avec sa classe de preuve | L | C0 | **fait** (C0) | `notes/tsfm-masque-decodage.md`, `notes/tsfm-groupe-hierarchique.md` |
| E2 | « Le modèle M obtient en zero-shot un WQL relatif à J-7 de X au niveau k sur D » | B | C2 | à faire | |
| E3 | « Dans la famille Toto-2.0, le modèle 4m obtient X, 22m Y, 313m Z sur D » — comparaison de systèmes : budgets et données de pré-entraînement peuvent différer selon la taille ; aucune attribution causale à la taille, même dans la famille | B | C2 | à faire | |
| E4 | « En mode groupé par sous-arbre, M obtient X contre Y en univarié » — indice externe sur (b), sans valeur causale pour notre architecture | B | C2 | à faire | |
| E5 | « Le squelette de référence (en domaine) obtient X, contre Y pour les TSFM zero-shot et Z pour LightGBM » — protocoles distincts, sans attribution au pré-entraînement ni à la taille | B | C2 | à faire | |
| E6 | « Dans les conditions D, avec (a) = [réf.] et b = off, à **FLOPs d'entraînement égaux** et tokens par niveau égaux, chaque modèle par niveau ayant la taille de la référence (≈ 2 M ; paramètres totaux ×3, déclaré), LR choisi par bras (sweep de 3 sur val-A), pondération P4 : trois modèles par niveau [améliorent / n'améliorent pas] le WQL de X % [IC] par rapport à un modèle multi-tâches unique. Conditions : 12 séries au niveau poste ; surapprentissage au niveau poste dans le bras multi-tâches [observé / non observé] (loss val-A par niveau) » | A | C3 | à faire | |
| E6b | « Sur l'architecture retenue en C3, la médiane réconciliée [BU/MinT] obtient un MASE [inférieur/supérieur] de X % [IC, Holm] ; sa cohérence est exacte par construction ; cohérence rapportée **avec et sans** réconciliation pour les deux architectures ; covariance MinT estimée sur val-A (octobre, mi-saison : limite), 48 pas normalisés par pas puis regroupés (W_h = k_h·W) — **extension maison**, aucune implémentation de référence ne normalisant par pas ni ne regroupant les horizons —, résidus non centrés, intensité de shrinkage probablement sous-estimée à cause de la corrélation entre pas ; verdict [robuste / non robuste] aux sensibilités λ sur 31 vecteurs et WLS diagonale ; **MinT appliqué à la médiane est une heuristique** (MinT est dérivé pour la MSE et des prévisions de base non biaisées ; les autres quantiles ne sont pas réconciliés) » — affirmation sur un post-traitement, pas sur l'architecture | A | C3 | à faire | |
| E7 | « Dans les conditions D, avec (a) = [réf.] et la stratégie [C3], à paramètres égaux (±5 %, ajustement de d_ff) et mêmes tokens : ajouter une attention de groupe [définition] [améliore / n'améliore pas] le WQL de X % [IC] » | A | C4 | à faire | |
| E8 | « La cellule retenue après sélection parmi 4 sur val-B (sans correction de multiplicité) est … ; b est défini différemment selon c (sous-arbre ou frères), donc l'interaction rapportée est confondue avec la définition du groupe » — seulement si le 2×2 est déclenché | A | C4 | à faire (conditionnel) | |
| E9 | « Dans les conditions D, **à P = 16**, sur la configuration retenue après C4, décodage fixé **en une passe** avec tokens futurs masqués, **objectif et supervision fixés** (seules les positions futures sont supervisées dans les deux bras) : passer du masque **bidirectionnel** (réf.) au masque **causal** [améliore / n'améliore pas] le WQL de X % [IC] ; erreur par pas d'horizon (1 à 48) rapportée ; coût d'inférence identique par construction. » Ceci est l'**effet du masque à objectif et supervision fixés**, et **jamais** une comparaison « encoder-only vs decoder-only » : le bras causal n'est pas un decoder-only standard (TimesFM et Toto supervisent toutes les positions du contexte) | A | C5 | à faire | |
| E10 | « À ≈ 1 M (réduction par d_model, ratio tokens/paramètres doublé), le critère §4 donne pour [axe] le verdict [identique/différent], g = X % [IC] ; la taille et le régime d'entraînement varient ensemble » — conséquence prévue au §3 P1 | A | C5 | à faire | |
| E11 | « Configuration retenue pour l'étude de dimensionnement : … » — **décision** fondée sur E6 à E10, avec ses conditions ; ce n'est pas une affirmation causale nouvelle | décision | C5 | à faire | |

## 6. Cycles
| Cycle | Objectif (une décision) | Dépend de | Commandes | Budget | Critère de sortie | État |
|---|---|---|---|---|---|---|
| C0 | Définition et valeur de référence de l'axe (a) ; liste B ; designs de l'attention de groupe et de la tête multi-niveaux ; **P1 à P10 tranchés** | — | /research ×4 | ≈ 2 à 3 h d'agents, aucun calcul | Notes sourcées ; E1 ; axe (a) défini ; P1 à P10 tranchés par l'utilisateur | **terminé** (2026-12-15) |
| C1 | Socle figé : hiérarchie (option A), splits, métriques, inférence, fonction de décision, réconciliation, journal | C0 | /spec, /pipeline, /analyse | < 10 min de calcul | Tests verts ; sommes exactes ; J-1 et J-7 scorés ; coûts de B et de l'attention de groupe mesurés | en cours (spec validée) |
| C2 | Référence validée et puissance connue (**bloquant pour C3**) ; cibles B enregistrées (**non bloquant**) | C1 | /spec ×2, /pipeline ×2, /analyse | ≈ 2,3 h (référence ≈ 1,3 h ; B val-B ≈ 1 h) | Référence > J-7 sur val-B à tous les niveaux ; MDE ≤ 2 % ou règle de repli appliquée ; E2 à E5 | à faire |
| C3 | Stratégie hiérarchique retenue (architecture) et post-traitement retenu | C2 (partie référence) | /spec, /pipeline, /analyse | ≈ 1,3 h | Critère appliqué à C3 (i) et C3 (ii) ; E6 et E6b statués sur val-B | à faire |
| C4 | Attention de groupe retenue ou non, plus le 2×2 conditionnel | C3 | /spec, /pipeline, /analyse | ≈ 1,2 h (+0,7 h FLOPs, +0,7 h 2×2) | E7 statué ; E8 statué ou « non déclenché » | à faire |
| C5 | Axe (a), contrôle d'échelle, **évaluation finale unique sur le test**, architecture figée | C4, C2 (B) | /spec, /pipeline, /analyse | ≈ 3,5 h (dont B test ≈ 1,4 h) | E9 et E10 statués ; test lu une fois ; E11 validé | à faire |

### C0 — Cartographie : littérature, modèles, code existant
- Décisions attendues : (1) le facteur isolé pour l'axe (a), sa valeur de référence et celle de l'autre facteur (P3) ;
  (2) liste B (versions, licences, Python, CPU) ; (3) designs de référence pour l'attention de groupe (dans chaque
  stratégie, voir C4) et pour la tête multi-niveaux ; (4) si le facteur isolé est le décodage AR/une passe : liste de tout ce qui varie nécessairement avec lui (masque, objectif, tokens supervisés, coût d'inférence) et choix d'une valeur de référence compatible masque/décodage ; (5) P1, P2, P4 à P10 tranchés par l'utilisateur **avant la spec C1** ; (6) **taille de patch** (défaut 16), avec son implication pour l'effet attendu du décodage,
  qui implémente la fonction de décision.
- Inputs pré-rédigés :
  - `/research Ablations publiées (par les auteurs) sur le masque causal ou bidirectionnel et sur le décodage autorégressif ou en une passe dans les TSFM (Chronos-2, TimesFM-3, Toto-2.0, Moirai 2.0, TiRex, Sundial, TTM-r2) : pour chaque ablation, facteur varié, ce qui est fixé (taille, données, budget), échelle, métrique et gain chiffré ; classer en « ablation à un facteur à budget égal » / « ablation partielle » / « comparaison de systèmes ». Conclure : lequel des deux facteurs isoler pour un modèle de 1 à 10 M, et quelle valeur de référence donner à l'autre ; dire si l'argument « le décodage en une passe évite l'accumulation d'erreur AR » est soutenu par une ablation publiée.`
  - `/research Attention de groupe / inter-séries dans les TSFM (group attention de Chronos-2, attention multivariée de Toto, alternatives) et prévision hiérarchique neuronale (apprentissage conjoint multi-niveaux, réconciliation de bout en bout, réconciliation BU/MinT sur la médiane et ses limites pour les quantiles, pondération et échantillonnage des niveaux) : ablations publiées, conditions, gains ; design précis à reproduire (définition du groupe, masques, coût en FLOPs).`
  - `/research Fiche technique de chaque modèle du benchmark B (Chronos-2, TimesFM-3, Toto-2.0 4m/22m/313m, TTM-r2, Moirai 2.0, TiRex) : version et date exacte, nombre de paramètres, licence des poids, paquet et version Python requise, support CPU et ordre de grandeur du coût d'inférence, sortie (quantiles, échantillons, point), mode multivarié ou groupé et manière de l'appeler, contexte maximal. Plus LightGBM (objectif quantile). Marquer « à vérifier » ce qui n'est pas confirmé par une source officielle.`
  - `/research Cartographie du dépôt toyforecast : ce qui est réutilisable pour un générateur hiérarchique, des métriques par niveau, un runner étendu à des modèles torch et un journal de runs (data.py, split.py, metrics.py, benchmark.py, run_experiment.py, registry.csv, règles data.md et compute.md).`
- Critère de sortie : notes dans `notes/` (chaque affirmation sourcée ou marquée « à vérifier ») ; E1 rempli, élément par
  élément, avec sa classe de preuve ; axe (a) défini et validé par l'utilisateur ; liste B confirmée, chaque retrait étant
  motivé ; P1 à P10 tranchés et recopiés au §3 et au §4.
- Résultat :
  - [x] /research 1/4 (masque, décodage) → `notes/tsfm-masque-decodage.md` (2026-12-14). Aucune ablation à un facteur à
    budget égal publiée sur l'un ou l'autre. Décodage : ablations partielles concordantes en faveur d'une passe, gain
    surtout aux horizons longs. Masque : preuves confondues et contradictoires. **Proposition du sous-agent : isoler le
    masque, décodage fixé en une passe** ; l'argument « évite l'accumulation AR » est de niveau L faible, limité aux
    horizons longs. **Décision (1) prise (2026-12-14) : option 1**, axe (a) = masque, référence bidirectionnelle,
    décodage en une passe (voir P3, E9). Ajouts acceptés pour la spec : erreur par pas d'horizon, E9 reformulé.
  - [x] Lecture complémentaire (Chronos tables 7 à 10, Toto 1.0 annexe E, Moirai 1.0, taille de patch) → complément dans
    `notes/tsfm-masque-decodage.md`. **E1 inchangé** : aucune ablation à un facteur sur le masque ; la plus proche est Chronos
    T5 vs GPT-2 (partielle, décodage AR, taille confondue), indice faible en faveur du bidirectionnel. Taille de patch :
    16 défendable mais non validée à ≈ 2 M et 30 min. **Décision (6) en attente de l'utilisateur.**
  - [x] /research 2/4 (attention de groupe, prévision hiérarchique) → `notes/tsfm-groupe-hierarchique.md` (2026-12-14).
    Une seule ablation à un facteur à budget déclaré sur l'attention inter-séries (Toto 1.0, +1,6 % de NLL sans elle,
    seeds non déclarées) ; aucune ablation « partagé vs par niveau » à budget égal ; la réconciliation a posteriori aide
    peu un modèle global (HierE2E, Sprangers). Design proposé : celui de Chronos-2 (masque par `group_id`, alternance à
    chaque bloc, pas de position dans le groupe) ; tête = plongement de niveau additif, pondération P4 inchangée.
    **Décisions (3) et (6) prises (2026-12-15)** : designs acceptés (§4), P = 16, contrôle P = 8 en point ouvert ;
    estimation MinT proposée au §4 (à valider) ; MinT sur la médiane déclaré heuristique dans E6b.
  - [x] /research 3/4 (fiches des modèles B ; **licence TimesFM-3 en priorité** ; estimateur MinT-shrink ; lectures à
    boucler : BiHRNN, Moirai 1.0 Table 7, Chronos-2 groupe vs univarié en qualitatif)
    - [x] Fiches B (2026-12-15) → `notes/tsfm-fiches-modeles-B.md`. **TimesFM-3** : poids sous TimesFM Non-Commercial
      License v1.0, usage recherche autorisé, ni redistribution ni production. **Moirai 2.0** : non installable sous
      Python 3.13. **TTM-r2** : pas de contexte 336, pas de quantiles en zero-shot. Faits nouveaux : Chronos-3
      (04/12/2026), TiRex-2. **Liste B à confirmer par l'utilisateur** (critère de sortie de C0).
    - [x] Estimateur MinT-shrink (2026-12-15) → `notes/mint-shrink-estimateur.md`. La procédure validée **n'est pas
      contredite**, mais c'est une extension maison, à déclarer (aucune référence ne normalise par pas ni ne regroupe les
      horizons). Divergence entre références sur le **centrage** (Nixtla centre ; hts, fabletools, FoReco non). Texte du
      JASA non ouvert : formule de λ vérifiée sur le code hts (première autrice) et la reformulation de 2021 seulement.
      **À trancher** : centrage ; définition du vecteur pour s1 ; contrôle de définie positivité.
    - [x] Lectures à boucler (2026-12-15) → complément dans `notes/tsfm-groupe-hierarchique.md`. HRNN (IJF 2023) Table 2,
      S-GRU partagé vs I-GRU par nœud : ablation partielle (capacité ×424, sans identifiant, sans seeds), E1 inchangé.
      Moirai 0,904 : contradiction levée (remplacement par des plongements additifs, pas suppression). Chronos-2 :
      qualitatif seulement.
  - **Clôture (2026-12-15)** : critère de sortie rempli. Notes : `notes/tsfm-masque-decodage.md`,
    `notes/tsfm-groupe-hierarchique.md`, `notes/tsfm-fiches-modeles-B.md`, `notes/mint-shrink-estimateur.md`,
    `notes/toyforecast-cartographie.md`. E1 rempli élément par élément. Décisions : axe (a) = masque, référence
    bidirectionnelle, une passe, P = 16 ; designs d'attention de groupe et de tête multi-niveaux ; estimation MinT ;
    liste B (Moirai 2.0 et TTM-r2 retirés, Chronos-3-tiny ajouté). Aucun calcul lancé.
  - [x] /research 4/4 (cartographie du dépôt) → `notes/toyforecast-cartographie.md` (2026-12-15). Dépôt minimal (une
    série, ponctuel, une origine par jour) : C1 n'ajoute que du code nouveau et l'ancien chemin reste intact
    (`reference_scores.json`). Points nouveaux pour la spec C1 : identifiant de run distinct de l'`exp_id` (collision à la
    seconde), aiguillage du runner par type d'expérience, règle de reproductibilité torch, suite de tests < 120 s,
    smoke hiérarchique réduit, `results/` dans `.gitignore`, `compute.md:8` à étendre à `runs.csv`.

### C1 — Socle : hiérarchie synthétique, protocole d'évaluation, réconciliation, journal de runs
- Décision attendue : protocole figé jusqu'à la fin du programme ; option A confirmée praticable.
- Inputs pré-rédigés :
  - `/spec` :
    - Générateur hiérarchique : option A (12 × 6 × 4 = 372 séries), dimensions paramétrables (B non implémentée). Bâtiment = Σ sous-compteurs + résidu, poste = Σ bâtiments, sommes exactes (test à 1e-9 près). Début
      2025-05-01, 730 jours, pas de 30 min, seed explicite.
    - Hétérogénéité : profils résidentiel et tertiaire (mélange par poste) ; température synthétique commune avec bruit
      local, qui pilote la thermosensibilité, stockée mais non exposée aux modèles ; pas de DR.
    - Matrice S et métadonnées par série (niveau, parent, profil) exposées.
    - Splits train / val-A / val-B / test (dates P6) et rôle de chacun (P5), avec un test qui vérifie qu'aucune fonction
      de décision ne lit le test — **cibles comprises** (règle origine + horizon ≤ fin du split). Origines : 4 par jour sur val-B et test (P7), sous-ensemble B défini.
    - Métriques et agrégation : définitions exactes du §4 (WQL relatif à J-7, MASE m = 336, NRMSE, moyennes géométriques,
      cohérence).
    - Inférence et décision : bootstrap hiérarchique seeds × blocs de 7 jours (§4) ; fonction de décision qui renvoie
      retenu / rejeté / non concluant selon le critère du §4, avec contrôle à FLOPs égaux signalé ; fonction d'effet
      minimal détectable (test A/A, puissance 80 %, §4) ; correction de Holm pour C3 (ii).
    - Réconciliation sur la médiane : BU et MinT (shrink), covariance estimée sur les résidus de **val-A** seulement
      (limite saisonnière déclarée), selon la ligne « Estimation MinT » du §4 (48 pas regroupés, une matrice par bras et
      par seed, résidus normalisés par pas) ; sensibilités hors décision : λ sur 31 vecteurs, WLS diagonale, tranches de
      16 pas ; estimateur conforme à la vérification de C0 3/4.
    - Éléments issus de la cartographie (C0 4/4, acceptés) : identifiant de run distinct de l'`exp_id` ; aiguillage du
      runner par type d'expérience (ancien chemin, `REQUIRED` et registre inchangés) ; suite de tests < 120 s (petites
      tailles, `pytest.importorskip("torch")`) ; smoke hiérarchique réduit < 30 s, sans torch ; `results/` et données
      générées dans `.gitignore` ; `compute.md:8` étendu à `experiments/runs.csv` ; installation de `[tsfm]` sur demande
      d'autorisation.
    - Reproductibilité sous torch : seed fixée, algorithmes déterministes, nombre de threads fixé, **tolérance déclarée à
      l'avance** sur les métriques (pas d'égalité stricte). Le chemin existant reste couvert par
      `tests/reference_scores.json` avec égalité stricte.
    - Baselines J-1 et J-7 étendues à toutes les séries, en sortie quantile dégénérée (documenté).
    - Journal `experiments/runs.csv` (P9), écrit par le runner : colonnes du §3 M3+, hash de config, bras, axe, cycle,
      split évalué (val-B ou test), tokens vus (définition : nombre de patchs d'entrée et de sortie traités pendant
      l'entraînement), ratio tokens/paramètres. Format documenté pour l'étude de dimensionnement.
    - Mise à jour de `.claude/rules/data.md` pour autoriser le générateur hiérarchique (avec l'accord de l'utilisateur, P9).
    - Mises à jour de règles de P9 (data.md, compute.md), avec accord.
    - **Test obligatoire du padding de Toto-2.0** : un contexte de 336 complété à gauche jusqu'à 352 avec `target_mask=False`
      donne une sortie valide, et les positions masquées n'influencent pas la prévision (test sous l'extra `[tsfm]`,
      `importorskip`).
    - **Chargement de Chronos-2 et Chronos-3-tiny** avec une seule version épinglée de `chronos-forecasting` (3.0.0) :
      vérifié sur le paquet en C0 (les deux pipelines sont exportés par `chronos` 3.0.0 et `BaseChronosPipeline` aiguille
      selon `chronos_pipeline_class` de la config) ; installation réelle et chargement à tester en C1, avec la mesure de coût.
    - **Test d'indépendance au batch** pour Chronos-2 et Chronos-3 en mode univarié : la prévision d'une série reste
      identique, à la tolérance déclarée, quand on change `batch_size` et la composition du batch (protège contre un
      `cross_learning` resté actif).
    - **Implémentation du squelette : torch pur** (validé par l'utilisateur, 2026-12-15), **sous réserve de la vérification
      de l'API de `PyTorchModelHubMixin`** dans `/spec` C1 (voir « Implémentation du squelette » ci-dessous).
    - Contraintes : numpy et pandas seulement pour le socle (les tests de padding, de chargement et les mesures de coût de B
      utilisent l'extra `[tsfm]`) ; smoke run < 30 s inchangé ; `tests/reference_scores.json` inchangé.
- Implémentation du squelette (**validée par l'utilisateur**, sous réserve de la vérification de l'API du mixin en `/spec` C1) : **torch pur** (`nn.Module`), avec une config
  en dataclass sérialisée en JSON et des poids en safetensors ; publication éventuelle sur le hub par un mixin léger de
  `huggingface_hub` (par ex. `PyTorchModelHubMixin`, **API à vérifier** en `/spec`), sans `transformers` dans le cœur.
  Arguments :
  - contrôle direct des masques (axe (a), attention de groupe) et du décompte des paramètres et FLOPs, sans les
    conventions de `PreTrainedModel` (`attention_mask`, cache, génération) ;
  - lancement simple sur Jean Zay (DDP / `torchrun`) ;
  - pas de couplage avec `transformers` 5, récent et déjà épinglé par `chronos-forecasting` pour B.

  Contrepartie : pas d'`AutoModel` ni de `Trainer`. Un adaptateur `PreTrainedModel` fin pourra être ajouté plus tard autour
  du cœur, sans le modifier, si la publication l'exige.
- Critère de sortie : tests verts ; test de padding de Toto vert ; test d'indépendance au batch de Chronos-2 et Chronos-3 vert ; Chronos-2 et Chronos-3 chargés avec une seule version ;
  J-1 et J-7 scorés à tous les niveaux ; temps de génération et
  d'évaluation mesurés, ainsi que **coût d'inférence de B** (1 modèle léger et 1 lourd, sur quelques origines) et
  **coût d'une couche d'attention de groupe** (31 séries par sous-arbre) ; si A est impraticable au vu de ces mesures,
  `/programme réviser` ; si le coût de B dépasse le budget, appliquer l'ordre de coupe B **avant** de toucher aux ablations.
- Résultat :
  - [x] /spec → `specs/c1-socle.md`, **validée** (2026-12-15), avec 11 tâches. Décisions : tolérances torch (a) 1e-6, (b) `allclose` rtol 1e-4 et atol 1e-4·moy|y|, (c) 1e-4 sur une même machine seulement, versions journalisées ; `[tsfm]` épinglé (torch 2.15.0 CPU) ; marqueur `tsfm`, à passer avant la clôture ; test jamais lu ; `cost_probe` ; générateur à usages distincts, jours fériés et événements rares ; bootstrap seeds × postes × blocs de 2 jours, 5 000 tirages ; MDE (§4, v3.7) ; `hts` comme oracle numérique seulement (GPL-3) ; diagnostic du générateur à la clôture (T11). API `PyTorchModelHubMixin` vérifiée (huggingface_hub 2.7.0) : **réserve sur torch pur levée**. R absent du conteneur : oracle `hts` à résoudre en T6.
  - [ ] /pipeline (en cours ; T1 : commit WIP 923426c, corrections P1-P4 acceptées le 2026-12-16)
  - [ ] /analyse
  - **À proposer à la clôture de C1** (demande de l'utilisateur) : modifier la règle de `/pipeline` pour autoriser les commits « WIP » sur la branche de travail (jamais sur `main`), ce qui lève le conflit avec le hook Stop qui exige de committer les fichiers non suivis.

### C2 — Squelette de référence et puissance (bloquant) ; benchmark B (non bloquant)
- Décision attendue : configuration de référence figée, effet minimal détectable connu ; cibles B enregistrées.
  B ne conditionne aucune décision A : sa spec peut être exécutée après C3 ou C4, mais **avant la lecture du test en C5**.
- Inputs pré-rédigés :
  - `/spec` (squelette de référence) :
    - Extra `[tsfm]` (torch CPU) ; device paramétrable.
    - Tokeniseur (patchs, normalisation par instance sur le contexte seul, encodages calendaires) → backbone
      interchangeable (interface documentée ; implémentation transformer) → tête quantile (9) → loss pinball. Canal de
      covariables futures connues présent, désactivé, couvert par un test.
    - Axe (a) à sa valeur de référence (C0) ; attention temporelle seule ; stratégie multi-tâches (P4 : tokens par niveau
      égaux, échantillonnage stratifié, loss moyennée par niveau) ; batchs par sous-arbre de poste.
    - ≈ 2 M de paramètres ; budget de tokens fixé pour viser ≈ 5 min CPU par run ; sweep LR à 3 valeurs (val-A), puis
      5 seeds ; courbe d'apprentissage (pertes sur val-A à 25, 50, 100 et 200 % du budget, 1 seed) pour situer le régime
      d'entraînement (P8).
    - Effet minimal détectable sur val-B par test A/A (5 seeds supplémentaires de la référence, fonction C1).
    - Test de non-fuite : une perturbation des données postérieures à l'origine ne change pas la prévision.
  - `/spec` (benchmark B) :
    - Zero-shot : liste confirmée en C0 (§4). Chronos-2, Chronos-3-tiny, TimesFM-3 et Toto-2.0 en mode univarié et groupé
      (sous-arbre de poste) ; Toto-2.0 en 4m, 22m et 313m ; TiRex en univarié si son coût le permet.
    - **Réglages à déclarer, avec leur raison, pour chaque écart aux valeurs par défaut** (`notes/tsfm-fiches-modeles-B.md`) :
      TimesFM-3 `use_symmetric_averaging=False` (valeur du README ; le défaut double le coût), `make_positive=True`
      (défaut, déclaré) ; Toto contexte complété à 352 avec masque (convention testée en C1) ; TiRex déroulé par défaut
      (2 passes pour 48 pas) ; Chronos-2 groupé par `group_ids` de sous-arbre, jamais `cross_learning=True` (qui fusionne
      tout le batch) ; **Chronos-3 : `cross_learning=False` en mode univarié** (le défaut est `True`, et la prévision
      dépend alors des autres séries du batch et de `batch_size`), groupé par sous-arbre ; ses autres défauts
      (`symmetric_averaging`, `context_upsampling`, `clip_nonnegative`, `snap_integers`, `trend_differencing`) fixés et
      déclarés ; mode texte non utilisé ; `chronos-forecasting` épinglé en 3.0.0.
    - En domaine : squelette de référence et LightGBM à lags (objectif quantile, 3 configurations réglées sur val-A).
    - Mêmes origines pour tous ; quantiles extraits de façon uniforme (interpolation documentée si la grille native
      diffère ; quantiles empiriques pour les échantillons) ; seeds selon le §4.
    - Contexte 336 pour tous, padding documenté (§4). Évalué sur le **sous-ensemble d'origines de val-B uniquement** pendant C2. L'évaluation de B sur le test se fait en C5, en même temps que celle
      des modèles A, pour que le test ne soit lu qu'une fois.
    - Estimation de coût préalable ; ordre de coupe du §4 ; licences signalées ; environnement séparé si nécessaire.
- Critère de sortie : la référence bat J-7 **sur val-B** avec une borne basse d'IC > 0 à chaque niveau (sinon révision : on n'ablate pas
  une référence défaillante) ; effet minimal détectable ≤ 2 %, sinon application de la règle de repli du §4 (origines, puis seeds, puis seuil relevé au MDE et déclaré) avant C3 ; courbe
  d'apprentissage rapportée ; un gain > 30 % sur LightGBM ou sur le meilleur zero-shot est traité comme une fuite
  possible ; E2 à E5 rédigés comme comparaisons de systèmes (sur val-B, puis confirmés sur le test en C5).
- Résultat :

### C3 — Axe (c) : partage multi-niveaux et réconciliation
- Décisions attendues : (i) architecture : multi-tâches ou par niveau ; (ii) post-traitement : aucun, BU ou MinT.
- Inputs pré-rédigés :
  - `/spec` :
    - Bras 1 « par niveau » (variante) : 3 modèles (poste, bâtiment, bas), **chacun de la taille de la référence (≈ 2 M)**,
      T/3 tokens chacun : **même nombre de tokens par niveau** que le bras 3 (P4) et **FLOPs totaux égaux** (P10) ;
      paramètres totaux ×3, déclarés ; LR : **sweep de 3 LR par bras** (sélection sur val-A ; dans le bras par niveau, une configuration = un même LR pour les 3 modèles, soit 3 configurations par bras comme l'exige M3), puis 5 seeds au meilleur LR.
    - Suivi de la loss val-A **par niveau** pendant l'entraînement du bras 3 (surapprentissage possible au niveau poste,
      P4), rapporté dans E6.
    - Contrôle secondaire, **après C5 et seulement si le budget le permet** : bras par niveau à paramètres totaux égaux
      (3 × ≈ 0,67 M, réduction par d_model, FLOPs ≈ 1/3), non décisionnel.
    - Bras 3 « multi-tâches » (référence) : la référence C2 (cellule réutilisée, pas de nouvel entraînement si le protocole est
      identique).
    - Post-traitements (sans entraînement) : BU et MinT sur la médiane, appliqués **à la fois** au bras 1 et au bras 3
      (soit 6 sorties). Décision (ii) prise sur l'architecture retenue en (i) ; les autres combinaisons sont rapportées
      de façon descriptive.
    - Décision (i) sur le WQL, bras non réconciliés (P2) ; décision (ii) sur le MASE de la médiane ; cohérence rapportée avec et sans réconciliation, pour les 2 architectures.
      Comparaisons prédéclarées du §4.
    - Reste fixé à la référence C2 ; **sweep de 3 LR par bras** (sélection sur val-A ; dans le bras par niveau, une configuration = un même LR pour les 3 modèles, soit 3 configurations par bras comme l'exige M3), puis 5 seeds au meilleur LR. Le bras 3 réutilise son sweep de C2 (même protocole). Contrôle à
      ×2 tokens (P8), 1 seed, appliqué **aux deux bras**, chacun à son LR retenu.
    - Condition à déclarer : déséquilibre du nombre de séries par niveau (12 postes).
- Critère de sortie : critère du §4 appliqué à (i) et (ii) sur val-B (Holm pour (ii)) ; E6 et E6b statués (chiffres finaux en C5).
- Résultat :

### C4 — Axe (b) : attention temporelle seule ou temporelle + groupe ; 2×2 conditionnel
- Décision attendue : attention de groupe retenue ou non.
- Inputs pré-rédigés :
  - `/spec` :
    - Base : architecture retenue en C3 (cellule réutilisée). Bras « groupe » : attention de groupe (design C0). Définition
      du groupe selon la stratégie : **multi-tâches** = sous-arbre de poste (tous niveaux) ; **par niveau** = frères de
      même niveau dans le même poste (bâtiments d'un poste, nœuds bas d'un bâtiment ; au niveau poste, l'ensemble des
      postes).
    - Paramètres égaux (±5 %) par ajustement de d_ff (§4), mêmes tokens ; FLOPs rapportés ; contrôle à FLOPs égaux si
      l'écart dépasse 20 %.
    - Même échantillonnage (batchs par sous-arbre depuis C2) ; diffèrent seulement le mécanisme d'attention et
      l'ajustement de taille qu'il impose (limite déclarée).
    - 2×2 déclenché si (b) est retenu **ou** non concluant avec g ≥ 1 %, et si (c) a été tranché (retenu ou rejeté).
      Une seule cellule à ajouter (b sur l'architecture non retenue en C3), ≈ 0,7 h, soumise à accord. Décision : la
      meilleure des 4 cellules selon le critère du §4 contre la référence ; l'interaction est rapportée de façon
      descriptive.
    - Contrôle à ×2 tokens (P8). E4 mis en regard à titre d'indice seulement.
- Critère de sortie : E7 statué ; E8 statué ou « non déclenché » avec la raison.
- Résultat :

### C5 — Axe (a), contrôle d'échelle, évaluation finale et architecture figée
- Décision attendue : configuration figée pour l'étude de dimensionnement.
- Inputs pré-rédigés :
  - `/spec` :
    - Axe (a) : masque bidirectionnel (réf.) vs causal, décodage en une passe fixé, mêmes positions supervisées (futur
      seulement) dans les deux bras ; erreur par pas d'horizon rapportée ; base = configuration retenue après C4 ;
      budget égal (M3) ; 3 LR, 5 seeds ; contrôle à ×2 tokens ; décision sur val-B.
    - Contrôle d'échelle à ≈ 1 M sur l'axe désigné au §4 (P1), même volume de données, même protocole ; conséquence
      prévue au §3 P1.
    - **Gel** : toutes les décisions sont consignées dans le plan et committées **avant** l'évaluation finale.
    - **Évaluation finale unique sur le test** : toutes les cellules qui ont servi aux décisions (référence, bras C3,
      C4 et C5, contrôle d'échelle), plus B (zero-shot, LightGBM), plus J-1 et J-7, sur les mêmes origines. Les chiffres
      de E2 à E10 sont rapportés sur le test. Un écart de classement entre val-B et test est signalé, sans changer les
      décisions.
    - Synthèse : tableau E6 à E10 avec IC (val-B et test) ; configuration finale (E11) ; limites (échelle, synthétique,
      horizon 48, pas de covariables, OFAT hors 2×2, ratio tokens/paramètres, ordre des axes) ; format du journal confirmé.
- Critère de sortie : E9 et E10 statués ; test lu une seule fois (vérifiable dans `runs.csv`) ; E11 validé ; CHANGELOG
  à jour.
- Résultat :

## 7. Budget et risques
- **Budget total estimé (v3)** : base ≈ **8,5 h CPU**. C1 ≈ 0,2 h. C2 ≈ 2,3 h : référence, sweep, 5 seeds, A/A et
  courbe d'apprentissage ≈ 1,3 h ; B sur le sous-ensemble val-B ≈ 1 h, **non mesuré**. C3 ≈ 1,3 h (bras 1 : 3 LR + 5 seeds ≈ 0,7 h ; ×2 tokens sur les deux bras ≈ 0,35 h ; post-traitements et évaluation ≈ 0,2 h) : bras par niveau à FLOPs
  égaux (P10), référence réutilisée. C4 ≈ 1,2 h. C5 ≈ 3,5 h : axe (a) ≈ 1,2 h ; contrôle à 1 M ≈ 0,7 h ; évaluation
  finale A ≈ 0,2 h ; **B sur le test ≈ 1,4 h, non mesuré**. Options : contrôle à FLOPs égaux en C4 +0,7 h ; 2×2 +0,7 h ;
  repli MDE (seeds 10) jusqu'à +1 h ; contrôle secondaire à paramètres égaux en C3 ≈ +0,3 h, seulement s'il reste du
  budget après C5. **Maximum ≈ 9,9 h** hors repli MDE : aucune marge. Si les coûts de B mesurés en C1 dépassent
  l'estimation, **B est réduit d'abord** selon l'ordre de coupe du §4, avant toute ablation ; au-delà, je vous demande votre
  accord pour dépasser 10 h, **avant** C2. Chaque lot est soumis avec une estimation mesurée sur un run.
- **Effet de la liste B de C0 sur le budget (v3.5)** : retrait de Moirai 2.0 et de TTM-r2, ajout de Chronos-3-tiny (≈ 25 M,
  deux modes, val-B et test). Effet net **non estimé** : aucun coût CPU officiel n'est publié. Il sera mesuré en C1, puis
  l'estimation de B en C2 et C5 sera révisée. Seul le mode groupé de Chronos-3-tiny est dans l'ordre de coupe (après Toto-313m groupé et TimesFM-3 groupé) ; son mode univarié n'est jamais coupé.
- **Points ouverts explicites** : contrôle ×4 (≈ 8 M) sur Jean Zay (P1) ; **TiRex-2** (multivarié, non ajouté à B) ; **TTM** (avec le jumeau MLP-Mixer, hors programme) ; **robustesse de l'axe (a) à la taille de patch (P = 8)**, non retenue (décision C0 : budget ≈ 9,9 h au maximum, axe le moins prioritaire, effet attendu modeste) ; biais d'attention parent/enfant et autres cadences d'attention de groupe (limites de design, C0) ; horizon d'une semaine ; saisons hors chauffe ;
  réconciliation probabiliste ; données réelles (EXPESIGNO, BuildingElectricity, avec TSFMAudit).
- **Risques**
  - R1 — Runs plus longs que 5 min : réduire le budget de tokens **pour tous les bras** et le déclarer (le ratio
    tokens/paramètres baisse, P8), ou passer à la hiérarchie la moins coûteuse (en gardant au moins 8 postes), via
    `/programme réviser`.
  - R2 — Inférence zero-shot trop lente : appliquer l'ordre de coupe ; ne jamais évaluer les modèles sur des origines
    différentes.
  - R3 — Conflits de paquets : environnement séparé pour B, sans effet sur le squelette.
  - R4 — La référence ne bat pas J-7 : arrêt avant les ablations, puis révision.
  - R5 — Effet minimal détectable > 2 %, ou effets non concluants : révision avant C3 (P7). Un résultat « non concluant »
    est valide : on retient alors la variante par défaut, en le déclarant.
  - R6 — Corpus synthétique trop régulier (par exemple une réconciliation triviale) : limite déclarée ; à retester sur
    EXPESIGNO et BuildingElectricity dans le programme réel.
  - R7 — Classements instables entre ×1 et ×2 tokens (P8) : le choix est marqué « dépendant du budget
    d'entraînement » et retesté dans l'étude de dimensionnement.
  - R8 — Décisions conditionnelles à l'ordre des axes (P3) : déclaré. Le 2×2 couvre seulement l'interaction b × c.

## 8. Relecture du plan
- reviewer-programme, tour 1 : score 0/100 (1 bloquant, 8 majeurs, 11 mineurs), verdict À REVOIR. Traitement : bloquant →
  P5 ; majeurs → P6, P4/C3 (bras réconciliés pour les deux architectures, tokens par niveau), P2 (deux décisions séparées),
  C4 (groupe défini par stratégie, batchs par sous-arbre dès C2), §4 (critère, inférence), P7 (effet minimal détectable),
  P8 (régime d'entraînement), M4 reformulé ; mineurs → stratégie de référence fixée, B non bloquant, ordre de coupe,
  P à trancher en C0, P1 à 1 M, option de hiérarchie B, MASE défini, comparaisons prédéclarées, règle d_ff, P9, conditions
  écrites dans E6 à E9.
- reviewer-programme, tour 2 : score 7/100 (0 bloquant si P5 est accepté ; 6 majeurs, 11 mineurs), verdict À REVOIR.
  Corrigés en v2 : règle origine + horizon ≤ fin du split ; asymétrie de FLOPs du bras par niveau (P10, réduction par
  d_model, LR commun) ; référence et défaut « non concluant = garder la référence » ; MASE (échelle sur le train) ;
  définition de « maintenu » et règle de réduction à 1 M ; budget recalculé (B sur le test compté). Mineurs : MDE par
  A/A ; Holm pour C3 (ii) ; limite de E8 ; contrôle ×2 tokens défini comme diagnostic ; origines de val-A ; limite
  saisonnière de MinT ; contexte et padding des TSFM ; P9 étendu ; coûts B et groupe mesurés en C1 ; « sur val-B » en
  C2 ; compatibilité masque/décodage en C0 ; reformulations de E3, E6, E6b, E8, E9, E10.
  Pas de 3e tour (maximum de 2 atteint, règle de `/programme`). La v3 (arbitrages de l'utilisateur) est accompagnée d'une
  table « remarque → correction → section », relue par l'utilisateur à la place d'une vérification par le relecteur. Points restants : les arbitrages P1 à P10, et le coût de B non mesuré (risque
  budgétaire).

## 9. Révisions
| Version | Date | Changement | Raison | Validé par l'utilisateur |
|---|---|---|---|---|
| v0 | 2026-12-14 | Brouillon initial | — | non |
| v1 | 2026-12-14 | Corrections issues de la relecture tour 1 (voir §8) ; propositions P5 à P9 ajoutées | Relecture | non |
| v2 | 2026-12-14 | Corrections issues de la relecture tour 2 (voir §8) ; P10 ajouté ; budget recalculé | Relecture | non |
| v3 | 2026-12-14 | Arbitrages P1 à P10 (P10 refusé : FLOPs égaux) ; option A seule ; règle de repli MDE ; B réduit avant les ablations ; saison de chauffe et contrôle ×4 déclarés ; budget ≈ 8,5 h | Arbitrages de l'utilisateur | **oui** (2026-12-14) |
| v3.1 | 2026-12-14 | C3 : « LR commun » remplacé par un sweep de 3 LR par bras (val-A) puis 5 seeds au meilleur ; contrôle ×2 tokens sur les deux bras ; budget de C3 détaillé (inchangé, ≈ 1,3 h) | Cohérence avec M3 (même budget de réglage par bras) ; correction demandée par l'utilisateur, sans relecture | **oui** (2026-12-14) |
| v3.2 | 2026-12-14 | C0 décision (1) : axe (a) = masque, réf. bidirectionnelle, une passe ; E9 reformulé (effet du masque à objectif et supervision fixés) ; erreur par pas d'horizon ajoutée aux métriques ; taille de patch ajoutée aux décisions de C0 | Résultat de C0 1/4 ; décisions de l'utilisateur, sans relecture | **oui** (2026-12-14) |
| v3.3 | 2026-12-15 | C0 décisions (3) et (6) : P = 16 ; designs d'attention de groupe et de tête multi-niveaux ; P = 8, biais parent/enfant et cadences en points ouverts ; E9 « à P = 16 » ; E6b : MinT heuristique et estimation ; proposition d'estimation MinT au §4 | Décisions de l'utilisateur, sans relecture ; estimation MinT en attente de validation | **oui** (2026-12-15) |
| v3.4 | 2026-12-15 | Estimation MinT validée (normalisation par pas, sensibilités λ sur 31 vecteurs et WLS diagonale, robustesse de E6b) ; éléments de la cartographie et règle de reproductibilité torch ajoutés aux inputs de C1 | Décisions de l'utilisateur, sans relecture ; sous réserve de la vérification de l'estimateur | **oui** (2026-12-15) |
| v3.5 | 2026-12-15 | Clôture de C0 : liste B (Moirai 2.0 et TTM-r2 retirés, Chronos-3-tiny ajouté et placé dans l'ordre de coupe après Toto-313m) ; licences ; précisions MinT (pas de centrage, s1 = médiane des λ_h, plancher journalisé, extension maison) ; réglages B à déclarer en C2 ; test de padding Toto, chargement Chronos et choix torch pur / Transformers dans les inputs de C1 ; TiRex-2 et TTM en points ouverts | Décisions de l'utilisateur, sans relecture | **oui** (2026-12-15) |
| v3.6 | 2026-12-15 | Ordre de coupe de B corrigé (Toto-313m groupé, puis TimesFM-3 groupé, puis Chronos-3-tiny groupé ; Chronos-3-tiny univarié jamais coupé) ; test d'indépendance au batch de Chronos-2 et Chronos-3 ajouté à C1 ; torch pur validé sous réserve de l'API du mixin | Décisions de l'utilisateur, sans relecture | **oui** (2026-12-15) |
| v3.7 | 2026-12-15 | §4 « Inférence » : trois niveaux (seeds × postes × blocs de 2 jours, sensibilité à 7 jours), ≥ 5 000 tirages ; §4 « Effet minimal détectable » : porte de C2 sur le WQL à α = 5 %, MDE à α/2 sur le MASE pour C3 (ii) rapporté sans être une porte ; spec C1 validée | Réponses de l'utilisateur à `/spec` C1, sans relecture | **oui** (2026-12-15) |

## Annexe A — Demande d'origine

> imaginons que j'aimerais créer une architecture transformer vierge, qui servirait de base pour un TSFM destiné à la prévision énergétique multi-échelle (éventuellement hiérarchique et avec de l'apprentissage multi-tâches entre les différents niveaux d'aggrégation si cela est pertinent : sous-comptage, bâtiment, poste/transformateur) à court-terme, et en parcourant la littérature et à partir d'un benchmark de modèles existants que l'on pourrait faire (Chronos 2, Times-FM 3, Toto et autres pertinents) d'identifier les éléments d'architecture les plus pertinents dans ce but (decoder-only, encoder-decoder, attention temporelle, attention de groupe...), le tout évidemment en s'appuyant sur une méthodologie scientifique rigoureuse et précise avec notamment :
>
> 1. La littérature, surtout les études d'ablation publiées par les auteurs eux-mêmes. Ce sont les seules à isoler un choix à budget égal.
> 2. Le benchmark zero-shot des modèles existants. Il sert de référence et d'objectif à atteindre, pas de preuve causale.
> 3. Des ablations contrôlées de ton propre squelette, entraîné from scratch avec données, budget et taille fixés, où l'on fait varier un seul axe à la fois.
>
> J'aimerais également un avis sur la pertinence et le réalisme d'une telle approche d'un point de vue méthodologique notamment

## Annexe B — Corrections et réponses de l'utilisateur (2e message, résumé fidèle)

Contenu intégré aux §1, §3 et §4. Points saillants :
- §0 Contexte : TSFM « Tiny » (AI.Grids, Pipeline B), spécialiste de 1 à 10 M ; dimensionnement traité dans une étude
  séparée ultérieure ; consommation au pas horaire ou de 30 min, horizon de 12 h à 1 semaine ; trajectoire multi-échelle →
  multi-tâches ENR → multimodal ; DR et météo intégrés plus tard sans refonte ; jumeau MLP-Mixer (TTM) avec le même
  tokeniseur, la même tête et la même loss.
- Corrections : M1 à M10 acceptées ou complétées comme au §3 ; ajout du journal de runs.
- Réponses 1 à 8 : comme au §4. L'utilisateur relira en priorité : le dimensionnement de la hiérarchie (Q2a), la
  définition de l'axe (a) après C0, et le traitement des quantiles dans la réconciliation (M6).
