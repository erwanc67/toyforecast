# Transfert vers le projet B : décisions et éléments retirés du programme `tsfm-tiny-archi`

- Statut : **brouillon**, en attente de la validation de la révision v4 du plan (complété après le tour 1 de relecture)
- Date : 2026-12-16
- Origine : `programmes/tsfm-tiny-archi/plan.md` v3.7 (commit 3e5ecde) et `specs/c1-socle.md` (même commit)
- Objet : le programme est scindé (révision v4). Le projet A conçoit et livre le squelette ; le **projet B** (dépôt
  séparé) mène le benchmark B et les ablations L → B → A. Cette note archive **telles quelles** les décisions déjà
  prises pour qu'elles soient reprises par le projet B sans être rediscutées. Les extraits ci-dessous sont **copiés
  mécaniquement** du plan et de la spec (aucune reformulation). Les décisions de conception reprises par le projet A
  (patch 16, contexte 336, horizon 48, masque bidirectionnel de référence, design de l'attention de groupe, tête
  multi-niveaux) restent dans le plan A comme valeurs de référence, et sont **aussi recopiées** ici (§3).

## 1. Ce qui est transféré
- Benchmark zero-shot B : liste des modèles, réglages déclarés, ordre de coupe, licences, `cost_probe` de B, test de
  padding de Toto-2.0, test d'indépendance au batch de Chronos-2/3, chargement Chronos (spec C1, T8 et T9 partiels).
- T5 (bootstrap apparié, fonction de décision, Holm, MDE, A/A) et T6 (réconciliation BU et MinT-shrink, sensibilités).
- Cycles C3 à C5 du plan v3.7 et affirmations E2 à E11.
- Notes de C0 utiles à B : `notes/tsfm-fiches-modeles-B.md`, `notes/mint-shrink-estimateur.md` (et, pour le contexte,
  `notes/tsfm-masque-decodage.md`, `notes/tsfm-groupe-hierarchique.md`, qui restent aussi la base de conception de A).

## 2. Corrections méthodologiques et arbitrages P1 à P10 (plan v3.7, §3, verbatim)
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

## 3. Inputs validés pertinents pour B (plan v3.7, §4, verbatim)
| Rubrique | Valeur | Source |
|---|---|---|
| Usage des splits (P5) | val-A : LR et résidus MinT ; val-B : toutes les décisions ; test : une seule lecture, en fin de C5 | P5 |
| Estimation MinT (C0) | **Validée par l'utilisateur (2026-12-15), sous réserve de la vérification de l'estimateur en C0 3/4.** Résidus de la médiane (y − q0,5) de **chaque bras et chaque seed**, sur val-A (31 origines à 00:00 × 48 pas), vecteurs de 372 séries. **Normalisation par pas** : avant regroupement, les résidus du pas h sont divisés par leur échelle k̂_h = RMS des résidus sur toutes les séries et toutes les origines à ce pas (un scalaire par h), ce qui applique W_h = k_h·W de façon cohérente et évite que les pas lointains dominent. **Regroupement des 48 pas** (31 × 48 = 1 488 vecteurs normalisés) → une seule matrice W par bras et par seed, la matrice de réconciliation étant invariante à k_h. **Corrélation entre pas** : taille effective entre 31 et 1 488, intensité de shrinkage probablement sous-estimée (déclaré dans E6b). Estimation par horizon écartée (31 vecteurs pour 372 séries). **Sensibilités, hors décision et sans correction de Holm supplémentaire** : (s1) λ estimé sur 31 vecteurs indépendants (un par origine) au lieu des 1 488 ; (s2) WLS à W diagonale (variances seules) ; (s3) estimation par tranche de 16 pas. Si le verdict de E6b diffère entre MinT-shrink et (s1) ou (s2), il est **rapporté comme non robuste**. **Précisions validées après vérification de l'estimateur (2026-12-15, `notes/mint-shrink-estimateur.md`)** : λ de Schäfer-Strimmer, cible diagonale, borné à [0, 1] (comme hts, fabletools, Nixtla) ; **pas de centrage des résidus** (moments bruts, division par n), ni pour MinT ni pour la sensibilité WLS (comme hts, fabletools, FoReco ; Nixtla centre) ; s1 = **médiane des 48 λ_h**, chaque λ_h calculé sur les 31 vecteurs indépendants du pas h, puis W = λ·diag(Ŝ) + (1 − λ)·Ŝ avec Ŝ sur les 1 488 vecteurs ; **contrôle de définie positivité** avec plancher de diagonale déclaré, **nombre d'activations du plancher journalisé par bras et par seed**. La normalisation par pas et le regroupement des horizons sont une **extension maison** (aucune référence ne le fait). Toute divergence entre cette procédure et une implémentation de référence (papier, Nixtla, hts / fable) est signalée à l'utilisateur | utilisateur (C0) |
| Frontières des splits | **origine + horizon ≤ fin du split** : aucune cible ne déborde dans le split suivant (fenêtres d'entraînement dans le train, sweep LR et résidus MinT dans val-A, décisions dans val-B, rapport dans le test). Le contexte peut remonter dans les splits précédents (passé connu) | relecture tour 2 |
| Origines (P7) | val-A : 1 par jour à 00:00 (sweep LR, résidus MinT). 4 par jour (00:00, 06:00, 12:00, 18:00) sur val-B et test, identiques pour tous les modèles. Pour B : **sous-ensemble fixe** (1 origine par jour à 00:00) sur val-B et sur le test ; les modèles A y sont aussi scorés pour la comparaison avec B (les décisions A restent prises sur les 4 origines/jour) | P7 |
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
| Benchmark B | **Liste confirmée en C0 (2026-12-15)** : Chronos-2, **Chronos-3-tiny** (≈ 24,7 M, `amazon/chronos-3-tiny`, mode texte non utilisé), TimesFM-3, Toto-2.0 (4m, 22m, 313m), TiRex si son coût CPU est raisonnable. Plus J-1, J-7, squelette de référence (en domaine) et LightGBM à lags (en domaine). Chronos-2, Chronos-3, TimesFM-3 et Toto en mode univarié **et** groupé par sous-arbre. **Retirés** : Moirai 2.0 (non installable sous Python 3.13) ; TTM-r2 (pas de contexte 336, donc information inégale, et pas de quantiles en zero-shot), qui reviendra avec le jumeau MLP-Mixer, hors de ce programme. Toto-2.0-4m reste le repère de taille comparable | utilisateur (C0) |
| Contexte des TSFM | 336 pas pour tous (comparaison à information égale) ; si 336 n'est pas multiple de la taille de patch d'un modèle, padding à gauche selon la convention du modèle, documenté par modèle | relecture tour 2 |
| Ordre de coupe (si budget) | **B est réduit avant toute ablation** (B est une référence non causale). 1. Sous-échantillon d'origines (ex. 1 jour sur 2) pour TimesFM-3 et Toto-313m : ces modèles sont comparés sur ce sous-échantillon, où **tous** les autres modèles sont aussi scorés ; 2. retrait de Toto-313m groupé, puis de TimesFM-3 groupé, puis de **Chronos-3-tiny groupé** ; 3. retrait de TiRex. **Chronos-3-tiny en mode univarié n'est jamais coupé** (modèle le moins coûteux de B, référence actuelle de la famille Chronos). Ensuite seulement : 2×2, puis contrôle ×2 tokens limité à l'axe (c). C3 et C4 ne sont jamais réduits pour faire place à B | utilisateur + relecture |
| Contamination | Nulle par construction (synthétique). TSFMAudit pour le réel | utilisateur |
| Licences | Vérifiées en C0 (`notes/tsfm-fiches-modeles-B.md`). TimesFM-3 : poids sous TimesFM Non-Commercial License v1.0, usage recherche autorisé, **ni redistribution des poids ou d'un dérivé (fine-tuning compris), ni production** : poids gardés dans un cache hors dépôt, jamais versionnés ni publiés. Chronos-2, Chronos-3, Toto-2.0 : Apache-2.0 ; TiRex : NXAI Community License ; LightGBM : MIT | utilisateur + C0 |

| Cadre | Bac à sable : synthétique, CPU local, plan transposable. Jean Zay réservé à la suite. Aucune donnée confidentielle | utilisateur |
| Hiérarchie | Poste → bâtiment → {sous-compteurs + 1 nœud résidu « non sous-compté »}, avec des sommes exactes. **≥ 8 postes**. **Option A retenue** : 12 postes × 6 bâtiments × (3 + 1) = **372 séries**. L'option B (8 × 12 × 4 = 488) n'est plus à implémenter, sauf si le coût mesuré en C1 rend A impraticable (alors `/programme réviser`) | utilisateur |
| Hétérogénéité | Profils résidentiel et tertiaire ; thermosensibilité via une température synthétique, générée et stockée mais **non fournie** aux modèles | utilisateur |
| Période, splits (P6) | 2025-05-01 + 730 j ; train / val-A / val-B / test contigus, dates au §3 P6 ; identiques pour toutes les séries | P6 |
| Multi-échelle | Spatiale seulement, pas de 30 min | utilisateur |
| Contexte / horizon | 336 / 48, figés et repris par l'étude de dimensionnement ; horizon d'une semaine reporté (limite) | utilisateur |
| Axe (a) (C0) | Masque causal vs bidirectionnel ; **référence : bidirectionnel** ; décodage fixé en une passe avec tokens futurs masqués ; seules les positions futures sont supervisées dans les deux bras (objectif et supervision fixés) | utilisateur (C0) |
| Taille de patch | **P = 16** en entrée et en sortie, dans tous les bras (21 patchs de contexte, 3 patchs de sortie ; valeur de Chronos-2). Contrôle de robustesse à P = 8 **non retenu** (point ouvert, §7) | utilisateur (C0, 2026-12-15) |
| Attention de groupe (C0) | Design Chronos-2 : masque 2D construit à partir d'un `group_id` ; alternance attention temporelle / attention de groupe **à chaque bloc** ; RoPE dans le temps seulement, aucun encodage de position dans le groupe ; groupes de tailles hétérogènes dans un même batch ; l'attention de groupe s'applique aussi aux patchs futurs masqués. Groupes du plan inchangés (C4). **Limites déclarées** : biais d'attention parent/enfant et autres cadences (Toto 11:1, Toto 2.0 en dernière couche) hors périmètre | utilisateur (C0) |
| Tête multi-niveaux (C0) | Plongement de niveau additif sur les tokens ; normalisation par instance sur le contexte seul ; pinball 9 quantiles. Pondération P4 **déclarée comme condition** (aucune comparaison contrôlée publiée) | utilisateur (C0) |
| Sortie | 9 quantiles (0,1 … 0,9) ; médiane = q0,5 | utilisateur |
| Covariables | Aucune. Canal de covariables futures connues présent et désactivé. Encodages calendaires identiques dans tous les bras | utilisateur |
| Fixés dans tous les bras | Patchs, normalisation par instance, tête quantile, loss pinball, calendaire, contexte et horizon, **batchs construits par sous-arbre de poste dès la référence C2** (même échantillonnage pour tous les bras de C3 à C5) | utilisateur + relecture |
| Stratégie de référence | Multi-tâches (un modèle pour tous les niveaux, plongement de niveau, P4). Elle sert directement de bras 3 en C3 | relecture |
| Calcul | CPU local, device paramétrable ; ≈ 5 min visé, 10 min au maximum par run ; plafond du programme ≈ 10 h ; chaque lot est soumis avec une estimation mesurée | utilisateur |
| Dépendances | Extra `[tsfm]` (torch CPU, paquets des modèles, lightgbm), environnement séparé si nécessaire ; smoke run sans torch | utilisateur |
| Journal (P9) | `experiments/runs.csv` (une ligne par run, runner seul) | P9 |
| Axes (priorité) | (c) > (b) > (a). Patching et loss fixés | utilisateur |

### 3bis. Conditions D (plan v3.7, §5, verbatim)
Condition commune à tous les E de niveau A, dite « conditions D » : ≈ 2 M de paramètres, corpus synthétique D (hiérarchie
retenue en C1), contexte 336, horizon 48, ratio tokens/paramètres déclaré, décision sur val-B, chiffres rapportés sur le
test, **conclusions valables pour la saison de chauffe** (val-B et test en chauffe, P6). L'extrapolation au-dessus de ≈ 2 M
n'est pas couverte (contrôle ×4 : point ouvert, P1).

## 4. Affirmations E2 à E11 (plan v3.7, §5, verbatim)
| # | Affirmation visée | Niveau | Cycle | Statut | Preuve |
|---|---|---|---|---|---|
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

## 5. Cycles transférés (plan v3.7, §6, verbatim)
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

## 6. Décisions de la spec C1 reprises par B (verbatim)
### 6.1 Questions et réponses de la spec (dont H14, H15, tolérances torch, extra, marqueur)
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

**Conséquence pour le plan.** Les réponses 1 et 6 modifient la ligne « Inférence » du §4 du plan (seeds puis blocs de
7 jours, 2 000 tirages) et la ligne « Effet minimal détectable » (α = 5 %). La mise à jour du plan (v3.7) est faite par
`/programme` après la validation de cette spec, avec votre accord. Les points de raccord H14 et H15 sont tranchés (ligne 7).

### 6.2 Origines et blocs (H11 à H16)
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

### 6.3 Réconciliation (H20, H21)
**Réconciliation** (§4 « Estimation MinT », validé)
- **H20 — Plancher de diagonale.** Avant le contrôle de définie positivité, chaque entrée diagonale de W est planchée
  à 2e-8 (même valeur que Nixtla ; les résidus sont normalisés par pas, de RMS ≈ 1). Le nombre d'activations est
  journalisé. Si la décomposition de Cholesky échoue malgré tout, l'appel lève une erreur explicite, sans ridge
  silencieux.
- **H21 — Sensibilité s3.** Trois tranches h ∈ [1, 16], [17, 32], [33, 48], chacune avec sa propre W estimée sur
  31 × 16 = 496 vecteurs et appliquée à ses seuls pas.

### 6.4 Versions épinglées (H22, vérifiées sur PyPI le 2026-12-15)
- **H22 — Versions épinglées dans `[tsfm]`** (vérifiées sur PyPI le 2026-12-15) : `torch==2.15.0` (roue CPU,
  `--index-url https://download.pytorch.org/whl/cpu`, hôte joignable), `huggingface_hub==2.7.0`, `safetensors==0.8.0`,
  `chronos-forecasting==3.0.0` (exige `torch>=2.7,<3`, `transformers>=5,<6`), `toto-2==2.0.0`, `timesfm[torch]==3.0.2`,
  `lightgbm==4.7.0`. La résolution conjointe n'est **pas encore testée** ; repli `[bench]` en cas de conflit
  (réponse 2).

### 6.5 Tâches retirées de la spec C1 (verbatim)
### T5 — Bootstrap, fonction de décision, MDE, Holm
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

### T6 — Réconciliation sur la médiane : BU, MinT-shrink, sensibilités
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

### T9 — `cost_probe`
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

## 7. Écarts introduits par la v4 (à lire avant de reprendre C2 à C5 de v3.7)
- **Covariables** : le squelette de A a un canal de covariables obligatoire (désactivable). Les cycles C3 à C5 de
  v3.7 et les conditions D supposaient « Covariables : aucune ». Défaut proposé (Q-v4-10 de la proposition v4) : le
  canal reste **désactivé** dans les ablations reprises par B, sauf décision contraire de B.
- **Taille** : A couvre 1 à 10 M (préréglages 1, 2, 4 et 8 M) ; les affirmations E6 à E10 restent conditionnées à
  ≈ 2 M (contrôle à ≈ 1 M).
- **LR** : A entraîne la référence et les options au LR fixé par le dossier de conception, **sans sweep** ; le sweep de
  3 LR sur val-A (M3, C2, C3) reste à la charge de B.
- **Découpage du C2 de v3.7** : A garde le squelette de référence, ses tests et une vérification de fonctionnement
  (WQL relatif à J-7 < 1 sur **val-A**, 3 seeds, aucune sélection). B reprend le sweep de LR, les 5 seeds, la courbe
  d'apprentissage (P8), le test A/A et le MDE, le test de non-fuite au sens du C2, et tout le benchmark B.
- **Splits** : A ne lit ni val-B ni le test du corpus D ; ils restent intacts pour B (proposition v4, Q-v4-4).
- **Schéma et `runs.csv`** : B consomme le schéma canonique de A (version semver) et le format `runs.csv` v1 (métriques
  au format long dans `runs_metrics.csv`), au lieu des colonnes par niveau de la spec C1 (T7).
- **NRMSE** : retiré de A (proposition v4, Q-v4-6), à réimplémenter dans B si E2 à E5 l'utilisent.

## 8. Points ouverts transmis
- Contrôle ×4 (≈ 8 M) sur Jean Zay ; TiRex-2 ; TTM avec le jumeau MLP-Mixer ; robustesse de l'axe (a) à P = 8 ;
  biais d'attention parent/enfant ; horizon d'une semaine ; saisons hors chauffe ; réconciliation probabiliste ;
  données réelles (EXPESIGNO, BuildingElectricity, OPSD, Liander 2024) avec TSFMAudit pour la contamination.
- R n'était pas disponible dans le conteneur cloud : l'oracle `hts` a été remplacé par le repli « propriétés + oracle
  Nixtla » (spec C1, T6-CA3). Aucune implémentation T5/T6 n'a été écrite.
- `chronos-forecasting` 3.0.0, `toto-2` 2.0.0 et `timesfm[torch]` 3.0.2 n'ont **jamais été installés** ensemble :
  la résolution conjointe sous Python 3.13 reste à tester.
