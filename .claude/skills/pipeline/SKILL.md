---
name: pipeline
description: Exécute une spec validée de specs/ via la boucle implémentation → run → review, en déléguant aux sous-agents implementer et reviewer. À utiliser après /spec.
---

# /pipeline <chemin de la spec>

## Préconditions
- La spec existe et porte `Statut : validée`. Sinon : s'arrêter et renvoyer vers `/spec`.
- Créer une branche git `feat/<slug>` avant toute modification.

## Boucle (2 tours de correction maximum)
1. **Implémentation** : déléguer au sous-agent `implementer` en lui passant le chemin de la spec
   (et, au tour 2+, le rapport du reviewer).
2. **Review** : déléguer au sous-agent `reviewer` en lui passant le chemin de la spec.
   Il ne voit pas la conversation d'implémentation : c'est voulu.
3. Si le verdict est `APPROUVÉ` : sortir de la boucle.
   Si `CHANGEMENTS DEMANDÉS` : renvoyer le rapport à `implementer` et recommencer.
   Si le reviewer signale une **ambiguïté de la spec** : s'arrêter et poser la question à l'utilisateur.

## Fin
- Committer sur la branche avec un message qui cite la spec.
- Rendre à l'utilisateur : le tableau des critères d'acceptation (✅/❌), le résultat du benchmark,
  le nombre de tours, et tout point resté ouvert. Ne jamais déclarer « terminé » si un critère est ❌.
