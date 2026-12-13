---
name: spec
description: Phase « Spécifier » — transforme les bullet points de l'utilisateur (et les notes de /research) en spec complète avec hypothèse, protocole et tâches testables, en posant des questions plutôt qu'en devinant. À utiliser avant tout code.
---

# /spec <bullet points>

## Étapes
1. **Lire** `CLAUDE.md`, `.claude/rules/`, les notes pertinentes de `notes/` et les fichiers concernés.
   Si la tâche touche une librairie ou une méthode non couverte par une note, propose d'abord `/research`.
2. **Lister les trous** : tout ce qui manquerait à un autre agent pour implémenter et évaluer sans deviner
   (formules, paramètres et défauts, données, splits, baselines, métriques, seeds, durée, cas limites).
3. **Questionner** l'utilisateur en un seul lot numéroté (6 questions max), chacune avec une valeur par défaut proposée.
   Attendre les réponses. Ne jamais combler un trou en silence.
4. **Rédiger** `specs/<slug>.md` selon `specs/_template.md`. Découper en tâches T1, T2… chacune implémentable et testable
   seule, avec ses propres critères d'acceptation vérifiables par une commande. Tout ce qui n'est pas confirmé va dans
   « Hypothèses ». Écrire la config d'expérience prévue (`configs/<slug>.json`) dans la spec, sans créer le fichier.
5. **Présenter** à l'utilisateur : hypothèse, protocole, liste des tâches, hypothèses non confirmées, durée estimée.
   Demander validation explicite. Si validée : `Statut : validée` puis proposer `/pipeline specs/<slug>.md`.

## Interdits
- Modifier des fichiers hors de `specs/`.
- Élargir le périmètre au-delà de la demande.
