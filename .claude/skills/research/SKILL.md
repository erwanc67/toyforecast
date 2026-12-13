---
name: research
description: Phase « Comprendre » — documente une question avant toute spec en lançant en parallèle les sous-agents doc-libs, litterature et cartographe, puis écrit une note sourcée dans notes/. À utiliser dès qu'une tâche touche une librairie, une méthode ou un résultat de la littérature.
---

# /research <question ou sujet>

## Étapes
1. **Cadrer** : reformule la question en une phrase et liste ce qu'il faut savoir pour pouvoir écrire une spec.
   Si la question est trop vague pour être cherchée, demande une précision à l'utilisateur avant de lancer quoi que ce soit.
2. **Lancer en parallèle** (dans le même message) seulement les sous-agents utiles :
   - `doc-libs` si une librairie ou une API est concernée (nommer les librairies) ;
   - `litterature` si une méthode, un protocole ou un résultat publié est concerné ;
   - `cartographe` pour ce qui existe déjà dans le dépôt (presque toujours).
3. **Fusionner** leurs comptes rendus dans `notes/<slug>.md` selon le gabarit ci-dessous.
   Ne garde que ce qui est sourcé. Les contradictions entre sources sont conservées et signalées, pas tranchées.
4. **Rendre** à l'utilisateur : la synthèse en 5 lignes, la section « Incertain / à vérifier »,
   et la proposition « Prêt pour `/spec` » ou « il manque X ».

## Gabarit de note
```
# <Sujet>
- Question : ...
- Date : AAAA-MM-JJ · Sous-agents : doc-libs / litterature / cartographe

## Synthèse
## Documentation technique (API, versions, pièges) — chaque point avec [source](url)
## Littérature (tableau : titre | année | lien | protocole | résultat clé | limites)
## Dans le dépôt (réutilisable / à étendre)
## Implications pour le protocole
## Incertain / à vérifier
## Sources
```

## Interdits
- Écrire du code ou modifier autre chose que `notes/`.
- Citer une référence qu'aucun sous-agent n'a ouverte.
