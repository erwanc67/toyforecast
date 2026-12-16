# Programme : Squelette transformer pré-entraînable pour un modèle de fondation énergie léger (projet A) — v4

- Slug : `tsfm-tiny-archi` · Statut : **validé (v4, 2026-12-16)**. Le texte intégral de la v3.7 reste dans l'historique git
  (commit 3e5ecde, `programmes/tsfm-tiny-archi/plan.md`).
- Date : 2026-12-16 · Base : `plan.md` v3.7 (commit 3e5ecde)
- Demande de révision : annexe A ; validation et modifications de l'utilisateur : annexe B ; demande d'origine (v0) :
  annexe C

## 1. Objectif et livrables
**Objectif.** Concevoir, justifier, implémenter, tester et livrer un squelette transformer **vierge et
pré-entraînable** pour un modèle de fondation de 1 à 10 M de paramètres, spécialisé énergie (in-domain,
multi-échelle). Il est conçu avec pour objectifs la souveraineté (code et données maîtrisés, licence Q-v4-7) et la
frugalité. Ces objectifs sont rapportés par des coûts mesurés (paramètres, FLOPs par forward, temps par pas sur CPU),
pas par des qualificatifs. Le programme **ne produit aucune conclusion comparative** : les comparaisons (benchmark B,
ablations A, affirmations E2 à E11) passent au **projet B** (dépôt séparé), qui installe ce squelette depuis un tag Git.

**Livrables**
1. Socle réduit : générateur synthétique v2, splits et garde du test, J-1 et J-7, métriques minimales, runner et
   `runs.csv`, **schéma de données canonique** (C1').
2. **Dossier de conception** : une fiche de décision par composant, chacune avec son niveau de preuve explicite (C2').
3. Package : `nn.Module` + `PyTorchModelHubMixin`, chaque option étant un réglage de config, avec les tests unitaires
   et le coût mesuré par option (C3').
4. Vérification de fonctionnement sur le corpus synthétique. Boucle de pré-entraînement testée sur 2 jeux canoniques
   hétérogènes ; agrégation des gradients et partage du sampler vérifiés en DDP `gloo` à 2 processus CPU ; NCCL et
   multi-nœud non testés (C4').
5. Tag `v0.1`, fiche du modèle et **contrat avec le projet B** (`docs/contrat-projet-B.md`) (C5').

**Exigences d'architecture** (reprises de v3.7 §1, avec un changement)
- Backbone interchangeable (jumeau MLP-Mixer ultérieur) ; tokenisation, tête quantile (9) et loss pinball communes.
- **Changement v4** : le canal de covariables (passées et futures connues : DR, météo, calendrier) devient un
  **élément obligatoire** de l'architecture, désactivable par config, et non plus un canal « désactivé ». Finalité :
  une prévision
  *flexibility-aware*. C'est un objectif de conception : aucune formulation de résultat n'en sera tirée.
- Device paramétrable ; torch pur (API du mixin vérifiée, spec C1 §2 q0).

## 2. Questions de recherche
- Q1 : Pour chaque composant, quelle valeur de référence et quelles options exposer, et sur quel niveau de preuve
  repose chaque choix (ablation publiée forte ou faible, analogie de domaine, intuition) ?
- Q2 : Le squelette implémenté respecte-t-il ses invariants : formes, absence de fuite du futur, isolation des
  groupes, causalité du masque causal, respect de la disponibilité des covariables, décompte des paramètres et des
  FLOPs ?
- Q3 : Sur le corpus synthétique D, pour chacune des seeds de la référence, le WQL relatif à J-7 est-il < 1 à chaque
  niveau sur **val-A** ? Chaque option s'entraîne-t-elle sans divergence ? Il s'agit d'un **test de fonctionnement**,
  pas d'une mesure de performance ni d'un classement.
- Q4 : Le contrat (schéma canonique, métriques de référence, format de `runs.csv`, versionnement) suffit-il pour
  que le projet B branche un jeu réel sans modifier A ?

## 3. Corrections méthodologiques (examen de la demande v4)
| # | Problème relevé | Pourquoi c'est important | Correction proposée | Coût | Décision |
|---|---|---|---|---|---|
| V4-M1 | **Classement implicite en C4'.** Des courbes de loss par option, ou une référence ajustée après avoir vu C4', deviennent de fait une comparaison sur val, sans protocole (une seed, pas d'IC) | Contredit « aucune conclusion comparative » ; biaise le projet B, qui hériterait d'une référence choisie sur nos données | Valeurs de référence **figées dans C2' avant tout entraînement**. V4 se lit sur **val-A** : val-B et le test restent intacts pour B. Pour les options (V5), le runner n'écrit **que des diagnostics de loss d'entraînement** (métriques val vides, `arm = functional_check`). C4' ne rapporte que réussi / échoué par critère. Le contrat déclare que ces lignes n'ont aucune valeur comparative. Toute modification de la référence après C4' passe par `/programme réviser` | Nul | **acceptée** |
| V4-M2 | **Fuite par le canal de covariables futures connues.** Une covariable observée seulement dans le passé (température mesurée), traitée comme connue dans le futur, fuit. Une « prévision » météo parfaite (oracle) rend le canal trivialement utile | Le canal est désormais obligatoire et sera réutilisé par B sur données réelles | **Disponibilité datée** : chaque valeur de covariable porte un `issue_time` (instant où elle est connue). Le masque du modèle se construit à partir de (origine, `issue_time`) : une valeur est utilisable si `issue_time` ≤ origine. Les covariables prévues (météo) sont stockées **par millésime**, avec une erreur qui croît avec l'échéance. Tests de perturbation, paramétrés sur {masque causal / bidirectionnel} × {groupe on / off} × {covariables on / off} : (i) le futur de la cible et des valeurs non encore émises est sans effet ; (ii) une valeur émise après l'origine (`issue_time` > o) est sans effet ; (iii) les valeurs au-delà de o + 48 sont sans effet ; (iv) les statistiques de normalisation des covariables ne dépendent que du contexte ; (v) dans l'attention de groupe, les tokens futurs d'une covariable non disponible sont masqués. Test de branchement : sur une covariable synthétique construite pour être informative, la loss d'entraînement est inférieure d'au moins 5 % à celle du contrôle permuté (test unitaire, seed fixée), **sans aucune affirmation sur l'apport des covariables en prévision** | ≈ 1 tâche de tests en C3' ; covariables synthétiques (Q-v4-1) | **acceptée** |
| V4-M3 | **« Le générateur produit déjà ce schéma » : inexact.** `HierData` a un `series_id` opaque, un niveau, un parent et des horodatages, mais pas de format long, pas de covariables exposées, pas de version de schéma | Le contrat avec B repose sur ce schéma | Nouvelle tâche C1' : schéma canonique **0.x sans covariables** (`schema_version`), validateur, conversion `HierData.model_view()` → schéma. Les covariables (avec `issue_time`) entrent en **version mineure après la fiche C2' sur les covariables** (V4-M10). Cas refusés par le validateur, énumérés : parent manquant ; cycle dans la hiérarchie ; doublon de timestamp ; niveau incohérent avec le parent ; timestamp naïf (sans fuseau) ; fréquence non déclarée ou irrégulière ; cohérence hors tolérance déclarée | ≈ 1 tâche | **acceptée** |
| V4-M4 | **Fiches de C2' sans règle de choix de la référence.** Une fiche « justifiée » par intuition peut être lue comme une preuve | Règle de `methodo.md` sur les affirmations causales | Chaque fiche : valeur de référence, options exposées, **règle de choix** (ablation publiée à budget égal > ablation partielle > analogie de domaine > coût et simplicité > intuition), **étiquette de preuve** (L-fort, L-faible, analogie, intuition), aucun verbe causal sans L-fort, ce que B devra tester (affirmation A future), coût. Relecture par `reviewer-programme` avec la consigne de vérifier la cohérence étiquette / formulation | Nul | **acceptée** |
| V4-M5 | **Notes de C0 incomplètes pour C2'.** C0 couvre le masque et le décodage, l'attention de groupe et la tête multi-niveaux, et les modèles B. Ne sont pas couverts : covariables, encodage positionnel, normalisation, objectif de pré-entraînement, dimensionnement, mélange de données | Une fiche ne peut pas déclarer un niveau L sans lecture | C2' commence par 3 `/research` (inputs pré-rédigés au §6) | ≈ 2 à 3 h d'agents, aucun calcul | **acceptée** |
| V4-M6 | **« Prêt pour DDP » invérifiable** sur une seule machine CPU | Le code ne doit pas changer pour Jean Zay | Test DDP en backend `gloo`, 2 processus CPU : gradients agrégés égaux (à tolérance déclarée) à ceux d'un processus unique sur le batch concaténé ; lancement par `torchrun` documenté | < 1 min de calcul | **acceptée** |
| V4-M7 | **Décisions antérieures** (P3 : masque bidirectionnel en référence, décodage en une passe ; P = 16 ; contexte 336 et horizon 48 ; design de l'attention de groupe ; plongement de niveau ; pondération P4) | Les abandonner en silence contredirait C0 ; les garder comme « résultats » serait faux | Reprises comme **valeurs de référence de conception** (étiquette : L-faible ou analogie, d'après les notes de C0), à confirmer fiche par fiche en C2'. Elles sont aussi transférées à B (`notes/transfert-projet-B.md`) | Nul | **acceptée** |
| V4-M8 | **Spec C1 en cours à réduire** | T5, T6, T9 et la partie B de T8 sortent du périmètre | Amender `specs/c1-socle.md` après validation de la v4 : retirer T5, T6 et T9 ; **garder de T8** `torch_utils.py` (H23), l'extra `[tsfm]` et les versions épinglées de H22 restreintes à torch, `huggingface_hub` et `safetensors` ; retirer de T8 les adaptateurs et tests des modèles B ; amender T2-CA4 (plus de T5 ni T6), T7-CA5 (colonnes, voir V4-M11) ; ajouter le schéma canonique 0.x (V4-M3). Les covariables synthétiques ne sont **pas** ajoutées en C1' (V4-M10) | Amendement de spec ; T1 non touché | **acceptée** |
| V4-M9 | **Décisions antérieures contredites par le canal de covariables obligatoire** : D5 (jours fériés non exposés), H6 (température jamais exposée), H9 (événements jamais exposés), spec §5 et §4bis (covariables hors périmètre, pas de DR), v3.7 §4 « Covariables : aucune » et « encodages calendaires identiques dans tous les bras » | Les reprendre telles quelles (§4.1) contredirait le changement v4 ; les abandonner en silence aussi | **Maintenues pour C1'** : T1 reste bit à bit inchangé ; le corpus D de base n'expose aucune covariable ; les décisions de C1' sont prises sans covariables. **Amendées à partir de C2'/C3'**, par un flux dédié et désactivé par défaut (Q-v4-1) : jours fériés → covariable calendrier `known_future` (émise à l'avance, publique) ; température → **base d'une covariable météo prévue par millésime, avec erreur** (jamais exposée telle quelle : ce serait un oracle) ; DR → voir Q-v4-1. Les événements rares (H9) restent non exposés. Les encodages calendaires (heure, jour) restent identiques pour toutes les configurations | Nul en C1' ; tâche « covariables synthétiques » en C3' | **acceptée** |
| V4-M10 | **Ordre « cartographie après code » pour les covariables** : le schéma avec covariables serait figé en C1', avant la `/research` sur les covariables de C2' | Règle « la cartographie précède tout code » | Option (b) du relecteur : schéma 0.x **sans covariables** en C1', covariables ajoutées en version mineure (0.(x+1)) en C3', après la fiche « canal de covariables » | Nul | **acceptée** |
| V4-M11 | **Contrat avec B insuffisant pour un jeu réel** : niveaux `poste`, `batiment` et `bas` codés en dur dans `runs.csv` et dans l'agrégation (H18) ; fréquence, fuseau, changement d'heure, valeurs manquantes, cohérence inexacte, splits propres à chaque jeu non traités ; `runs.csv` non versionné | Q4 ; V7 | Le contrat déclare : nombre de niveaux variable (`level_names` en métadonnée) ; horodatage UTC obligatoire ; fréquence déclarée ; NaN autorisés avec masque ; tolérance de cohérence déclarée ; splits fournis par l'utilisateur (échelle du MASE sur le train du jeu). `runs.csv` passe à des **métriques au format long** (`metric`, `level`, `value`) dans un fichier `runs_metrics.csv` lié par `run_id`, avec `runs_format_version`. V7 devient un test de consommateur minimal hors dépôt (voir §5) | ≈ 1 tâche en C1' (format de `runs.csv`) ; contrat en C5' | **acceptée** |
| V4-M12 | **Divergence d'une option confondue avec le LR** : toutes les options tournent au LR de la référence, sans sweep | Étiqueter une option « expérimentale » biaiserait B | Règle déclarée à l'avance : en cas de divergence, **un seul nouvel essai à LR/3**, puis l'étiquette « non vérifiée au LR de référence (LR = …, seed s ; nouvel essai à LR/3 : réussi / échoué) », jamais « expérimentale ». La fiche transmise à B précise que le LR n'a pas été réglé par option | ≤ 1 run par option divergente | **acceptée** |
| V4-M13 | **Boucle multi-jeux non vérifiée** ; stratification par niveau non définie pour des niveaux hétérogènes | Livrable 4 | V8 en C4' : chargeur sur 2 jeux canoniques hétérogènes (D à la seed 0, plus le jeu D2 défini en V8, au pas de 30 min, sans covariable) ; proportions d'échantillonnage conformes à la fiche « mélange de données » (tolérance déclarée) ; aucune fenêtre ne traverse une frontière de split ; les groupes restent internes à un jeu ; stratification définie **par jeu puis par niveau** | < 1 min de calcul | **acceptée** |
| V4-M14 | **Le DR change la cible** (DR rendu réaliste par l'utilisateur, voir Q-v4-1) : il contredit « D inchangé bit à bit » (relecture tour 2, N1) | Un second corpus implicite, non spécifié | Corpus distinct **`D-cov`**, produit par un flux dédié : l'effet du DR s'applique aux sous-compteurs du bas (prises et chauffage), puis on ré-agrège avec des sommes exactes. Covariables portées par le **poste** (DR, météo) et communes (calendrier). Le test bit à bit porte sur **D**, que le canal ne modifie pas. V4 se lit sur D seul | ≈ 1 tâche en C3' | **acceptée** |
| V4-M15 | **Millésimes fabriqués par origine** : le test de non-fuite ne peut pas discriminer (N2) | Sur données réelles, B rencontrera des émissions à heures fixes | Millésimes météo sur une **grille fixe** (4 par jour : 00:00, 06:00, 12:00, 18:00), chacun couvrant 72 h. L'erreur est un AR(1) le long de l'échéance (φ = 0,9), d'écart-type croissant de 0,5 °C à 2,5 °C entre 0 et 72 h d'**échéance réelle** (horodatage − `issue_time`). Règle de sélection : **dernier millésime avec `issue_time` ≤ origine** ; une échéance qui ne couvre pas o + 48 est masquée. La température **observée passée** est exposée comme `past_only`, avec `issue_time` = horodatage + 1 h (latence). Le test (ii) inclut une origine entre deux émissions et un cas d'échéance trop courte | Inclus dans la tâche « covariables synthétiques » | **acceptée** |
| V4-M16 | **Pas de fiche « optimisation et budget d'entraînement »**, alors que V4, V5 et V4-M12 en dépendent (N3) | Dépendance envers un résultat non planifié | Fiche ajoutée au lot 2 de C2' : LR, schedule, warmup, taille de batch, clipping, tokens par run, avec une étiquette réaliste (analogie ou intuition). Le critère V5 est précisé avec elle (norme du gradient mesurée **avant** clipping) | Inclus dans C2' | **acceptée** |
| V4-M17 | **Seconde fréquence introduite sans fiche** (N4) | La décision v3.7 « multi-échelle : spatiale seulement, pas de 30 min » disparaissait sans mention | **Décision maintenue** : pas de 30 min seulement dans A v0.1. Les jeux de V7 et V8 sont au pas de 30 min. Le multi-fréquence devient un point ouvert (pour B et une version ultérieure) ; la fréquence est déclarée dans le schéma et vérifiée égale à 30 min par le modèle | Nul | **acceptée** |
| V4-M18 | **Corpus d'entraînement de C4' non défini** (N6) | Le canal obligatoire ne serait jamais entraîné de bout en bout | Référence (V4) entraînée sur **D seul**, canal désactivé. Le mélange de V8 fait l'objet d'un run séparé, court, sans métrique val. L'option « covariables activées » est entraînée sur **`D-cov`** dans V5 (1 seed, diagnostics de loss seulement) | Inclus dans le budget de C4' | **acceptée** |
| V4-M19 | **Gain suspect** absent de V4 (m1, `methodo.md`) | Garde-fou de la v3.7 | Si le WQL relatif est < 0,7 à un niveau, V4 n'est pas déclaré réussi avant une vérification de fuite (tests de perturbation relancés sur le checkpoint) | Nul | **acceptée** |

## 4. Inputs validés
### 4.1 Repris de v3.7, toujours valables pour A
| Rubrique | Valeur | Source |
|---|---|---|
| Cadre | Bac à sable : synthétique, CPU local, plan transposable ; Jean Zay plus tard | v3.7 |
| Hiérarchie | Option A, 12 × 6 × (3 + 1) = 372 séries ; générateur v2 (spec C1 : H1 à H10, H3bis, H6bis, H7bis) | v3.7 + spec C1 (D1 à D8) |
| Période, splits | 2025-05-01 + 730 j ; train / val-A / val-B / test contigus (P6), règle origine + horizon ≤ fin du split | v3.7 |
| Origines | val-A : 1 par jour ; val-B et test : 4 par jour | v3.7 (P7) |
| Contexte / horizon | 336 / 48 (figés pour le corpus D et la vérification ; le modèle les prend en config) | v3.7 |
| Sortie | 9 quantiles (0,1 … 0,9) ; loss pinball | v3.7 |
| Implémentation | torch pur, config en dataclass, safetensors, `PyTorchModelHubMixin` ; device paramétrable | v3.6 + spec C1 |
| Reproductibilité torch | tolérances (a), (b) et (c) de la spec C1 ; aucune garantie entre machines | spec C1 |
| Jours fériés | Présents dans les données, non exposés aux modèles **dans le corpus D de base** ; métriques hors jours fériés en sensibilité. Exposés comme covariable calendrier seulement par le flux de covariables de C3' (V4-M9) | spec C1 (D5) + V4-M9 |
| Réalisation des données | Seed de données 0 ; H10 et T11 vérifiés aussi sur la seed 1 ; limite déclarée | spec C1 (D7) |
| Calcul | CPU local ; ≈ 5 min visé, 10 min au maximum par run, sauf accord | v3.7 |

### 4.2 Nouveaux (demande v4)
| Rubrique | Valeur | Source |
|---|---|---|
| Périmètre | Projet A : conception, implémentation, tests, livraison ; aucune conclusion comparative | utilisateur (v4) |
| Transfert | Benchmark B, T5, T6, C3 à C5, E2 à E11 → projet B, archivés dans `notes/transfert-projet-B.md` | utilisateur (v4) |
| Taille | 1 à 10 M (gamme) | utilisateur (v4) |
| Covariables | Canal obligatoire, désactivable ; passées et futures connues | utilisateur (v4) |
| Dépendances | `[tsfm]` = torch, `huggingface_hub`, `safetensors` seulement | utilisateur (v4) |
| Contrat avec B | B installe A depuis un tag Git (dépendance à sens unique). A définit le schéma canonique (identifiant opaque, niveau, parent, horodatage, cible, covariables passées et futures connues), les métriques de référence et le format de `runs.csv` | utilisateur (v4) |
| Git | Commits « WIP » autorisés sur la branche de travail (jamais sur `main`), suivis du commit validé | utilisateur (v4) |
| Métriques minimales | WQL relatif à J-7, MASE, cohérence, erreur par pas ; sensibilité hors jours fériés ; agrégation géométrique par niveau, puis entre niveaux, pour un nombre de niveaux quelconque | utilisateur (v4) + D5 + V4-M11 |

### 4.3 Points tranchés
Q-v4-1 à Q-v4-11 : tranchés le 2026-12-16, au §10.
- **P = 16** n'est plus un input figé : c'est la valeur de référence de la fiche « tokenisation et patch » (V4-M7),
  à confirmer en C2'.

## 5. Matrice de preuves
Le programme ne vise plus d'affirmation comparative. Deux types d'éléments :
- **D (décision de conception)**, avec une étiquette de preuve. La catégorie « D » n'est pas un niveau L, B ou A :
  c'est un choix déclaré. Les étiquettes possibles sont L-fort, L-faible, analogie et intuition.
- **V (vérification)** : test de fonctionnement, réussi ou échoué, sans portée comparative.

| # | Élément | Type et étiquette | Cycle | Statut | Preuve |
|---|---|---|---|---|---|
| E1 | « Les auteurs de M rapportent que [élément] aide… » (C0) | L | C0 | **fait** | notes de C0 |
| D1…Dn | Une fiche par composant : optimisation et budget d'entraînement, tokenisation et patch, normalisation d'instance, encodage positionnel, masque (référence et option), attention temporelle et de groupe, canal de covariables, plongement de niveau, tête quantile, objectif de pré-entraînement, pondération multi-tâches, dimensionnement a priori, mélange de données | D + étiquette | C2' | à faire | dossier de conception |
| V1 | Le générateur v2 satisfait H10, critère (a) révisé après observation (paires de frères), sur les seeds 0 et 1, et le diagnostic T11 est produit | V | C1' | en cours | spec C1 |
| V2 | Le schéma canonique 0.x valide les données synthétiques et refuse les 7 cas mal formés énumérés en V4-M3 | V | C1' | à faire | |
| V2bis | Le validateur du schéma 0.(x+1) refuse : `issue_time` naïf ; millésimes en double ; `issue_time` postérieur à l'horodatage pour une covariable `past_only` sans latence déclarée ; covariable `known_future` dont l'échéance ne couvre pas l'horizon déclaré. La règle de compatibilité « 0.x → 0.(x+1) : additif seulement » est vérifiée (un jeu 0.x reste valide) | V | C3' | à faire | |
| V3 | Le squelette satisfait ses invariants : formes ; non-fuite par perturbation, tests (i) à (v) de V4-M2 sur le produit des options ; isolation des groupes ; causalité du masque ; paramètres et FLOPs conformes au calcul analytique ; aller-retour `save_pretrained` / `from_pretrained` | V | C3' | à faire | |
| V4 | Sur le corpus D (référence entraînée sur D seul, canal désactivé), pour chacune des seeds de la référence (Q-v4-2), le WQL relatif à J-7 est < 1 à chaque niveau sur **val-A** (31 origines à 00:00, moyenne géométrique des séries de chaque niveau). J-1 rapporté de façon descriptive. Garde-fou V4-M19 (gain suspect). Test de fonctionnement, pas une mesure de performance | V | C4' | à faire | |
| V5 | Chaque option s'entraîne sans divergence selon la définition de Q-v4-2 ; seuls des diagnostics de loss sont journalisés (V4-M1) ; règle V4-M12 en cas de divergence | V | C4' | à faire | |
| V6 | DDP `gloo` à 2 processus CPU : gradients agrégés égaux, à `allclose(rtol=1e-5, atol=1e-7)`, à ceux d'un processus unique sur le batch concaténé ; sampler partagé (l'union des échantillons des rangs égale l'époque mono-processus, sans recouvrement) ; tailles de batch locales égales et normalisation de la loss déclarée. NCCL et multi-nœud non testés | V | C4' | à faire | |
| V7 | Consommateur minimal hors dépôt : `pip install git+file://…@v0.1` dans un venv propre ; un petit jeu canonique construit à la main, différent de D (2 niveaux, pas de 30 min, quelques NaN masqués ; une covariable `known_future` avec `issue_time`, **obligatoire**) ; validation, un forward, un pas d'entraînement, calcul des métriques et écriture d'une ligne `runs.csv`, sans modifier A. Cas négatif : un timestamp naïf est refusé | V | C5' | à faire | |
| V8 | Chargeur multi-jeux (V4-M13) sur D et un second jeu **D2** : 2 niveaux, 3 parents × 4 enfants = 15 séries, pas de 30 min, 400 jours, splits par dates propres (300 / 50 / 50 jours). Proportions d'échantillonnage à ±2 points de pourcentage des proportions déclarées (10 000 tirages) ; aucune fenêtre ne traverse une frontière de split ; groupes internes à un jeu | V | C4' | à faire | |

## 6. Cycles
| Cycle | Objectif (une décision ou un livrable) | Dépend de | Commandes | Budget | Critère de sortie | État |
|---|---|---|---|---|---|---|
| C0 | Cartographie initiale | — | /research ×4 | fait | — | **terminé** |
| C1' | Socle réduit figé (T1 à T4, T7 avec `runs.csv` v1, T8 réduit, T10 réduit, T11, schéma canonique 0.x sans covariables) | C0 | /spec (amendement), /pipeline, /analyse | < 10 min de calcul | Tests verts ; V1 et V2 ; J-1 et J-7 scorés sur val-A et val-B ; diagnostic T11 **jugé** par l'utilisateur | en cours (T1) |
| C2' | Dossier de conception : valeurs de référence et options figées (plafond d'options : Q-v4-3) | C0, C1' (schéma) | /research ×3, puis /research « synthèse en fiches » en 2 lots | ≈ 5 h d'agents, aucun calcul | Une fiche par composant, conforme à V4-M4 ; relue par `reviewer-programme` ; validée par l'utilisateur | à faire |
| C3' | Squelette implémenté et testé ; schéma 0.(x+1) avec covariables ; flux de covariables synthétiques | C2' | /spec, /pipeline | < 10 min de calcul (mesures de coût) | V3 ; coût (paramètres, FLOPs, temps de forward et backward) mesuré par option | à faire |
| C4' | Vérification de fonctionnement ; boucle de pré-entraînement multi-jeux | C3' | /spec, /pipeline, /analyse | ≈ 1 h CPU (accord explicite requis, > 10 min) | V4, V5, V6, V8 ; rapport sans classement | à faire |
| C5' | Livraison v0.1 et contrat B | C4' | /spec, /pipeline | aucun calcul | Tag `v0.1` ; fiche du modèle ; `docs/contrat-projet-B.md` ; V7 | à faire |

### C1' — Socle réduit
- Livrable : socle figé, schéma canonique.
- Inputs pré-rédigés (`/spec`, amendement de `specs/c1-socle.md`) :
  - amendement selon V4-M8 ; T10 : `[tsfm]` = torch, `huggingface_hub`, `safetensors` ; règle des commits WIP dans
    `.claude/skills/pipeline/SKILL.md` et `CLAUDE.md` (le texte de la règle sera montré avant le commit) ;
  - T4 réduit : WQL relatif, MASE, cohérence, erreur par pas, sensibilité hors jours fériés (NRMSE : Q-v4-6) ;
  - **nouvelle tâche « schéma canonique 0.x »** (V4-M3, V4-M10) : dataclass de schéma, `schema_version` en semver,
    colonnes `series_id` (opaque), `level`, `parent`, `timestamp` (UTC), `target`, masque de valeurs manquantes ;
    métadonnées `level_names`, fréquence ; validateur (7 cas refusés) ; conversion depuis `HierData.model_view()` ;
    sérialisation sans nouvelle dépendance (Q-v4-5) ;
  - runner et `runs.csv` (T7), **format v1** (V4-M11) :
    - `runs.csv`, une ligne par run : `run_id, exp_id, date, commit, dirty, config_path, config_hash,
      runs_format_version, schema_version, dataset, cycle, axis, arm, model, seed, lr, n_params, tokens_seen,
      tokens_per_param, flops_train, wall_time_s, device, hardware, torch_threads, python_version, torch_version,
      packages, env_hash` ;
    - `runs_metrics.csv`, au format long, de clé `(run_id, eval_split, subset, metric, level, step)` plus `value`.
      `subset` ∈ {`all`, `hors_feries`} ; `level` = nom du niveau ou `agg` ; `step` = 1…48, ou `all` ;
    - `runs_train_log.csv` pour les diagnostics de loss (`run_id, step, train_loss, grad_norm_preclip`) ;
    - T7-CA5 amendé avec ces listes ;
  - H18 et H19 généralisés à un nombre de niveaux quelconque (moyenne géométrique des niveaux ; cohérence pour tout
    niveau non feuille). **NRMSE retiré** de H19 et de T4-CA4 (Q-v4-6). Nouveau T4-CA : toutes les métriques sur une
    hiérarchie à **2 niveaux**. Cohérence avec NaN : calculée seulement aux horodatages où tous les enfants sont
    observés (m6) ;
- Critère de sortie : tests verts, smoke < 30 s, V1, V2, J-1 et J-7 scorés, diagnostic T11 **jugé** par l'utilisateur.

### C2' — Conception
- Inputs pré-rédigés :
  - `/research Canal de covariables dans les TSFM et en prévision de charge : comment Chronos-2 (covariables par attention de groupe), TimesFM-3, Toto-2.0, TiRex-2 et Moirai traitent les covariables passées et futures connues (tokenisation, fusion, masques de disponibilité) ; ablations publiées (gain, conditions, à budget égal ou non) ; usage d'une météo prévue plutôt qu'observée, et effet de son erreur ; représentation d'événements DR annoncés ; ce que cela implique pour un modèle de 1 à 10 M.`
  - `/research Tokenisation, normalisation, position, tête et objectif pour un TSFM de 1 à 10 M : normalisation d'instance (RevIN, moyenne/échelle sur le contexte, robuste), plongement de patch, encodage positionnel (RoPE, appris, aucun) avec patchs, tête quantile vs distributionnelle, loss pinball vs alternatives, objectifs de pré-entraînement (prévision directe multi-patch, masquage, multi-horizon) ; ablations publiées et classe de preuve ; arguments propres à l'énergie (saisonnalités jour et semaine, thermosensibilité).`
  - `/research Dimensionnement a priori et mélange de données de pré-entraînement pour un TSFM de 1 à 10 M : lois d'échelle publiées pour les séries temporelles (familles Toto, TimesFM, TTM, autres), ratios tokens/paramètres rapportés, choix d_model, couches et têtes à 1, 2, 4 et 8 M ; mélange de données réelles et synthétiques (KernelSynth, données synthétiques de Chronos, autres) et ratios publiés ; jeux réels énergie ouverts et licences (OPSD, Liander 2024, BuildingsBench, autres).`
  - `/research Synthèse en fiches de décision`, en **2 lots** (lot 1 : tokenisation et patch, normalisation, position,
    masque, attention temporelle et de groupe, plongement de niveau ; lot 2 : covariables, tête quantile, objectif,
    pondération multi-tâches, **optimisation et budget d'entraînement** (V4-M16), dimensionnement, mélange de données) : une fiche par composant de la liste D (§5), au
    format V4-M4, à partir des notes de C0 et des 3 notes précédentes → `notes/conception-squelette.md`. La fiche
    « canal de covariables » fixe aussi le format des covariables du schéma 0.(x+1) (`issue_time`, millésimes).
    Elle fixe aussi les ordres de grandeur du **DR synthétique réaliste** (Q-v4-1 : réponse par bâtiment,
    non-répondants, amplitude moyenne sourcée sur EXPESIGNO, effet rebond, quelques dizaines d'événements sur deux ans).
- Critère de sortie : fiches complètes ; `reviewer-programme` (au plus 2 tours) ; validation de l'utilisateur par lot,
  avec rejet possible fiche par fiche (Q-v4-8).

### C3' — Implémentation
- Inputs pré-rédigés (`/spec`) :
  - `nn.Module` + `PyTorchModelHubMixin`, config en dataclass (sérialisée en JSON), poids en safetensors ; chaque
    option de C2' est un réglage de config ; backbone interchangeable avec une interface documentée ;
  - canal de covariables obligatoire (désactivable), disponibilité datée (V4-M2) ; schéma 0.(x+1) avec covariables ;
    **flux de covariables synthétiques** (V4-M9, Q-v4-1) tiré d'un `SeedSequence` dédié, ajouté après les flux
    existants, produisant le corpus **`D-cov`** (V4-M14, V4-M15), avec un test « D identique bit à bit, canal activé
    ou non » ; validateur 0.(x+1) (V2bis) ;
  - tests : formes ; non-fuite par perturbation, tests (i) à (v) de V4-M2 sur le produit des options ; isolation des
    groupes (perturber un groupe ne change pas l'autre) ; causalité du masque causal ; décompte des paramètres égal
    au calcul analytique ; FLOPs par formule déclarée, vérifiés par un compteur ; aller-retour `save_pretrained` /
    `from_pretrained` ;
  - coût mesuré par option : paramètres, FLOPs, temps de forward et backward sur 1 sous-arbre ;
  - contraintes : `[tsfm]` seulement ; suite par défaut < 120 s.
- Critère de sortie : V3.

### C4' — Vérification de fonctionnement
- Inputs pré-rédigés (`/spec`) :
  - boucle de pré-entraînement : chargeur multi-jeux à partir du schéma canonique, échantillonnage stratifié par jeu
    puis par niveau (P4 étendu, V4-M13), journal `runs.csv`, compatible `torchrun`/DDP ; tests V6 et V8 ;
  - référence à ≈ 2 M (Q-v4-3), budget visé ≈ 5 min CPU par run, LR fixé par la fiche C2' (aucun sweep : pas de
    sélection) ; seeds selon Q-v4-2 ; V4 lu sur val-A ;
  - corpus (V4-M18) : référence sur D seul ; option « covariables activées » sur `D-cov` ; run séparé et court pour
    le mélange de V8, sans métrique val ;
  - options : 1 seed chacune. Justification écrite (`methodo.md`, robustesse) : test de fonctionnement, jamais
    rapporté comme résultat. Non-divergence selon Q-v4-2 ; règle V4-M12 ;
  - rapport : réussi / échoué par critère, **aucune comparaison entre options** (V4-M1) ; val-B et test jamais lus ;
  - le lot (≈ 1 h ; **≈ 1,7 h au pire**, relances à LR/3 et instanciations à 4 et 8 M comprises) dépasse 10 min : **accord explicite** de l'utilisateur avant lancement (`compute.md`).
- Critère de sortie : V4, V5, V6, V8.

### C5' — Livraison
- Inputs pré-rédigés (`/spec`) : tag `v0.1` (semver) ; fiche du modèle (finalité, conditions, limites, rien
  d'entraîné de publié sauf décision Q-v4-7 ; **aucune section « performance »** au-delà de V4, présenté comme test de
  fonctionnement) ; `docs/contrat-projet-B.md` (installation depuis le tag, schéma et
  version, métriques de référence, format de `runs.csv`, politique de compatibilité) ; test V7.
- Critère de sortie : V7 ; PR relue par l'utilisateur.

## 7. Budget et risques
- **Calcul** : C1' < 10 min ; C2' aucun ; C3' < 10 min ; C4' ≈ 1 h (référence 3 seeds × 5 min ; options ≤ 8 × 1 seed ×
  5 min ; DDP et V8 < 2 min), **≈ 1,7 h au pire** (relances à LR/3) ; C5' aucun. **Total ≈ 1,5 h CPU, ≈ 2,2 h au
  pire** (contre ≈ 8,5 à 9,9 h en v3.7).
- **Agents** : C2' ≈ 5 h ; les reviewers à chaque tâche.
- **Risques**
  - R1 — La référence ne passe pas V4 (WQL relatif ≥ 1 à un niveau) : diagnostic (sous-entraînement, P8), puis
    `/programme réviser` ; les valeurs de C2' ne sont pas retouchées en silence.
  - R2 — Une option diverge : corrigée comme un bogue si c'en est un ; sinon règle V4-M12 (un nouvel essai à LR/3,
    puis étiquette « non vérifiée au LR de référence »).
  - R3 — Le schéma canonique ne couvre pas un jeu réel de B : versionnement semver. **Politique écrite dans le
    contrat** : avant 1.0, un passage 0.x → 0.(x+1) est **additif seulement** (les covariables vont dans une table
    séparée) ; toute rupture fait passer la version majeure prévue à 1.0, annoncée à B.
  - R4 — Dérive du périmètre (options sans fin) : plafond d'options (Q-v4-3).
  - R5 — Corpus synthétique trop régulier ou dégénéré : générateur v2 et H10 sur deux seeds ; limite déclarée.
  - R6 — Licence : A est publié sous la licence de Q-v4-7 ; aucun poids tiers n'est inclus.

## 8. Relecture du plan
- reviewer-programme, **tour 2** (dernier) : 6/100 (0 bloquant, 7 majeurs, 8 mineurs), À REVOIR. Points corrigés après
  le tour 2, sans 3e relecture (maximum atteint) : N1 → V4-M14 (`D-cov`) ; N2 → V4-M15 (grille de millésimes) ; N3 →
  V4-M16 (fiche optimisation) ; N4 → V4-M17 (30 min maintenu) ; N5 → format v1 de `runs.csv` et H18/H19 généralisés ;
  N6 → V4-M18 ; N7 → V2bis et covariable obligatoire dans V7 ; m1 → V4-M19 ; m2 → V5 avec gradient avant clipping ;
  m3 → budget au pire ≈ 1,7 h pour C4' ; m4 → D2 défini ; m5 → tolérances chiffrées ; m6 → cohérence avec NaN ;
  m7 → CHANGELOG ; m8 → politique semver.
- reviewer-programme, tour 1 : 0/100 (0 bloquant, 9 majeurs, 10 mineurs), À REVOIR. Corrigé en tour 2 : §10 ajouté
  (Q-v4-1 à Q-v4-10) ; disponibilité datée (`issue_time`) et tests de non-fuite élargis (V4-M2) ; décisions
  antérieures listées (V4-M9) ; schéma sans covariables en C1' (V4-M10) ; contrat pour jeux réels et `runs.csv`
  versionné (V4-M11) ; V4 sur val-A et diagnostics de loss seuls pour les options (V4-M1) ; règle LR/3 (V4-M12) ; V8
  multi-jeux (V4-M13) ; note de transfert complétée ; mineurs : T8 réduit et gardé, T2-CA4 et T7-CA5, « jugé », P = 16
  ouvert, J-1 rapporté, justification à 1 seed et accord > 10 min, V6 sampler, V2 énuméré, flux `SeedSequence`,
  C2' ≈ 5 h, fiche du modèle sans performance.

## 10. Points tranchés (2026-12-16)
Décisions de l'utilisateur (texte intégral en annexe B). Elles prévalent sur les défauts du tableau, conservé pour
l'historique.
- **Q-v4-1 — modifié.** `D-cov` accepté, avec un **DR synthétique réaliste** :
  - réponse tirée **par bâtiment** (hétérogène), avec une **part de non-répondants** ;
  - **amplitude moyenne plus faible** que 20 à 40 %, ordre de grandeur à justifier dans la fiche de conception
    « canal de covariables » (C2'), en s'appuyant sur EXPESIGNO ;
  - **effet rebond** après l'événement (report d'une partie de la consommation effacée) ;
  - **événements rares** : quelques dizaines sur deux ans ; annonce la veille à 18 h avec `issue_time`.
  Les valeurs chiffrées sont fixées dans la fiche de C2', puis dans la spec de C3'.
- **Q-v4-5 — modifié.** CSV gzip et JSON de métadonnées pour la v0.1. Le **schéma est indépendant du format de
  stockage** : un passage ultérieur à Parquet (pré-entraînement multi-sites) ne change pas `schema_version`. Le format
  de stockage est déclaré séparément (`storage_format`).
- **Q-v4-7 — provisoire.** Apache-2.0 **à titre provisoire**, à confirmer avant toute publication (politique de PI de
  l'établissement et des projets AI.Grids et Fine4Cast). Aucune publication avant confirmation.
- **Q-v4-2, 3, 4, 6, 8, 9, 10, 11** : défauts acceptés.
- **Générateur (T1, H10)** : la proposition « plancher d'éclairage 0,7, base des prises 1,0 » est **refusée** (elle
  aplatit les profils, CV à 0,903). À la place : (1) parts réalistes des usages (éclairage de l'ordre de 10 à 20 % de
  la consommation du bâtiment, plancher nocturne ≈ 0,1 à 0,2, base des prises tertiaires ≈ 0,4 à 0,5), valeurs
  sourcées et déclarées dans la spec ; (2) **H10 (a) révisé après observation** : critère sur les **paires d'usages
  frères** (corrélation au pas de 30 min > 0,95 sur au plus 10 % des bâtiments, par paire et par saison, chauffage
  d'hiver non exempté) ; la corrélation enfant/parent reste un diagnostic de T11. Si un critère échoue avec les parts
  réalistes : BLOQUÉ avec les valeurs mesurées, sans ajustement pour passer.

### Tableau des défauts proposés (historique)
| # | Question | Défaut proposé | Justification |
|---|---|---|---|
| Q-v4-1 | **Covariables synthétiques** pour tester le canal (C3'), et DR | Flux dédié produisant **`D-cov`** (V4-M14) : (a) **calendrier** `known_future` (jours fériés, émis à l'avance) ; (b) **météo** : prévisions par millésimes sur une grille fixe (V4-M15) et température observée `past_only` avec 1 h de latence ; (c) **DR synthétique** : événements annoncés la veille à 18 h (`issue_time`), 2 par mois et par poste, réduction de 20 à 40 % des prises et du chauffage du bas, 1 à 3 h ; covariable `known_future` **et** effet dans la cible de `D-cov`, ré-agrégée exactement. **D reste inchangé bit à bit** | Sans DR, le canal *flexibility-aware* ne serait testé sur aucun signal ; un oracle météo serait une fuite déguisée |
| Q-v4-2 | **Seeds et critères de V4 et V5** | V4 : référence sur **3 seeds**, critère réussi si **chaque** seed a un WQL relatif < 1 à chaque niveau (val-A). V5 : 1 seed par option ; réussi si aucun NaN ni Inf dans la loss et la norme du gradient, **et** loss d'entraînement moyenne sur les 10 derniers % du run < 0,9 × celle des 10 premiers % | Critères opérationnels, déclarés à l'avance |
| Q-v4-3 | **Taille de référence et plafond d'options** | Référence ≈ 2 M ; préréglages de config 1, 2, 4 et 8 M (4 et 8 M : instanciation, forward et un pas seulement, sans entraînement CPU) ; **8 options au plus** en v0.1 | Tenir le budget et la gamme 1 à 10 M sans dérive |
| Q-v4-4 | **Lecture de val-B et du test dans A** | Ni val-B ni le test ne sont lus par A (V4 sur val-A) ; la garde du test reste en place | Laisse val-B et le test intacts au cas où B réutiliserait le corpus D (Q-v4-9) |
| Q-v4-5 | **Format de sérialisation du schéma** | DataFrame pandas long en mémoire ; sur disque, CSV compressé (gzip) plus un JSON de métadonnées (`schema_version`, `level_names`, fréquence, fuseau), sans nouvelle dépendance ; Parquet en option si `pyarrow` est présent | Dépendances autorisées : numpy et pandas |
| Q-v4-6 | **NRMSE** | Retiré de A (transféré à B) ; A garde WQL, MASE, cohérence, erreur par pas | Liste minimale de la demande |
| Q-v4-7 | **Licence de A et publication** | Code sous **Apache-2.0** ; aucun poids publié en v0.1 (rien d'entraîné à grande échelle) ; `push_to_hub` non utilisé, seul `save_pretrained` en local est testé | Compatible avec les licences des dépendances ; pas de dépendance à un hub |
| Q-v4-8 | **Validation du dossier de conception** | Validation **par lot** (2 lots), avec possibilité de rejeter une fiche individuellement | Évite 12 allers-retours |
| Q-v4-9 | **Le projet B réutilisera-t-il le corpus D et ses splits** (val-B, test) ? | Oui, possiblement : d'où Q-v4-4 | Décide ce que A peut lire |
| Q-v4-11 | **Budget de C4' au pire** | Accord de principe pour ≈ 1,7 h au pire (relances à LR/3 comprises) ; l'accord formel reste demandé avant le lancement, avec une estimation mesurée | `compute.md` |
| Q-v4-10 | **Covariables dans les ablations transférées à B** (C3 à C5 de v3.7) | Désactivées, comme en v3.7, sauf décision de B ; écrit dans la note de transfert | Conserver les conditions D des affirmations E6 à E10 |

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
| v4 | 2026-12-16 | Scission en projets A et B ; programme recentré sur la conception, l'implémentation et la livraison du squelette ; benchmark B, T5, T6, C3 à C5 et E2 à E11 transférés ; nouveaux cycles C1' à C5' ; canal de covariables obligatoire ; contrat avec B ; règle des commits WIP | Nouvelle contrainte de l'utilisateur (second projet lancé) | **oui** (2026-12-16), avec modifications de Q-v4-1, Q-v4-5 et Q-v4-7 et révision de H10 (annexe B) |

## Annexe A — Demande de révision v4 (recopiée telle quelle)
> **Nouveau périmètre.** Le programme est scindé en deux projets menés en parallèle :
> - **Projet A (ce dépôt, ce programme)** : concevoir et implémenter une architecture transformer vierge,
>   pré-entraînable, pour un modèle de fondation léger, souverain, frugal (1–10 M de paramètres) et spécialisé énergie
>   (in-domain). Un jumeau Mixer viendra plus tard.
> - **Projet B (dépôt séparé)** : benchmark sur des jeux réels (OPSD, EXPESIGNO, Liander 2024…), modèles existants de
>   la littérature, puis identification de la meilleure architecture par la démarche L → B → A, appliquée au
>   squelette du projet A.
>
> Ce programme ne produit donc plus aucune conclusion comparative. Il conçoit, justifie, implémente, teste et livre
> le squelette.
>
> **Ce qui sort du programme (transféré au projet B)** : le benchmark zero-shot B (liste, réglages, cost_probe de B,
> tests de padding de Toto et d'indépendance au batch), T5 (bootstrap, Holm, MDE, A/A), T6 (réconciliation BU et
> MinT, sensibilités), les cycles C3 à C5 et les affirmations E2 à E11. Archive ces éléments dans une note
> notes/transfert-projet-B.md, avec les décisions déjà prises (P1 à P10, H14, H15, réglages de B, MinT), pour qu'ils
> soient repris tels quels.
>
> **Ce qui reste** : notes de C0 (base de la conception), T1 générateur, T2 splits et garde du test, T3 J-1/J-7, T4
> métriques minimales (WQL, MASE, cohérence, erreur par pas), T7 runner et runs.csv. Extra : torch, huggingface_hub et
> safetensors seulement ; les paquets des modèles B sortent.
>
> **Cycles proposés (à affiner)** : C1' socle réduit (T1 à T4 et T7) ; C2' conception (une fiche de décision par
> composant : tokenisation et patch, normalisation d'instance, encodage positionnel, masque (référence et option),
> attention temporelle et attention de groupe, canal de covariables (passées et futures connues), plongement de
> niveau, tête quantile, objectif de pré-entraînement, pondération multi-tâches, dimensionnement a priori (d_model,
> couches, têtes, ratio tokens/paramètres), mélange de données de pré-entraînement (réelles et synthétiques) ; chaque
> fiche contient la motivation, le niveau de preuve explicite (ablation publiée forte, faible, analogie de domaine,
> ou intuition, étiquetée comme telle), l'argument propre à l'énergie (saisonnalités jour/semaine, hiérarchie
> d'agrégation, thermosensibilité, DR), le coût, ce que le projet B devra tester ; relecture par reviewer-programme,
> puis validation de l'utilisateur) ; C3' implémentation (nn.Module avec PyTorchModelHubMixin, chaque option est un
> réglage de config ; tests unitaires obligatoires : formes, absence de fuite du futur (test par perturbation),
> isolation des groupes, causalité du masque causal, décompte des paramètres et des FLOPs ; coût mesuré par option) ;
> C4' vérification par entraînement sur le corpus synthétique (le modèle de référence bat J-7 sur val à tous les
> niveaux, et chaque option s'entraîne sans divergence (loss décroissante, pas de NaN) ; ce sont des tests de
> fonctionnement, aucun classement des options ; boucle de pré-entraînement prête pour plusieurs jeux de données et
> pour DDP (Jean Zay)) ; C5' livraison (tag v0.1, fiche du modèle, documentation de l'interface pour le projet B).
>
> **Changements de fond** : le canal de covariables futures connues (DR, météo, calendrier) devient un élément
> obligatoire de l'architecture (désactivable par config), et non plus un canal « désactivé » : la finalité est une
> prévision flexibility-aware. Contrat avec le projet B, que tu documentes : B installe A depuis un tag Git
> (dépendance à sens unique). A définit le schéma de données canonique (identifiant opaque, niveau, parent,
> horodatage, cible, covariables passées et futures connues), les métriques de référence et le format de runs.csv. Le
> générateur synthétique produit déjà ce schéma. La règle « commits WIP autorisés sur la branche de travail » prévue
> pour la clôture de C1 est à intégrer dans cette révision.

## Annexe B — Validation de la v4 par l'utilisateur (2026-12-16, recopiée telle quelle)
> Plan v4 : validé, avec les modifications suivantes.
>
> Q-v4-1 : D-cov accepté, mais le DR synthétique doit être plus réaliste :
> - réponse tirée par bâtiment (hétérogène), avec une part de non-répondants ;
>   amplitude moyenne plus faible que 20–40 % (ordre de grandeur à justifier
>   dans la fiche de conception, en s'appuyant sur EXPESIGNO) ;
> - effet rebond après l'événement (report d'une partie de la consommation
>   effacée) ;
> - événements rares (quelques dizaines sur deux ans) ; annonce la veille à 18 h
>   avec issue_time, comme proposé.
>
> Q-v4-5 : CSV gzip + JSON pour la v0.1. Le schéma doit être indépendant du
> format de stockage : un passage ultérieur à Parquet (pré-entraînement
> multi-sites) ne doit pas changer la version du schéma.
>
> Q-v4-7 : Apache-2.0 à titre provisoire, à confirmer avant toute publication
> (politique de PI de l'établissement et des projets AI.Grids/Fine4Cast).
>
> Q-v4-2, 3, 4, 6, 8, 9, 10, 11 : défauts acceptés.
>
> T1 (H10) : je refuse la proposition « plancher d'éclairage 0,7, base des prises
> 1,0 ». Elle fait passer le test en aplatissant les profils (le CV passe tout
> juste, 0,903), donc en retirant le signal. À la place, deux changements :
>
> 1. H3/H4, parts réalistes des usages : baisser la part de l'éclairage (de
>    l'ordre de 10–20 % de la consommation du bâtiment ; ordres de grandeur à
>    sourcer et à déclarer), avec un plancher nocturne réaliste (≈ 0,1–0,2,
>    éclairage de sécurité) et une base des prises tertiaires ≈ 0,4–0,5 (veille,
>    serveurs). Les valeurs exactes sont à proposer et à déclarer dans la spec.
> 2. H10 (a) révisé : la dégénérescence à exclure, ce sont des frères qui se
>    recopient, pas un enfant corrélé à son parent parce qu'il domine le
>    bâtiment (ce qui est réaliste). Nouveau critère (a) : pour chaque paire
>    d'usages frères et chaque saison, la corrélation au pas de 30 min dépasse
>    0,95 sur au plus 10 % des bâtiments (chauffage d'hiver non exempté ici,
>    puisqu'il s'agit de paires de frères). La corrélation enfant/parent reste
>    un diagnostic dans T11, sans être un critère. Trace cette révision dans la
>    spec comme « révisée après observation », avec cette justification.
>
> Si (a) révisé, (b), (c) ou (d) échouent avec les parts réalistes, réponds
> BLOQUÉ avec les valeurs mesurées, sans ajuster les paramètres pour passer.
>
> Ensuite : reporte la v4 dans plan.md, amende la spec, montre-moi le texte de la
> règle WIP avant de la committer, termine T1 avec les reviewers et poursuis C1'.

## Annexe C — Demande d'origine (v0)

> imaginons que j'aimerais créer une architecture transformer vierge, qui servirait de base pour un TSFM destiné à la prévision énergétique multi-échelle (éventuellement hiérarchique et avec de l'apprentissage multi-tâches entre les différents niveaux d'aggrégation si cela est pertinent : sous-comptage, bâtiment, poste/transformateur) à court-terme, et en parcourant la littérature et à partir d'un benchmark de modèles existants que l'on pourrait faire (Chronos 2, Times-FM 3, Toto et autres pertinents) d'identifier les éléments d'architecture les plus pertinents dans ce but (decoder-only, encoder-decoder, attention temporelle, attention de groupe...), le tout évidemment en s'appuyant sur une méthodologie scientifique rigoureuse et précise avec notamment :
>
> 1. La littérature, surtout les études d'ablation publiées par les auteurs eux-mêmes. Ce sont les seules à isoler un choix à budget égal.
> 2. Le benchmark zero-shot des modèles existants. Il sert de référence et d'objectif à atteindre, pas de preuve causale.
> 3. Des ablations contrôlées de ton propre squelette, entraîné from scratch avec données, budget et taille fixés, où l'on fait varier un seul axe à la fois.
>
> J'aimerais également un avis sur la pertinence et le réalisme d'une telle approche d'un point de vue méthodologique notamment

## Annexe D — Corrections et réponses de l'utilisateur (2e message, résumé fidèle)

Contenu intégré aux §1, §3 et §4. Points saillants :
- §0 Contexte : TSFM « Tiny » (AI.Grids, Pipeline B), spécialiste de 1 à 10 M ; dimensionnement traité dans une étude
  séparée ultérieure ; consommation au pas horaire ou de 30 min, horizon de 12 h à 1 semaine ; trajectoire multi-échelle →
  multi-tâches ENR → multimodal ; DR et météo intégrés plus tard sans refonte ; jumeau MLP-Mixer (TTM) avec le même
  tokeniseur, la même tête et la même loss.
- Corrections : M1 à M10 acceptées ou complétées comme au §3 ; ajout du journal de runs.
- Réponses 1 à 8 : comme au §4. L'utilisateur relira en priorité : le dimensionnement de la hiérarchie (Q2a), la
  définition de l'axe (a) après C0, et le traitement des quantiles dans la réconciliation (M6).
