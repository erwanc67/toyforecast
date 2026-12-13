---
name: pipeline
description: Phases « Construire », « Vérifier » et « Expérimenter » — exécute une spec validée tâche par tâche (implementer → contrôles → reviewer-spec → reviewer-methodo + reviewer-code), puis lance smoke run et expérience via le runner avec accord de l'utilisateur. À utiliser après /spec.
---

# /pipeline <chemin de la spec>

## Préconditions
- La spec porte `Statut : validée`. Sinon : stop, renvoyer vers `/spec`.
- Déterminer la **branche de travail** :
  - **session cloud** (la session indique une branche de travail, souvent `claude/…`, et ne peut pousser que sur elle) :
    utiliser cette branche telle quelle, sans en créer d'autre ;
  - **local** : mettre `main` à jour (`git switch main && git pull --ff-only`), puis `git switch -c feat/<slug>`,
    ou reprendre la branche si elle existe déjà.
  En cas de doute sur la branche à utiliser : demander à l'utilisateur avant le premier commit.
- Dans la suite, `<branche>` désigne cette branche de travail.

## Règles git (non négociables)
- On ne travaille, ne committe et ne pousse **que** sur `<branche>`. Jamais de push vers `main`, jamais de push forcé,
  jamais de `gh pr merge` : le merge est la décision de l'utilisateur. Le hook `.claude/hooks/guard_git.py` bloque ces commandes.
- Un commit = une tâche validée par les reviewers (ou une expérience). Jamais de commit avec des tests qui échouent.
- Format du message :
  ```
  T<n>: <titre court> (spec specs/<slug>.md)

  Critères : T<n>-CA1 ✅, T<n>-CA2 ✅ …
  Reviews : spec <s>/100 · méthodo <m>/100 · code <c>/100 · tours : <k>
  ```
  suivi des lignes d'attribution demandées par la session, s'il y en a.
- Pousser après chaque commit : `git push -u origin <branche>`, pour que l'utilisateur suive l'avancement sur GitHub.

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
6. **Commit et push** sur la branche, au format ci-dessus.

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
   et `experiments/registry.csv` (message : `EXP <exp_id>: <slug> (spec specs/<slug>.md)`) et pousser.
4. Proposer `/analyse <exp_id>`.

## Pull request
Une fois toutes les tâches validées (et l'expérience faite si la spec en prévoit une) :
1. Écrire le corps de la PR dans un fichier temporaire, en suivant `.github/pull_request_template.md` (spec, tableau
   des tâches et scores, critères ✅/❌, exp_id et chiffres clés copiés depuis `results/`, points ouverts, ce que
   l'utilisateur doit vérifier), puis ouvrir la PR vers `main` :
   - session cloud (GraphQL indisponible) : `gh api repos/<owner>/<repo>/pulls -f title="<titre>" -f head=<branche> -f base=main -F body=@<fichier>`
   - ailleurs : `gh pr create --base main --head <branche> --title "<titre>" --body-file <fichier>`
   Si aucune ne fonctionne, donner le lien `https://github.com/<owner>/<repo>/compare/main...<branche>`
   et le corps de PR prêt à coller.
2. Si `/analyse` est lancée ensuite, ses commits (rapport, CHANGELOG) vont sur `<branche>` et complètent la PR.
3. Ne jamais merger. Annoncer : « PR ouverte, à relire et merger par toi ».

## Rendu final
Lien de la PR, tableau des tâches (scores des 3 reviewers, nombre de tours), critères ✅/❌, exp_id, points ouverts.
