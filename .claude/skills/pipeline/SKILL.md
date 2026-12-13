---
name: pipeline
description: Phases « Construire », « Vérifier » et « Expérimenter » — exécute une spec validée tâche par tâche (implementer → contrôles → reviewer-spec → reviewer-methodo + reviewer-code), puis lance smoke run et expérience via le runner avec accord de l'utilisateur. À utiliser après /spec.
---

# /pipeline <chemin de la spec>

## Préconditions
- La spec porte `Statut : validée`. Sinon : stop, renvoyer vers `/spec`.
- Créer la branche `feat/<slug>` depuis `main` avant toute modification.

## Pour chaque tâche T1, T2… (dans l'ordre)
1. **Implémentation** : déléguer à `implementer` (spec + identifiant de tâche). S'il répond BLOQUÉ : poser sa question
   à l'utilisateur, ne pas répondre à sa place.
2. **Contrôles** : relancer soi-même `python -m pytest -q`, `ruff check src tests`,
   `python -m toyforecast.run_experiment configs/smoke.json`. Si échec : retour à l'implémentation.
3. **Conformité** : déléguer à `reviewer-spec`. Tant que le verdict n'est pas CONFORME, ne pas lancer les autres reviewers.
4. **Fond** : déléguer **en parallèle** (même message) à `reviewer-methodo` et `reviewer-code`.
5. **Porte de qualité** : la tâche passe si les trois scores sont ≥ 80 et qu'aucun problème « bloquant » ne reste.
   Sinon, renvoyer les rapports à `implementer` et recommencer à l'étape 2.
   **Au plus 3 tours** par tâche : au-delà, s'arrêter et soumettre les rapports à l'utilisateur pour décision.
   Toute « ambiguïté de spec » arrête la boucle : poser la question à l'utilisateur.
6. **Commit** sur la branche : `T<n>: <titre> (spec specs/<slug>.md)`.

## Avant de déclarer la construction terminée
Se poser explicitement, et répondre par écrit :
- Chaque critère d'acceptation de chaque tâche est-il ✅ avec une preuve ?
- Le smoke run tourne-t-il sur un dépôt propre (`dirty: false`) ?
- Quelque chose a-t-il été ajouté hors spec ?
Si une réponse est non : ce n'est pas terminé.

## Expérience
1. Créer `configs/<slug>.json` tel que décrit dans la spec, le committer.
2. Montrer la config et la durée estimée à l'utilisateur et **demander l'accord** pour lancer l'expérience complète.
3. Lancer `python -m toyforecast.run_experiment configs/<slug>.json`, puis committer `results/<exp_id>/`
   et `experiments/registry.csv`.
4. Proposer `/analyse <exp_id>`.

## Rendu final
Tableau des tâches (scores des 3 reviewers, nombre de tours), critères ✅/❌, exp_id, points ouverts.
