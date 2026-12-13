# toyforecast — architecture v2 du pipeline d'agents de recherche

Bac à sable pour roder un pipeline d'agents Claude Code adapté à la recherche, avant de l'appliquer au code de thèse.
Exécution **locale sur CPU** ; un cluster GPU pourra être branché plus tard sur l'étape « runner ».

## Les phases et les commandes

| Phase | Commande | Qui travaille | Ta validation |
|---|---|---|---|
| Piloter (programme) | `/programme <demande en texte libre>` puis `/programme continuer <slug>` | session principale (chef de projet) → examen méthodologique, questions, `programmes/<slug>/plan.md` ; `reviewer-programme` relit le plan | **accepter ou refuser chaque correction, répondre aux questions, valider le plan** |
| Comprendre | `/research <sujet>` | `doc-libs`, `litterature`, `cartographe` en parallèle → `notes/<sujet>.md` | relire « Incertain / à vérifier » |
| Spécifier | `/spec <bullet points>` | session principale (te pose ses questions) → `specs/<slug>.md` | **valider spec + protocole** |
| Construire / Vérifier | `/pipeline specs/<slug>.md` | `implementer` → contrôles → `reviewer-spec` → `reviewer-methodo` ∥ `reviewer-code` (≥ 80/100, ≤ 3 tours) | trancher si escalade |
| Expérimenter | (dans `/pipeline`) | runner `python -m toyforecast.run_experiment` → `results/<exp_id>/` + registre | **accord avant l'expérience complète** |
| Capitaliser | `/analyse <exp_id>` | `analyste` → `reports/<exp_id>.md` | **interprétation, CHANGELOG, merge** |

`/programme` s'utilise pour toute demande plus large qu'une tâche : il découpe en cycles, pré-rédige les inputs
de chaque commande et tient le plan à jour d'une session à l'autre (une session par cycle conseillée).
Les affirmations sont rattachées à un niveau de preuve (L littérature, B benchmark de systèmes, A ablation contrôlée,
voir `.claude/rules/methodo.md`).

## Garde-fous automatiques (hooks, pas des agents)
- Après chaque fichier modifié : `ruff` (`.claude/hooks/post_edit.py`).
- Avant que Claude rende la main : si du Python a changé, `pytest` doit passer (`.claude/hooks/stop_check.py`).
- Oracle : `tests/test_oracle.py` vérifie que les baselines retrouvent `tests/reference_scores.json`,
  que le runner est reproductible et qu'il fonctionne sur plusieurs configurations.

## Mémoire du projet
- `CHANGELOG.md` : cahier de labo, y compris les échecs et impasses.
- `experiments/registry.csv` : une ligne par expérience (commit, config, seeds, meilleur modèle), écrite par le runner.
- `notes/` : documentation et littérature sourcées. `reports/` : rapports d'analyse.

## Règles
`CLAUDE.md` (court) + `.claude/rules/` : `methodo.md` et `compute.md` toujours chargées,
`data.md` chargée seulement quand on touche aux données.

## Premier exercice proposé
```
/research modèle naïf saisonnier par moyenne des K derniers jours similaires (prévision de charge résidentielle)
/spec
- ajouter un modèle "moyenne des 4 derniers mêmes jours de semaine"
- le comparer aux baselines dans le benchmark
/pipeline specs/<slug>.md
/analyse <exp_id>
```
