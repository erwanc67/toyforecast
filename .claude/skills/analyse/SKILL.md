---
name: analyse
description: Phase « Capitaliser » — fait analyser une expérience par l'agent analyste, présente le rapport et les signaux suspects, puis met à jour CHANGELOG.md et la spec après validation de l'utilisateur. À utiliser après chaque expérience.
---

# /analyse <exp_id>

1. Vérifier que `results/<exp_id>/` existe et que l'exp_id figure dans `experiments/registry.csv`.
2. Déléguer à `analyste` avec l'exp_id.
3. Présenter à l'utilisateur : résumé, tableau principal, **signaux suspects en premier**, observé vs hypothèses.
4. Demander à l'utilisateur son interprétation et s'il valide l'entrée CHANGELOG proposée (il peut la corriger).
5. Après validation seulement : ajouter l'entrée en tête de `CHANGELOG.md` (y compris les échecs et impasses),
   passer la spec à `Statut : terminée (exp <exp_id>)`, committer.
6. Proposer la suite : merge de la branche (décision de l'utilisateur), nouvelle expérience, ou `/research`.
