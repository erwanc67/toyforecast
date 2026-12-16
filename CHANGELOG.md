# Cahier de labo

Une entrée par spec ou expérience, la plus récente en haut. Gabarit :

```
## AAAA-MM-JJ — <titre> (spec : specs/<slug>.md, exp : <exp_id>)
- Fait : ...
- Résultat clé : ... (lien results/<exp_id>/results.json)
- Échecs et impasses : ... (ce qui n'a pas marché et pourquoi — à ne pas retenter)
- Limites connues / questions ouvertes : ...
```

## 2026-12-16 — Programme tsfm-tiny-archi : proposition de révision v4 et T1 v2 (plan : programmes/tsfm-tiny-archi/plan.md v4, spec : specs/c1-socle.md)
- Fait :
  - spec C1 amendée (D1 à D8 acceptés) ; T5 et T6 suspendus le 2026-12-16 sur demande de l'utilisateur ;
  - programme scindé : projet A (squelette pré-entraînable, ce dépôt) et projet B (benchmark, dépôt séparé). Les
    éléments transférés sont archivés dans `notes/transfert-projet-B.md` (brouillon) ;
  - proposition v4 rédigée (cycles C1' à C5', catégories D et V), relue deux fois par reviewer-programme (0/100,
    puis 6/100) ; points du tour 2 corrigés sans 3e relecture (maximum atteint). **Validée le 2026-12-16** avec
    modifications (DR réaliste, schéma indépendant du stockage, licence provisoire) et reportée dans `plan.md`.
  - T1 v2 réimplémenté de zéro : d'abord 65 tests verts et 2 rouges (ancien H10 (a), seeds 0 et 1) ; après la
    décision de l'utilisateur (H3ter : parts réalistes, plancher d'éclairage 0,10/0,15, base des prises tertiaires
    0,45 ; H10 (a) révisé après observation, paires d'usages frères), 68 tests verts sans ajustement de paramètre
    (commit WIP 821dfe5, non relu). H10 (a) révisé à 0,000 et (c) à 1,000 sur les seeds 0 et 1 ; éclairage ≈ 12 %
    (résidentiel) et 17-18 % (tertiaire) du bâtiment. Diagnostic enfant/parent : prises d'été > 0,95 sur 32 % et 43 %
    des bâtiments (alerte T11 à juger) ;
  - relecture de conformité de T1, tour 1 : 50/100, un point majeur (tests de propriétés insensibles à la
    température moyenne et à la base des prises tertiaires), corrections en cours.
- Échecs et impasses :
  - Proposition « plancher d'éclairage 0,7, base des prises 1,0 » refusée par l'utilisateur : elle fait passer H10
    en aplatissant les profils (CV à 0,903). À ne pas retenter.
  - T1 v2 : avec les formes de H3 normalisées et des parts Dirichlet(2,2,2), l'éclairage domine la variance du
    bâtiment (corr. éclairage/bâtiment > 0,95 sur 43 à 67 % des bâtiments), et les prises tertiaires dominent en
    été (14 à 17 %). Les décalages, rampes et bruits de H3bis et H7bis ne suffisent pas. Piste testée hors dépôt :
    plancher d'éclairage 0,7 et base des prises 1,0. Décision à l'utilisateur.
- Limites connues / questions ouvertes : Q-v4-1 à Q-v4-11 (plan v4, §10) ; amendement de H3 pour T1.

## 2026-12-15 — Programme tsfm-tiny-archi, cycle C0 : cartographie (plan : programmes/tsfm-tiny-archi/plan.md, v3.5)
- Fait : 4 commandes `/research` et 3 lectures complémentaires, sans aucun calcul. Notes : `notes/tsfm-masque-decodage.md`,
  `notes/tsfm-groupe-hierarchique.md`, `notes/tsfm-fiches-modeles-B.md`, `notes/mint-shrink-estimateur.md`,
  `notes/toyforecast-cartographie.md`. E1 (niveau L) rempli élément par élément.
- Décisions de l'utilisateur :
  - axe (a) = masque causal vs bidirectionnel, référence bidirectionnelle, décodage en une passe, P = 16. E9 porte sur
    l'effet du masque à objectif et supervision fixés, jamais sur encoder-only vs decoder-only ;
  - attention de groupe selon le design de Chronos-2 ; plongement de niveau ;
  - estimation MinT : résidus de val-A normalisés par pas, 48 pas regroupés, pas de centrage, sensibilités λ sur
    31 vecteurs et WLS diagonale ;
  - liste B : Moirai 2.0 et TTM-r2 retirés, Chronos-3-tiny ajouté.
- Résultat clé (niveau L) :
  - aucune ablation publiée ne fait varier seul le masque, ni ne compare un modèle partagé à un modèle par niveau à
    budget égal : E6 et E9 apporteront une information nouvelle ;
  - le décodage en une passe est soutenu par des ablations partielles, avec un gain surtout aux horizons longs ;
  - la seule ablation à un facteur sur l'attention entre séries est celle de Toto 1.0 (+1,6 % de NLL sans elle) ;
  - la réconciliation a posteriori aide peu un modèle global (HierE2E, Sprangers).
- Échecs et impasses :
  - texte du JASA 2019 (MinT) inaccessible (403) : l'estimateur est vérifié sur le code hts, fabletools et Nixtla et sur
    la reformulation de 2021 ;
  - Moirai 2.0 n'est pas installable sous Python 3.13 (`torch<2.5`, `numpy~=1.26`) ;
  - TTM-r2 n'a pas de contexte 336 et ne produit pas de quantiles en zero-shot ;
  - une contradiction entre deux lectures de Moirai 1.0 (Table 7) a été levée : la ligne à 0,904 remplace l'encodage
    d'identité de variable, elle ne supprime pas l'attention entre séries.
- Limites connues / questions ouvertes :
  - aucun paquet de B installé, aucun coût CPU mesuré (à faire en C1) ;
  - licence TimesFM-3 non commerciale : poids jamais versionnés ni publiés ;
  - Chronos-3 active `cross_learning=True` par défaut : réglage à fixer en C2 ;
  - points ouverts : contrôle ×4 sur Jean Zay, robustesse à P = 8, TiRex-2, TTM avec le jumeau MLP-Mixer.

## 2026-12-13 — Chef de projet `/programme` et niveaux de preuve (branche feat/chef-de-projet)
- Fait : skill `/programme` (modes nouveau / continuer / statut / réviser) qui interprète une demande en texte libre,
  la soumet à un examen méthodologique, complète les inputs (`checklist-inputs.md`), découpe en cycles avec
  matrice de preuves (`plan-template.md`) et pilote les cycles entre sessions via `programmes/<slug>/plan.md` ;
  agent `reviewer-programme` ; niveaux de preuve L / B / A dans `methodo.md`, appliqués par `reviewer-methodo`
  et `analyste` ; gabarit de spec relié au programme.
- Correction : les sessions cloud ne peuvent pousser que sur la branche qu'elles attribuent (`claude/…`) ; la règle git
  devient « branche de travail » (branche de la session en cloud, `feat/<slug>` en local). Constaté lors de l'exercice
  « moyenne des 4 derniers mêmes jours de semaine ».
- Limites connues : non testé sur un vrai programme ; le premier test portera sur la demande « architecture TSFM ».

## 2026-12-13 — Automatisation git (branche feat/git-automation)
- Fait : `/pipeline` committe et pousse chaque tâche validée sur `feat/<slug>` et ouvre une PR (gabarit
  `.github/pull_request_template.md`) ; permissions git dans `.claude/settings.json` ; hook `guard_git.py`
  qui bloque push vers main, push forcé, --all/--mirror, suppression de branches distantes, merge/rebase sur main.
- Résultat clé : 13 commandes testées sur le hook : les 8 dangereuses sont bloquées, les 5 légitimes passent.
- Échecs et impasses : la protection de branche GitHub n'est pas appliquée sur un dépôt privé d'un compte gratuit
  (API : « Upgrade to GitHub Pro or make this repository public »). Les règles `deny` de Claude Code ne suffisent pas
  seules (un `git -C . push` les contourne, d'après la doc) : d'où le hook, qui analyse la commande.
- Limites connues : le hook reste une barrière côté agent ; seule une protection GitHub active empêche tout push sur main.

## 2026-12-13 — Mise en place de l'architecture v2
- Fait : règles par thème, documentaliste, spec avec protocole, 3 reviewers ordonnés, runner, analyste, registre.
- Résultat clé : smoke run de référence (persistance J-1 et naïf J-7) ; voir `tests/reference_scores.json`.
- Échecs et impasses : aucun pour l'instant.
- Limites connues : exécution CPU locale uniquement ; données synthétiques.
