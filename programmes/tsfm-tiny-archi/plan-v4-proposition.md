# Programme : Squelette transformer pré-entraînable pour un modèle de fondation énergie léger (projet A) — proposition de révision v4

- Slug : `tsfm-tiny-archi` · Statut : **proposition (v4), non validée**. Le plan en vigueur reste `plan.md` v3.7.
- Date : 2026-12-16 · Base : `plan.md` v3.7 (commit 3e5ecde)
- Demande de révision : recopiée en annexe A

## 1. Objectif et livrables
**Objectif.** Concevoir, justifier, implémenter, tester et livrer un squelette transformer **vierge et
pré-entraînable** pour un modèle de fondation léger (1 à 10 M de paramètres), souverain, frugal et spécialisé énergie
(in-domain, multi-échelle). Le programme **ne produit aucune conclusion comparative** : les comparaisons (benchmark B,
ablations A, affirmations E2 à E11) passent au **projet B** (dépôt séparé), qui installe ce squelette depuis un tag Git.

**Livrables**
1. Socle réduit : générateur synthétique v2, splits et garde du test, J-1 et J-7, métriques minimales, runner et
   `runs.csv`, **schéma de données canonique** (C1').
2. **Dossier de conception** : une fiche de décision par composant, chacune avec son niveau de preuve explicite (C2').
3. Package : `nn.Module` + `PyTorchModelHubMixin`, chaque option étant un réglage de config, avec les tests unitaires
   et le coût mesuré par option (C3').
4. Vérification de fonctionnement sur le corpus synthétique et boucle de pré-entraînement multi-jeux, prête pour DDP
   (C4').
5. Tag `v0.1`, fiche du modèle et **contrat avec le projet B** (`docs/contrat-projet-B.md`) (C5').

**Exigences d'architecture** (reprises de v3.7 §1, avec un changement)
- Backbone interchangeable (jumeau MLP-Mixer ultérieur) ; tokenisation, tête quantile (9) et loss pinball communes.
- **Changement v4** : le canal de covariables (passées et futures connues : DR, météo, calendrier) devient un
  **élément obligatoire** de l'architecture, désactivable par config, et non plus un canal « désactivé ». Finalité :
  une prévision *flexibility-aware*.
- Device paramétrable ; torch pur (API du mixin vérifiée, spec C1 §2 q0).

## 2. Questions de recherche
- Q1 : Pour chaque composant, quelle valeur de référence et quelles options exposer, et sur quel niveau de preuve
  repose chaque choix (ablation publiée forte ou faible, analogie de domaine, intuition) ?
- Q2 : Le squelette implémenté respecte-t-il ses invariants : formes, absence de fuite du futur, isolation des
  groupes, causalité du masque causal, respect de la disponibilité des covariables, décompte des paramètres et des
  FLOPs ?
- Q3 : La configuration de référence et chaque option s'entraînent-elles sans divergence, et la référence
  dépasse-t-elle le seuil de fonctionnement (WQL relatif à J-7 < 1 sur val-B, à tous les niveaux) ?
  Il s'agit d'un **test de fonctionnement, pas d'un classement**.
- Q4 : Le contrat (schéma canonique, métriques de référence, format de `runs.csv`, versionnement) suffit-il pour
  que le projet B branche un jeu réel sans modifier A ?

## 3. Corrections méthodologiques (examen de la demande v4)
| # | Problème relevé | Pourquoi c'est important | Correction proposée | Coût | Décision |
|---|---|---|---|---|---|
| V4-M1 | **Classement implicite en C4'.** Des courbes de loss par option, ou une référence ajustée après avoir vu C4', deviennent de fait une comparaison sur val, sans protocole (une seed, pas d'IC) | Contredit « aucune conclusion comparative » ; biaise le projet B, qui hériterait d'une référence choisie sur nos données | Valeurs de référence **figées dans C2' avant tout entraînement**. C4' ne rapporte que réussi / échoué par critère ; aucun tableau trié et aucune métrique comparée entre options dans les rapports ; toute modification de la référence après C4' passe par `/programme réviser` | Nul | à décider |
| V4-M2 | **Fuite par le canal de covariables futures connues.** Une covariable observée seulement dans le passé (température mesurée), traitée comme connue dans le futur, fuit. Une « prévision » météo parfaite (oracle) rend le canal trivialement utile | Le canal est désormais obligatoire et sera réutilisé par B sur données réelles | **Masque de disponibilité par covariable** (`past_only`, `known_future`), dans le schéma et dans le modèle. Test par perturbation : modifier le futur d'une covariable `past_only` ne change pas la prévision. Covariables synthétiques de test avec une **erreur de prévision** (voir Q-v4-1). Test de branchement : une covariable informative fait baisser la loss d'entraînement par rapport à la même covariable permutée. C'est un test unitaire de fonctionnement, **sans valeur d'affirmation** | 1 à 2 tests ; covariables synthétiques (Q-v4-1) | à décider |
| V4-M3 | **« Le générateur produit déjà ce schéma » : inexact.** `HierData` a un `series_id` opaque, un niveau, un parent et des horodatages, mais pas de format long, pas de covariables exposées, pas de version de schéma | Le contrat avec B repose sur ce schéma | Nouvelle tâche C1' : schéma canonique versionné (`schema_version`), validateur et conversion `HierData` → schéma ; covariables et masques de disponibilité inclus | ≈ 1 tâche | à décider |
| V4-M4 | **Fiches de C2' sans règle de choix de la référence.** Une fiche « justifiée » par intuition peut être lue comme une preuve | Règle de `methodo.md` sur les affirmations causales | Chaque fiche : valeur de référence, options exposées, **règle de choix** (ablation publiée à budget égal > ablation partielle > analogie de domaine > coût et simplicité > intuition), **étiquette de preuve** (L-fort, L-faible, analogie, intuition), aucun verbe causal sans L-fort, ce que B devra tester (affirmation A future), coût. Relecture par `reviewer-programme` avec la consigne de vérifier la cohérence étiquette / formulation | Nul | à décider |
| V4-M5 | **Notes de C0 incomplètes pour C2'.** C0 couvre le masque et le décodage, l'attention de groupe et la tête multi-niveaux, et les modèles B. Ne sont pas couverts : covariables, encodage positionnel, normalisation, objectif de pré-entraînement, dimensionnement, mélange de données | Une fiche ne peut pas déclarer un niveau L sans lecture | C2' commence par 3 `/research` (inputs pré-rédigés au §6) | ≈ 2 à 3 h d'agents, aucun calcul | à décider |
| V4-M6 | **« Prêt pour DDP » invérifiable** sur une seule machine CPU | Le code ne doit pas changer pour Jean Zay | Test DDP en backend `gloo`, 2 processus CPU : gradients agrégés égaux (à tolérance déclarée) à ceux d'un processus unique sur le batch concaténé ; lancement par `torchrun` documenté | < 1 min de calcul | à décider |
| V4-M7 | **Décisions antérieures** (P3 : masque bidirectionnel en référence, décodage en une passe ; P = 16 ; contexte 336 et horizon 48 ; design de l'attention de groupe ; plongement de niveau ; pondération P4) | Les abandonner en silence contredirait C0 ; les garder comme « résultats » serait faux | Reprises comme **valeurs de référence de conception** (étiquette : L-faible ou analogie, d'après les notes de C0), à confirmer fiche par fiche en C2'. Elles sont aussi transférées à B (`notes/transfert-projet-B.md`) | Nul | à décider |
| V4-M8 | **Spec C1 en cours à réduire** | T5, T6, T8, T9 et une partie de T10 sortent du périmètre | Amender `specs/c1-socle.md` après validation de la v4 : retirer T5, T6, T8 et T9 (archivées dans la note de transfert) ; T10 limité à `[tsfm]` = torch, `huggingface_hub`, `safetensors` ; ajouter le schéma canonique (V4-M3) et les covariables synthétiques (Q-v4-1) | Amendement de spec ; T1 non touché | à décider |

## 4. Inputs validés
### 4.1 Repris de v3.7, toujours valables pour A
| Rubrique | Valeur | Source |
|---|---|---|
| Cadre | Bac à sable : synthétique, CPU local, plan transposable ; Jean Zay plus tard | v3.7 |
| Hiérarchie | Option A, 12 × 6 × (3 + 1) = 372 séries ; générateur v2 (spec C1 : H1 à H10, H3bis, H6bis, H7bis) | v3.7 + spec C1 (D1 à D8) |
| Période, splits | 2025-05-01 + 730 j ; train / val-A / val-B / test contigus (P6), règle origine + horizon ≤ fin du split | v3.7 |
| Origines | val-A : 1 par jour ; val-B et test : 4 par jour | v3.7 (P7) |
| Contexte / horizon / patch | 336 / 48 / P = 16 | v3.7 |
| Sortie | 9 quantiles (0,1 … 0,9) ; loss pinball | v3.7 |
| Implémentation | torch pur, config en dataclass, safetensors, `PyTorchModelHubMixin` ; device paramétrable | v3.6 + spec C1 |
| Reproductibilité torch | tolérances (a), (b) et (c) de la spec C1 ; aucune garantie entre machines | spec C1 |
| Jours fériés | Présents dans les données, non exposés aux modèles ; métriques hors jours fériés en sensibilité | spec C1 (D5) |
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
| Métriques minimales | WQL relatif à J-7, MASE, cohérence, erreur par pas ; sensibilité hors jours fériés | utilisateur (v4) + D5 |

### 4.3 Points à trancher (voir la synthèse en fin de document)
Q-v4-1 à Q-v4-8.

## 5. Matrice de preuves
Le programme ne vise plus d'affirmation comparative. Deux types d'éléments :
- **D (décision de conception)**, avec une étiquette de preuve. La catégorie « D » n'est pas un niveau L, B ou A :
  c'est un choix déclaré. Les étiquettes possibles sont L-fort, L-faible, analogie et intuition.
- **V (vérification)** : test de fonctionnement, réussi ou échoué, sans portée comparative.

| # | Élément | Type et étiquette | Cycle | Statut | Preuve |
|---|---|---|---|---|---|
| E1 | « Les auteurs de M rapportent que [élément] aide… » (C0) | L | C0 | **fait** | notes de C0 |
| D1…Dn | Une fiche par composant : tokenisation et patch, normalisation d'instance, encodage positionnel, masque (référence et option), attention temporelle et de groupe, canal de covariables, plongement de niveau, tête quantile, objectif de pré-entraînement, pondération multi-tâches, dimensionnement a priori, mélange de données | D + étiquette | C2' | à faire | dossier de conception |
| V1 | Le générateur v2 satisfait H10 (seeds 0 et 1) et le diagnostic T11 est produit | V | C1' | en cours | spec C1 |
| V2 | Le schéma canonique valide les données synthétiques et refuse les données mal formées | V | C1' | à faire | |
| V3 | Le squelette satisfait ses invariants : formes, non-fuite par perturbation, isolation des groupes, causalité du masque, disponibilité des covariables, paramètres et FLOPs conformes au calcul analytique | V | C3' | à faire | |
| V4 | La référence obtient un WQL relatif à J-7 < 1 sur val-B à chaque niveau, pour chacune de ses seeds (Q-v4-2) | V | C4' | à faire | |
| V5 | Chaque option s'entraîne sans divergence (Q-v4-2) | V | C4' | à faire | |
| V6 | DDP `gloo` à 2 processus : gradients égaux à ceux d'un processus unique, à tolérance déclarée | V | C4' | à faire | |
| V7 | Un projet tiers installe A depuis le tag et lit le schéma, les métriques et `runs.csv` sans modification (test d'installation dans un venv propre) | V | C5' | à faire | |

## 6. Cycles
| Cycle | Objectif (une décision ou un livrable) | Dépend de | Commandes | Budget | Critère de sortie | État |
|---|---|---|---|---|---|---|
| C0 | Cartographie initiale | — | /research ×4 | fait | — | **terminé** |
| C1' | Socle réduit figé (T1 à T4, T7, T10 réduit, T11, schéma canonique, covariables synthétiques) | C0 | /spec (amendement), /pipeline, /analyse | < 10 min de calcul | Tests verts ; V1 et V2 ; J-1 et J-7 scorés sur val-A et val-B ; diagnostic T11 jugé par l'utilisateur | en cours (T1) |
| C2' | Dossier de conception : valeurs de référence et options figées | C0, C1' (schéma) | /research ×3, puis /research « synthèse en fiches » | ≈ 3 h d'agents, aucun calcul | Une fiche par composant, conforme à V4-M4 ; relue par `reviewer-programme` ; validée par l'utilisateur | à faire |
| C3' | Squelette implémenté et testé | C2' | /spec, /pipeline | < 10 min de calcul (mesures de coût) | V3 ; coût (paramètres, FLOPs, temps de forward et backward) mesuré par option | à faire |
| C4' | Vérification de fonctionnement ; boucle de pré-entraînement | C3' | /spec, /pipeline, /analyse | ≈ 1 h CPU | V4, V5, V6 ; rapport sans classement | à faire |
| C5' | Livraison v0.1 et contrat B | C4' | /spec, /pipeline | aucun calcul | Tag `v0.1` ; fiche du modèle ; `docs/contrat-projet-B.md` ; V7 | à faire |

### C1' — Socle réduit
- Livrable : socle figé, schéma canonique.
- Inputs pré-rédigés (`/spec`, amendement de `specs/c1-socle.md`) :
  - retirer T5, T6, T8 et T9 (archivées) ; T10 : `[tsfm]` = torch, `huggingface_hub`, `safetensors` ; règle des
    commits WIP dans `.claude/skills/pipeline/SKILL.md` et `CLAUDE.md` ;
  - T4 réduit : WQL relatif, MASE, cohérence, erreur par pas, sensibilité hors jours fériés (NRMSE : Q-v4-6) ;
  - **nouvelle tâche « schéma canonique »** (V4-M3) : dataclass de schéma, `schema_version` en semver, colonnes
    `series_id` (opaque), `level`, `parent`, `timestamp`, `target`, covariables avec leur disponibilité (`past_only`
    ou `known_future`) ; validateur ; conversion depuis `HierData.model_view()` ; sérialisation sans nouvelle
    dépendance (Q-v4-5) ;
  - **nouvelle tâche « covariables synthétiques »** (Q-v4-1), désactivée par défaut pour que T1 reste inchangé ;
  - runner et `runs.csv` (T7) : colonnes inchangées, `schema_version` ajouté.
- Critère de sortie : tests verts, smoke < 30 s, V1, V2, J-1 et J-7 scorés, diagnostic T11 présenté.

### C2' — Conception
- Inputs pré-rédigés :
  - `/research Canal de covariables dans les TSFM et en prévision de charge : comment Chronos-2 (covariables par attention de groupe), TimesFM-3, Toto-2.0, TiRex-2 et Moirai traitent les covariables passées et futures connues (tokenisation, fusion, masques de disponibilité) ; ablations publiées (gain, conditions, à budget égal ou non) ; usage d'une météo prévue plutôt qu'observée, et effet de son erreur ; représentation d'événements DR annoncés ; ce que cela implique pour un modèle de 1 à 10 M.`
  - `/research Tokenisation, normalisation, position, tête et objectif pour un TSFM de 1 à 10 M : normalisation d'instance (RevIN, moyenne/échelle sur le contexte, robuste), plongement de patch, encodage positionnel (RoPE, appris, aucun) avec patchs, tête quantile vs distributionnelle, loss pinball vs alternatives, objectifs de pré-entraînement (prévision directe multi-patch, masquage, multi-horizon) ; ablations publiées et classe de preuve ; arguments propres à l'énergie (saisonnalités jour et semaine, thermosensibilité).`
  - `/research Dimensionnement a priori et mélange de données de pré-entraînement pour un TSFM de 1 à 10 M : lois d'échelle publiées pour les séries temporelles (familles Toto, TimesFM, TTM, autres), ratios tokens/paramètres rapportés, choix d_model, couches et têtes à 1, 2, 4 et 8 M ; mélange de données réelles et synthétiques (KernelSynth, données synthétiques de Chronos, autres) et ratios publiés ; jeux réels énergie ouverts et licences (OPSD, Liander 2024, BuildingsBench, autres).`
  - `/research Synthèse en fiches de décision` : une fiche par composant de la liste D (§5), au format V4-M4, à partir
    des notes de C0 et des 3 notes précédentes → `notes/conception-squelette.md`.
- Critère de sortie : fiches complètes ; `reviewer-programme` (au plus 2 tours) ; validation de l'utilisateur fiche par
  fiche (Q-v4-8).

### C3' — Implémentation
- Inputs pré-rédigés (`/spec`) :
  - `nn.Module` + `PyTorchModelHubMixin`, config en dataclass (sérialisée en JSON), poids en safetensors ; chaque
    option de C2' est un réglage de config ; backbone interchangeable avec une interface documentée ;
  - canal de covariables obligatoire (désactivable), masques de disponibilité (V4-M2) ;
  - tests : formes ; non-fuite par perturbation du futur de la cible et des covariables `past_only` ; isolation des
    groupes (perturber un groupe ne change pas l'autre) ; causalité du masque causal ; décompte des paramètres égal
    au calcul analytique ; FLOPs par formule déclarée, vérifiés par un compteur ; aller-retour `save_pretrained` /
    `from_pretrained` ;
  - coût mesuré par option : paramètres, FLOPs, temps de forward et backward sur 1 sous-arbre ;
  - contraintes : `[tsfm]` seulement ; suite par défaut < 120 s.
- Critère de sortie : V3.

### C4' — Vérification de fonctionnement
- Inputs pré-rédigés (`/spec`) :
  - boucle de pré-entraînement : chargeur multi-jeux à partir du schéma canonique, échantillonnage stratifié par niveau
    (P4), journal `runs.csv`, compatible `torchrun`/DDP ; test V6 ;
  - référence à ≈ 2 M (Q-v4-3), budget visé ≈ 5 min CPU par run, LR fixé par la fiche C2' (aucun sweep : pas de
    sélection) ; seeds selon Q-v4-2 ;
  - options : 1 seed chacune, critère de non-divergence (Q-v4-2) ;
  - rapport : réussi / échoué par critère, **aucune comparaison entre options** (V4-M1) ; test jamais lu (Q-v4-4).
- Critère de sortie : V4, V5, V6.

### C5' — Livraison
- Inputs pré-rédigés (`/spec`) : tag `v0.1` (semver) ; fiche du modèle (finalité, conditions, limites, rien
  d'entraîné de publié sauf décision Q-v4-7) ; `docs/contrat-projet-B.md` (installation depuis le tag, schéma et
  version, métriques de référence, format de `runs.csv`, politique de compatibilité) ; test V7.
- Critère de sortie : V7 ; PR relue par l'utilisateur.

## 7. Budget et risques
- **Calcul** : C1' < 10 min ; C2' aucun ; C3' < 10 min ; C4' ≈ 1 h (référence 3 seeds × 5 min ; options ≤ 8 × 1 seed ×
  5 min ; DDP < 1 min) ; C5' aucun. **Total ≈ 1,5 h CPU** (contre ≈ 8,5 à 9,9 h en v3.7).
- **Agents** : C2' ≈ 3 h ; les reviewers à chaque tâche.
- **Risques**
  - R1 — La référence ne passe pas V4 (WQL relatif ≥ 1 à un niveau) : diagnostic (sous-entraînement, P8), puis
    `/programme réviser` ; les valeurs de C2' ne sont pas retouchées en silence.
  - R2 — Une option diverge : corrigée comme un bogue si c'en est un ; sinon l'option est livrée « expérimentale »
    et signalée à B.
  - R3 — Le schéma canonique ne couvre pas un jeu réel de B : versionnement semver, évolutions compatibles en mineur.
  - R4 — Dérive du périmètre (options sans fin) : plafond d'options (Q-v4-3).
  - R5 — Corpus synthétique trop régulier ou dégénéré : générateur v2 et H10 sur deux seeds ; limite déclarée.
  - R6 — Licence : A est publié sous la licence de Q-v4-7 ; aucun poids tiers n'est inclus.

## 8. Relecture du plan
- reviewer-programme : (à venir)

## 9. Révisions
| Version | Date | Changement | Raison | Validé par l'utilisateur |
|---|---|---|---|---|
| v4 (proposition) | 2026-12-16 | Scission en projets A et B ; programme recentré sur la conception, l'implémentation et la livraison du squelette ; benchmark B, T5, T6, C3 à C5 et E2 à E11 transférés ; nouveaux cycles C1' à C5' ; canal de covariables obligatoire ; contrat avec B ; règle des commits WIP | Nouvelle contrainte de l'utilisateur (second projet lancé) | non |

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
