---
paths:
  - "src/toyforecast/data.py"
  - "src/toyforecast/split.py"
  - "data/**/*"
---

# Règles sur les données (chargées quand on touche aux données)

- Ce dépôt n'utilise que des **données synthétiques** générées par `make_household_load`. Aucune donnée réelle n'y entre.
- Les données brutes, si un jour présentes dans `data/raw/`, sont en lecture seule : on ne les modifie jamais.
- Tout prétraitement est une fonction testée, appliquée de la même façon à tous les modèles.
- Les statistiques de normalisation sont calculées sur le train uniquement.
- Pas d'interpolation ou de remplissage qui utilise des valeurs futures.
