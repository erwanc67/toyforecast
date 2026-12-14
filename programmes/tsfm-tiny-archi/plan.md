# Programme : Architecture d'un squelette transformer pour un TSFM énergie léger et multi-échelle (rodage « Tiny »)

- Slug : `tsfm-tiny-archi` · Statut : brouillon
- Créé le : 2026-12-14 · Dernière mise à jour : 2026-12-14
- Demande d'origine : annexe A (première demande) et annexe B (corrections et réponses de l'utilisateur), recopiées telles quelles

## 1. Objectif et livrables

**Objectif.** Figer, par une méthode L → B → A, l'architecture d'un squelette transformer léger (environ 2 M de paramètres)
pour la prévision court terme de consommation à plusieurs niveaux d'agrégation spatiale (sous-compteur / résidu →
bâtiment → poste). Le dépôt sert de bac à sable : données synthétiques, CPU local. Le plan est écrit pour être transposé
au TSFM « Tiny » (AI.Grids, Pipeline B de la thèse) sur données réelles et sur Jean Zay.

Le programme **ne traite pas** le dimensionnement : la taille finale sera fixée par une étude séparée qui viendra après,
à architecture, horizon (48) et contexte (336) figés ici. Le programme ne produit **aucune** affirmation sur
« l'architecture d'un TSFM généraliste ». Toutes les affirmations A sont conditionnelles à l'échelle (≈ 2 M, contrôle
à 0,5 M) et au corpus synthétique D.

**Exigences d'architecture qui guident tous les cycles** (contexte, annexe B §0) :
- **Backbone interchangeable** : tokenisation (patchs + normalisation par instance + encodages calendaires), tête
  quantile (9 quantiles) et loss (pinball) sont communes. Le backbone est un module remplaçable, pour qu'un jumeau
  MLP-Mixer (type TTM) suive la même méthodologie plus tard.
- **Canal de covariables futures connues** présent mais désactivé (DR, météo, plus tard), pour qu'on puisse les ajouter
  sans refonte.
- **Device paramétrable** : le code ne suppose rien du matériel, pour pouvoir passer sur GPU sans modification.
- **Trajectoire** : multi-échelle (ici), puis multi-tâches ENR, puis multimodal (hors de ce plan). Le choix de l'axe (c)
  doit rester extensible à des tâches hétérogènes.

**Livrables**
1. `notes/` : note de littérature qui classe les ablations publiées par force de preuve. Elle définit aussi
   précisément l'axe (a).
2. Générateur hiérarchique synthétique, protocole d'évaluation (métriques par niveau, bootstrap par blocs, cohérence),
   réconciliation sur la médiane, et **journal de runs** réutilisable par l'étude de dimensionnement.
3. Squelette de référence et benchmark B (zero-shot et références en domaine).
4. Trois ablations A (axes c, b, a), le 2×2 conditionnel (c × b) et un contrôle d'échelle sur l'axe gagnant.
5. Un rapport de synthèse par cycle (`/analyse`) et une décision finale : la configuration d'architecture figée pour
   l'étude de dimensionnement.

## 2. Questions de recherche
- **Q1 (L)** : que disent les ablations publiées par les auteurs (Chronos-2, TimesFM-3, Toto-2.0, Moirai 2.0, TiRex,
  TTM-r2, et les travaux de prévision hiérarchique neuronale) sur les points suivants : masque causal ou bidirectionnel,
  décodage autorégressif ou en une passe, attention de groupe ou inter-séries, apprentissage conjoint de plusieurs
  niveaux d'agrégation ? Pour chacune : un seul facteur varie-t-il, à budget égal, à quelle échelle ?
- **Q2 (B)** : sur notre corpus synthétique hiérarchique, en zero-shot, quels scores atteignent les TSFM existants
  à chaque niveau, en mode univarié et en mode groupé par sous-arbre ? Comment se placent-ils par rapport à des
  références entraînées en domaine (squelette, LightGBM) et à des modèles pré-entraînés de taille comparable ?
- **Q3 (A, axe c)** : à budget total égal, un modèle multi-tâches unique pour tous les niveaux fait-il mieux qu'un
  modèle par niveau, avec ou sans réconciliation a posteriori sur la médiane ?
- **Q4 (A, axe b)** : à budget égal, ajouter à l'attention temporelle une attention de groupe (groupe = sous-arbre)
  améliore-t-il les prévisions ? Si (b) et (c) passent tous deux le seuil, y a-t-il une interaction (2×2) ?
- **Q5 (A, axe a)** : sur le facteur désigné par C0 (masque causal ou bidirectionnel, **ou** décodage AR ou une passe,
  l'autre restant fixé), y a-t-il un effet à budget égal ?
- **Q6 (A, M1)** : l'effet de l'axe gagnant se maintient-il quand on divise la taille du squelette par 4 ?

## 3. Corrections méthodologiques
| # | Problème relevé | Correction proposée | Décision de l'utilisateur |
|---|---|---|---|
| M1 | Les conclusions d'ablation dépendent de l'échelle | Affirmations A conditionnelles (« à S paramètres, sur D ») ; l'axe gagnant est recomparé à une 2e taille | Acceptée. Volume de données fixe. Toto-2.0 (4 M → 2,5 Md, une recette) sert de repère d'échelle en L. **Voir P1** (2e taille = ÷4 plutôt que ×4, pour le budget CPU) |
| M2 | Aucun critère de décision | Critère fixé avant tout run (§4, ligne « Critère ») | Acceptée |
| M3 | « Budget égal » non défini | Paramètres égaux (±5 %) et mêmes tokens d'entraînement ; FLOPs rapportés ; contrôle à FLOPs égaux si l'écart dépasse 20 % | Acceptée, avec un ajout : budget de réglage identique par bras (sweep LR à 3 valeurs, sélection sur la validation, seed fixe), puis 5 seeds sur le meilleur LR |
| M3+ | Ajout de l'utilisateur | **Journal de runs** unique : config, nombre de paramètres, tokens vus, FLOPs, temps réel, matériel, seed, métriques par niveau ; format repris tel quel par l'étude de dimensionnement | Ajout de l'utilisateur |
| M4 | Zero-shot et entraînement en domaine mélangés | B est un repère, pas une course. Les deux protocoles sont rapportés côte à côte sans être mélangés. Références en domaine au même budget | Acceptée, avec un ajout : zero-shot de taille comparable (Toto-2.0-4m/22m, TTM-r2 ≈ 1 M), pour séparer l'effet du pré-entraînement de celui de la taille |
| M5 | Contamination des corpus de pré-entraînement | Test principal sur données synthétiques, non contaminées par construction | Acceptée. Tout jeu réel futur passera par TSFMAudit |
| M6 | Pas de baseline de réconciliation | Trois bras : par niveau / par niveau + réconciliation / multi-tâches ; mesure de cohérence | Acceptée, point central. Réconciliation (BU, MinT) et cohérence ‖S·ŷ_bas − ŷ_agrégé‖ normalisée **sur la médiane** ; réconciliation probabiliste hors périmètre. **Voir P2** (conséquence sur la métrique de décision de l'axe c) |
| M7 | L'approche OFAT ignore les interactions | Un 2×2 conditionnel attention de groupe × multi-tâches | Acceptée |
| M8 | Puissance statistique | 5 seeds, test apparié | Acceptée. Bootstrap apparié **par blocs de jours contigus** |
| M9 | Versions des modèles incertaines | C0 vérifie | Correction de l'utilisateur : TimesFM-3 existe (Google Research, 31/08/2026, 330 M, decoder-only, multivarié, covariables passées et futures connues, poids sous licence non commerciale, à signaler). Toto-2.0 (Datadog, mai 2026, 4 M → 2,5 Md). C0 revérifie licences et versions |
| M10 | Dépendances hors règles (numpy/pandas) | Extra optionnel `[tsfm]` ; smoke run sans torch | Acceptée. toto2 exige Python ≥ 3.12 (environnement actuel : 3.13) ; environnement séparé si un paquet l'impose |
| **P1** | *Nouveau, issu de la planification.* Une 2e taille ×4 (≈ 8 M) coûte environ 4× plus de calcul par run, et dépasse la règle des 10 min par run et le plafond de 10 h | Faire le contrôle d'échelle **vers le bas** (≈ 0,5 M, ÷4) en local. Le contrôle ×4 vers le haut est reporté sur Jean Zay avec l'étude de dimensionnement | **À décider** |
| **P2** | *Nouveau, issu de M6.* La métrique principale (WQL) n'est pas définie pour le bras « + réconciliation », qui ne produit qu'une médiane cohérente | Axe c : décision à trois bras sur le **MASE de la médiane** (et la cohérence). Le WQL départage seulement « par niveau » et « multi-tâches ». Une translation des quantiles par le delta de réconciliation peut être rapportée à titre **exploratoire**, sans servir à décider | **À décider** |
| **P3** | *Nouveau.* Les axes b et c sont testés avec le facteur (a) fixé à sa valeur de référence. Leurs résultats sont donc conditionnels à ce choix, et l'ordre de priorité c > b > a l'impose | Valeur de référence de (a) fixée en C0 à partir de L. La conditionnalité est écrite dans toutes les affirmations de C3 et C4 | **À décider** (proposition : référence bidirectionnelle à une passe, type Chronos-2 ; c'est la plus simple et elle évite l'accumulation d'erreur AR — à confirmer par C0) |
| **P4** | *Nouveau.* Avec un modèle multi-tâches, la pondération des niveaux dans la loss peut favoriser un bras | Pondération fixée et déclarée : moyenne des losses moyennes par niveau (poids égal par niveau, séries normalisées par instance). Non réglée | **À décider** |

## 4. Inputs validés
Ces réponses et valeurs par défaut sont réutilisées par `/spec` : ne pas reposer ces questions.

| Rubrique | Valeur | Source |
|---|---|---|
| Cadre | Bac à sable : synthétique, CPU local. Plan transposable à la thèse. Jean Zay réservé à la suite. Aucune donnée réelle confidentielle | utilisateur |
| Hiérarchie | Arbre poste → bâtiment → {sous-compteurs + 1 nœud « non sous-compté » (résidu)}, avec des sommes exactes. **≥ 8 postes** (Q2a). Proposition de dimensionnement à valider en C1 : **12 postes × 6 bâtiments × (3 sous-compteurs + 1 résidu)** = 12 + 72 + 288 = **372 séries** | utilisateur (≥ 8) / proposition (12×6×4) |
| Hétérogénéité | Profils résidentiel et tertiaire ; thermosensibilité pilotée par une température synthétique (générée et stockée, **non fournie** aux modèles dans ce plan) | utilisateur |
| Période | 730 jours au pas de 30 min (2 ans, pour couvrir deux saisons de chauffe) | proposition (C1) |
| Split | Temporel contigu 70 / 15 / 15 (≈ 511 / 110 / 110 jours), identique pour toutes les séries | défaut accepté |
| Multi-échelle | Spatiale seulement, pas de 30 min. Multi-résolution temporelle reportée | utilisateur |
| Contexte / horizon | 336 / 48 pas, figés ici et repris dans l'étude de dimensionnement. Horizon d'une semaine reporté (limite déclarée) | utilisateur |
| Origines d'évaluation | Une par jour de test, à heure fixe (00:00), identiques pour tous les modèles. Sous-ensemble fixe pour B si le coût CPU l'impose (ex. 1 jour sur 4) ; les modèles A sont alors aussi scorés sur ce sous-ensemble pour la comparaison avec B | proposition |
| Sortie | 9 quantiles (0,1 … 0,9) ; médiane = quantile 0,5 | utilisateur |
| Covariables | Aucune dans ce plan (DR exclue). Canal de covariables futures connues présent mais désactivé. Encodages calendaires identiques dans tous les bras | utilisateur |
| Fixés dans tous les bras | Tokenisation par patchs, normalisation par instance (contexte seul), tête quantile, loss pinball, encodages calendaires, contexte et horizon | utilisateur |
| Métrique principale | WQL/CRPS, normalisé par le naïf J-7 série par série, agrégé par moyenne géométrique par niveau, puis entre niveaux (poids égal par niveau) | défaut accepté |
| Métriques secondaires | MASE, NRMSE (continuité avec les travaux antérieurs) ; cohérence sur la médiane | utilisateur |
| **Critère** | Option retenue si : gain ≥ 2 % sur l'agrégat **et** IC à 95 % (bootstrap apparié par blocs de jours contigus) qui exclut 0 **et** aucun niveau dégradé de plus de 2 % (évalué avec IC, même bootstrap) **et** FLOPs ≤ +20 %. Sinon : « non concluant » ou « rejeté », rapporté comme tel | défaut accepté + utilisateur |
| Seeds | 5 seeds sur le meilleur LR ; sweep LR à 3 valeurs, seed fixe, sélection sur la validation | utilisateur |
| Budget égal | Paramètres ±5 %, mêmes tokens d'entraînement, FLOPs rapportés (contrôle à FLOPs égaux si écart > 20 %) | M3 |
| Taille | Squelette de référence ≈ 2 M ; contrôle d'échelle à ≈ 0,5 M (P1) | utilisateur / P1 |
| Calcul | CPU local, device paramétrable. Viser ≈ 5 min par run d'ablation, plafond 10 min. Plafond du programme ≈ 10 h CPU. Chaque lot est soumis à l'utilisateur avec une estimation | utilisateur |
| Dépendances | Extra optionnel `[tsfm]` (torch CPU, paquets des modèles, lightgbm) ; environnement séparé si nécessaire. Smoke run sans torch | utilisateur |
| Axes (priorité) | (c) > (b) > (a). Patching et loss fixés | utilisateur |
| Benchmark B | Chronos-2, TimesFM-3, Toto-2.0 (4m, 22m, 313m), TTM-r2 ; Moirai 2.0 et TiRex si coût CPU raisonnable. Plus J-1, J-7, squelette en domaine, LightGBM à lags (en domaine). Chronos-2, TimesFM-3 et Toto en mode univarié **et** groupé par sous-arbre | utilisateur |
| Contamination | Synthétique : nulle par construction. Pour les jeux réels futurs : TSFMAudit | utilisateur |
| Licences | Les poids TimesFM-3 sont non commerciaux, ce qui va pour la recherche et doit être signalé. Les autres sont vérifiés en C0 | utilisateur |

## 5. Matrice de preuves
| # | Affirmation visée | Niveau exigé | Cycle | Statut | Preuve |
|---|---|---|---|---|---|
| E1 | « Les auteurs de M rapportent que [masque bidirectionnel / décodage une passe / attention de groupe / apprentissage multi-niveaux] aide, [à budget égal ou non], à l'échelle S » — une ligne par élément | L | C0 | à faire | |
| E2 | « Le modèle M obtient, en zero-shot, un WQL relatif à J-7 de X au niveau k sur le corpus synthétique D » | B | C2 | à faire | |
| E3 | « Dans la famille Toto-2.0 (une seule recette), le score zero-shot évolue ainsi de 4m à 313m sur D » — comparaison de systèmes, sans attribution à la taille seule hors de cette famille | B | C2 | à faire | |
| E4 | « En mode groupé par sous-arbre, le modèle M obtient X contre Y en univarié » — indice externe sur l'axe b, **sans valeur causale** pour notre architecture | B | C2 | à faire | |
| E5 | « Le squelette de référence (≈ 2 M, en domaine) obtient X, contre Y pour les TSFM zero-shot et Z pour LightGBM » — protocoles distincts, rapportés côte à côte | B | C2 | à faire | |
| E6 | « À ≈ 2 M de paramètres, sur D, avec (a) à sa valeur de référence, un modèle multi-tâches unique [améliore / n'améliore pas] le MASE de la médiane par rapport à un modèle par niveau, avec ou sans réconciliation (BU, MinT), et donne une cohérence de C » | A | C3 | à faire | |
| E7 | « À ≈ 2 M, sur D, ajouter une attention de groupe (sous-arbre) à l'attention temporelle [améliore / n'améliore pas] le WQL de X % [IC] » | A | C4 | à faire | |
| E8 | « L'effet de l'attention de groupe [dépend / ne dépend pas] de la stratégie hiérarchique (interaction 2×2) » — seulement si E6 et E7 passent le seuil | A | C4 | à faire (conditionnel) | |
| E9 | « À ≈ 2 M, sur D, [facteur désigné en C0] [améliore / n'améliore pas] le WQL » | A | C5 | à faire | |
| E10 | « L'effet de [axe gagnant] se maintient (ou non) à ≈ 0,5 M » — robustesse à l'échelle vers le bas uniquement (P1) | A | C5 | à faire | |
| E11 | « Configuration retenue pour l'étude de dimensionnement : … » — **décision** fondée sur E6–E10, pas une affirmation causale nouvelle ; conditions (échelle, D, horizon 48, contexte 336) écrites | décision | C5 | à faire | |

## 6. Cycles
| Cycle | Objectif (une décision) | Dépend de | Commandes | Budget | Critère de sortie | État |
|---|---|---|---|---|---|---|
| C0 | Valeur de référence et définition de l'axe (a) ; modèles et versions du benchmark B ; design de l'attention de groupe et du multi-tâches | — | /research ×4 | ≈ 2–3 h de travail agents, 0 calcul | Note sourcée ; E1 rempli ; axe (a) défini ; P3 tranché par l'utilisateur | à faire |
| C1 | Socle de données et d'évaluation figé (hiérarchie, split, métriques, bootstrap, réconciliation, journal) | C0 | /spec, /pipeline, /analyse | < 5 min de calcul (smoke runs et baselines) | Tests verts ; sommes exactes vérifiées ; J-1/J-7 scorés à tous les niveaux | à faire |
| C2 | Squelette de référence validé et chiffres cibles B enregistrés | C1 | /spec ×2 (squelette ; benchmark), /pipeline ×2, /analyse | ≈ 3 h CPU (B : ≤ 2,5 h ; référence : ≈ 40 min) | La référence bat J-7 au-delà de l'IC à tous les niveaux ; journal rempli ; E2–E5 obtenus | à faire |
| C3 | Stratégie hiérarchique retenue (axe c) | C2 | /spec, /pipeline, /analyse | ≈ 1,5 h CPU | Critère appliqué ; E6 statué | à faire |
| C4 | Attention de groupe retenue ou non (axe b), plus le 2×2 conditionnel | C3 | /spec, /pipeline, /analyse | ≈ 1,5 h CPU (+ ≈ 1,5 h si 2×2) | E7 statué ; E8 statué ou « non déclenché » | à faire |
| C5 | Axe (a), contrôle d'échelle, architecture figée | C4 | /spec, /pipeline, /analyse | ≈ 1,5 h CPU | E9, E10 statués ; E11 écrit et validé par l'utilisateur | à faire |

### C0 — Cartographie : littérature, modèles, code existant
- Décision attendue : (1) le facteur isolé pour l'axe (a) (masque causal/bidirectionnel **ou** décodage AR/une passe)
  et sa valeur de référence pour C2–C4 (P3) ; (2) liste, versions, licences, besoins Python/CPU des modèles B ;
  (3) designs de référence pour l'attention de groupe et pour la tête multi-niveaux, repris de la littérature.
- Inputs pré-rédigés :
  - `/research Ablations publiées (par les auteurs) sur le masque causal ou bidirectionnel et sur le décodage autorégressif ou en une passe dans les TSFM (Chronos-2, TimesFM-3, Toto-2.0, Moirai 2.0, TiRex, Sundial, TTM-r2) : pour chaque ablation, facteur varié, ce qui est fixé (taille, données, budget), échelle, métrique et gain chiffré ; classer en « ablation à un facteur à budget égal » / « ablation partielle » / « comparaison de systèmes ». Conclure : lequel des deux facteurs est le moins couvert et le plus plausible pour un modèle de 1 à 10 M, et proposer la valeur de référence de l'autre.`
  - `/research Attention de groupe / inter-séries dans les TSFM (group attention de Chronos-2, attention multivariée de Toto, alternatives) et prévision hiérarchique neuronale (apprentissage conjoint multi-niveaux, réconciliation de bout en bout, réconciliation BU/MinT sur la médiane et ses limites pour les quantiles) : ablations publiées, conditions, gains ; design précis à reproduire (définition du groupe, masques, coût en FLOPs).`
  - `/research Fiche technique de chaque modèle du benchmark B (Chronos-2, TimesFM-3, Toto-2.0 4m/22m/313m, TTM-r2, Moirai 2.0, TiRex) : version et date exacte, nombre de paramètres, licence des poids, paquet et version Python requise, support CPU, sortie (quantiles, échantillons, point), mode multivarié ou groupé disponible et comment l'appeler, longueur de contexte maximale. Plus LightGBM (quantile objective). Marquer « à vérifier » ce qui n'est pas confirmé par une source officielle.`
  - `/research Cartographie du dépôt toyforecast : ce qui est réutilisable pour un générateur hiérarchique, des métriques par niveau, un runner étendu à des modèles torch et un journal de runs (data.py, split.py, metrics.py, benchmark.py, run_experiment.py, registry.csv).`
- Critère de sortie : une ou plusieurs notes dans `notes/` dont chaque affirmation est sourcée ou marquée « à vérifier » ;
  E1 rempli élément par élément avec sa classe de preuve ; proposition écrite pour l'axe (a), validée par l'utilisateur ;
  liste B confirmée (un modèle dont la licence ou l'inférence CPU pose problème est retiré, avec la raison).
- Résultat :

### C1 — Socle : hiérarchie synthétique, protocole d'évaluation, réconciliation, journal de runs
- Décision attendue : protocole d'évaluation figé (il ne change plus jusqu'à la fin du programme) et dimensions de la
  hiérarchie arrêtées.
- Inputs pré-rédigés :
  - `/spec` :
    - Générateur hiérarchique synthétique : 12 postes × 6 bâtiments × (3 sous-compteurs + 1 nœud résidu « non
      sous-compté ») = 372 séries ; bâtiment = Σ sous-compteurs + résidu ; poste = Σ bâtiments, avec des sommes exactes
      (test d'égalité à 1e-9 près). 730 jours, pas de 30 min, une seed par génération.
    - Hétérogénéité : profils résidentiel et tertiaire (mélange par poste), thermosensibilité via une température
      synthétique commune avec bruit local ; température stockée mais non exposée aux modèles. DR absente.
    - Matrice de sommation S exposée ; métadonnées (niveau, parent, type de profil) par série.
    - Split temporel contigu 70/15/15, identique pour toutes les séries ; origines d'évaluation quotidiennes à 00:00
      sur le test ; contexte 336, horizon 48 ; sous-ensemble fixe d'origines (1 jour sur 4) défini dès maintenant pour B.
    - Métriques par série puis par niveau : WQL (9 quantiles), MASE et NRMSE sur la médiane, normalisés par J-7 ;
      agrégation par moyenne géométrique par niveau puis entre niveaux (poids égal par niveau).
    - Bootstrap apparié par blocs de jours contigus (taille de bloc à justifier dans la spec, ex. 7 jours) pour l'IC du
      gain agrégé et par niveau ; fonction de décision qui applique le critère de §4 et renvoie
      retenu / rejeté / non concluant.
    - Cohérence : ‖S·ŷ_bas − ŷ_agrégé‖ normalisée (normalisation à préciser dans la spec) sur la médiane, par niveau
      agrégé.
    - Réconciliation sur la médiane : bottom-up et MinT (shrink), covariance estimée sur les **résidus de validation**
      uniquement (aucune fuite du test). Réconciliation probabiliste hors périmètre (M6).
    - Baselines J-1 et J-7 étendues aux 372 séries et à la sortie quantile (quantiles dégénérés = point, documenté).
    - Journal de runs unique (fichier à nommer dans la spec, écrit par le runner seul) : config, hash de config, bras,
      nombre de paramètres, tokens vus (définition à fixer : patchs d'entrée et de sortie traités), FLOPs estimés,
      temps réel, matériel/device, seed, LR, métriques par niveau et agrégées. Format documenté pour être repris par
      l'étude de dimensionnement.
    - Contraintes : numpy/pandas seulement dans ce cycle ; smoke run < 30 s inchangé.
- Critère de sortie : tests verts (sommes exactes, absence de fuite dans les splits et dans MinT, bootstrap
  reproductible) ; J-1 et J-7 scorés sur les 372 séries ; temps de génération et d'évaluation mesurés et compatibles avec
  le budget ; dimensions de la hiérarchie confirmées par l'utilisateur au vu de ces temps.
- Résultat :

### C2 — Squelette de référence et benchmark de référence (B)
- Décision attendue : configuration de référence du squelette figée (point de départ de toutes les ablations), et
  cibles B enregistrées.
- Inputs pré-rédigés :
  - `/spec` (squelette) :
    - Extra `[tsfm]` (torch CPU) ; device paramétrable (`cpu` par défaut, aucun appel spécifique à un matériel).
    - Architecture modulaire : tokeniseur (patchs, normalisation par instance sur le contexte seul, encodages
      calendaires) → backbone interchangeable (interface documentée ; implémentation transformer) → tête quantile
      (9) → loss pinball. Canal de covariables futures connues présent, désactivé, couvert par un test.
    - Valeur de référence de l'axe (a) : celle décidée en C0. Attention temporelle seule (b = off), stratégie
      hiérarchique de référence : multi-tâches **ou** par niveau, à fixer par la spec selon C0 (le C3 compare de
      toute façon les deux).
    - ≈ 2 M de paramètres ; budget de tokens d'entraînement fixé pour viser ≈ 5 min CPU par run ; LR sweep à 3 valeurs
      (seed fixe, sélection sur la validation) puis 5 seeds.
    - Tous les runs passent par le runner et écrivent dans le journal.
    - Contrôle de fuite : un test qui vérifie qu'une perturbation après l'origine ne change pas la prévision.
  - `/spec` (benchmark B) :
    - Zero-shot : liste confirmée en C0 ; Chronos-2, TimesFM-3 et Toto-2.0 en mode univarié et en mode groupé par
      sous-arbre de poste (31 séries) ; Toto-2.0 en 4m, 22m et 313m ; TTM-r2 (sortie ponctuelle : MASE/NRMSE seulement,
      le signaler).
    - En domaine : squelette de référence (repris de la spec précédente) et LightGBM à lags (objectif quantile,
      9 modèles ou équivalent, réglage au même budget : 3 configurations sur la validation).
    - Mêmes origines, contexte 336, horizon 48 ; sous-ensemble 1 jour sur 4 si le coût CPU l'impose (estimation
      préalable obligatoire) ; quantiles extraits de façon uniforme (interpolation documentée si la grille native diffère,
      quantiles empiriques si la sortie est en échantillons).
    - Seeds : les modèles zero-shot déterministes sont lancés une fois (le dire) ; ceux qui échantillonnent, sur 5 seeds.
    - Licences signalées dans le rapport (TimesFM-3 non commercial). Contamination : nulle par construction, à dire.
    - Environnement séparé documenté si un paquet l'exige.
- Critère de sortie : la référence bat J-7 avec un IC qui exclut 0 à chaque niveau (sinon : retour en spec, pas
  d'ablation sur une référence défaillante) ; un gain > 30 % sur LightGBM ou sur le meilleur zero-shot est traité comme
  une fuite possible et investigué ; E2–E5 obtenus et rédigés comme comparaisons de systèmes.
- Résultat :

### C3 — Axe (c) : par niveau / par niveau + réconciliation / multi-tâches
- Décision attendue : stratégie hiérarchique retenue pour la suite.
- Inputs pré-rédigés :
  - `/spec` :
    - Bras 1 « par niveau » : 3 modèles (poste, bâtiment, bas) ; **budget total égal** à celui du bras 3 (paramètres
      totaux ±5 %, tokens totaux égaux, répartis entre niveaux — règle de répartition déclarée).
    - Bras 2 « par niveau + réconciliation » : bras 1 + BU et MinT sur la médiane (aucun entraînement supplémentaire).
    - Bras 3 « multi-tâches » : un modèle pour tous les niveaux (plongement de niveau), loss pondérée selon P4.
    - Le reste est fixé à la référence C2 ((a) de référence, b = off).
    - Décision selon P2 : MASE de la médiane à trois bras (+ cohérence) ; WQL entre bras 1 et 3 ; translation des
      quantiles reconciliés seulement à titre exploratoire.
    - Sweep LR à 3 valeurs par modèle, puis 5 seeds ; estimation ≈ 16 équivalents-runs × 5 min ≈ 1,5 h.
    - Variante de sensibilité « 3 modèles de 2 M chacun » : **non incluse** (elle romprait l'égalité de budget) ;
      à proposer en révision si le résultat est serré.
- Critère de sortie : critère de §4 appliqué, verdict par paire de bras ; E6 rédigé avec ses conditions.
- Résultat :

### C4 — Axe (b) : attention temporelle seule vs temporelle + groupe, 2×2 conditionnel
- Décision attendue : attention de groupe retenue ou non.
- Inputs pré-rédigés :
  - `/spec` :
    - Base : stratégie hiérarchique retenue en C3. Bras « groupe » : attention de groupe sur le sous-arbre (design de C0),
      paramètres égaux ±5 % (profondeur ou largeur ajustée, règle déclarée), mêmes tokens ; FLOPs rapportés et contrôle
      à FLOPs égaux si l'écart dépasse 20 %.
    - Batchs construits par sous-arbre dans **les deux** bras (même échantillonnage des données), pour que seul le
      mécanisme d'attention diffère.
    - 2×2 : si E6 et E7 passent tous deux le seuil, ajouter les deux cellules manquantes (b sur la stratégie non retenue
      en C3) ; estimation +1,5 h, soumise à l'accord de l'utilisateur.
    - Mettre en regard E4 (mode groupé des TSFM) à titre d'indice, sans conclusion causale.
- Critère de sortie : E7 statué ; E8 statué ou « non déclenché » avec la raison.
- Résultat :

### C5 — Axe (a), contrôle d'échelle et architecture figée
- Décision attendue : configuration d'architecture figée pour l'étude de dimensionnement.
- Inputs pré-rédigés :
  - `/spec` :
    - Axe (a) : facteur et alternative définis en C0, l'autre facteur fixé ; base = configuration retenue après C4 ;
      budget égal (M3), 3 LR, 5 seeds.
    - Contrôle d'échelle (M1/P1) : pour l'axe dont l'effet retenu est le plus grand, refaire la comparaison à ≈ 0,5 M,
      même volume de données, même protocole.
    - Synthèse : tableau E6–E10 avec IC ; configuration finale (E11) ; limites (échelle, synthétique, horizon 48 seulement,
      pas de covariables, OFAT hors 2×2) ; format du journal confirmé pour l'étude de dimensionnement.
- Critère de sortie : E9, E10 statués ; E11 validé par l'utilisateur ; CHANGELOG à jour.
- Résultat :

## 7. Budget et risques
- **Budget total estimé** : ≈ 8–9,5 h CPU (C1 < 0,1 h ; C2 ≈ 3 h ; C3 ≈ 1,5 h ; C4 ≈ 1,5 h, +1,5 h si 2×2 ; C5 ≈ 1,5 h),
  sous le plafond de 10 h **seulement si** les runs d'ablation tiennent en ≈ 5 min. Chaque lot sera soumis avec une
  estimation mesurée sur 1 run. Travail agents : 6 cycles, une session par cycle.
- **Risques**
  - R1 — Les runs dépassent 5 min (CPU plus lent que prévu) : réduire le budget de tokens **pour tous les bras** et le
    déclarer, ou réduire la hiérarchie (minimum 8 postes), via `/programme réviser`.
  - R2 — L'inférence zero-shot de TimesFM-3 ou Toto-313m est trop lente sur CPU : passer au sous-ensemble d'origines,
    puis retirer le modèle (raison écrite) ; jamais d'origines différentes entre modèles.
  - R3 — Conflits de paquets (Python ≥ 3.12, torch) : environnement séparé pour B, ce qui ne touche pas le squelette.
  - R4 — La référence C2 ne bat pas J-7 : arrêt avant les ablations et révision (des ablations sur une référence
    défaillante ne trancheraient rien).
  - R5 — Effets < 2 % ou IC qui chevauchent 0 (probable à cette échelle) : « non concluant » est un résultat valide ;
    l'axe garde alors la valeur la plus simple ou la moins coûteuse, et la décision est déclarée comme un choix par
    défaut, non comme une preuve.
  - R6 — Le corpus synthétique est trop simple et favorise un bras (ex. hiérarchie trop régulière, donc
    réconciliation triviale) : limite déclarée ; à retester sur EXPESIGNO / BuildingElectricity dans le programme réel.
  - R7 — Les résultats sont conditionnels à l'ordre des axes (P3) : déclaré ; le 2×2 couvre l'interaction b × c
    seulement.

## 8. Relecture du plan
- reviewer-programme : (à remplir)

## 9. Révisions
| Version | Date | Changement | Raison | Validé par l'utilisateur |
|---|---|---|---|---|
| v0 | 2026-12-14 | Brouillon initial | — | non |

## Annexe A — Demande d'origine

> imaginons que j'aimerais créer une architecture transformer vierge, qui servirait de base pour un TSFM destiné à la prévision énergétique multi-échelle (éventuellement hiérarchique et avec de l'apprentissage multi-tâches entre les différents niveaux d'aggrégation si cela est pertinent : sous-comptage, bâtiment, poste/transformateur) à court-terme, et en parcourant la littérature et à partir d'un benchmark de modèles existants que l'on pourrait faire (Chronos 2, Times-FM 3, Toto et autres pertinents) d'identifier les éléments d'architecture les plus pertinents dans ce but (decoder-only, encoder-decoder, attention temporelle, attention de groupe...), le tout évidemment en s'appuyant sur une méthodologie scientifique rigoureuse et précise avec notamment :
>
> 1. La littérature, surtout les études d'ablation publiées par les auteurs eux-mêmes. Ce sont les seules à isoler un choix à budget égal.
> 2. Le benchmark zero-shot des modèles existants. Il sert de référence et d'objectif à atteindre, pas de preuve causale.
> 3. Des ablations contrôlées de ton propre squelette, entraîné from scratch avec données, budget et taille fixés, où l'on fait varier un seul axe à la fois.
>
> J'aimerais également un avis sur la pertinence et le réalisme d'une telle approche d'un point de vue méthodologique notamment

## Annexe B — Corrections et réponses de l'utilisateur (2e message, résumé fidèle)

Contenu intégré aux §1, §3 et §4. Points saillants recopiés :
- §0 Contexte : TSFM « Tiny » (AI.Grids, Pipeline B), spécialiste de 1 à 10 M ; dimensionnement dans une étude séparée
  ultérieure ; consommation au pas horaire ou 30 min, horizon de 12 h à 1 semaine ; trajectoire multi-échelle →
  multi-tâches ENR → multimodal ; DR et météo plus tard sans refonte ; jumeau MLP-Mixer (TTM) avec le même tokeniseur,
  la même tête et la même loss.
- Corrections : M1 à M10 acceptées ou complétées comme au §3 ; ajout du journal de runs.
- Réponses 1 à 8 : comme au §4. Points que l'utilisateur relira en priorité : dimensionnement de la hiérarchie (Q2a),
  définition de l'axe (a) après C0, traitement des quantiles dans la réconciliation (M6).
