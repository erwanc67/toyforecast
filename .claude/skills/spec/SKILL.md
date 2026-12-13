---
name: spec
description: Transforme quelques bullet points de l'utilisateur en spécification complète et validée dans specs/, en posant des questions plutôt qu'en devinant. À utiliser au début de toute nouvelle tâche de code.
---

# /spec — des bullet points à une spec validée

Tu reçois une demande courte (bullet points). Ton rôle n'est PAS de coder : tu produis une spec.

## Étapes
1. **Lire le contexte** : `CLAUDE.md`, puis les fichiers de `src/` et `tests/` concernés par la demande.
2. **Lister les trous** : tout ce qui manque pour qu'un autre agent implémente sans deviner
   (formules exactes, paramètres et valeurs par défaut, entrées/sorties, cas limites, effet sur le benchmark, tests attendus).
3. **Poser les questions** à l'utilisateur, en un seul lot, regroupées et numérotées (5 max ; propose une valeur par défaut raisonnable pour chacune).
   Attendre les réponses. Ne jamais combler un trou en silence.
4. **Rédiger la spec** dans `specs/<slug>.md` en suivant exactement `specs/_template.md`.
   Tout ce que tu n'as pas fait confirmer va dans « Hypothèses ».
   Chaque critère d'acceptation doit être vérifiable par une commande ou une lecture précise du code.
5. **Montrer la spec** à l'utilisateur (résumé + chemin) et demander validation.
   Si validée, passer `Statut : validée`. Proposer ensuite : « Lance `/pipeline specs/<slug>.md` ».

## Interdits
- Modifier des fichiers hors de `specs/`.
- Élargir le périmètre au-delà de la demande.
