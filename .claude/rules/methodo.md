# Règles méthodologiques (toujours chargées)

- **Aucune fuite du futur** : pour prévoir l'instant t, un modèle n'utilise que des données strictement antérieures à t.
  Cela vaut aussi pour la normalisation, la sélection d'hyperparamètres et les covariables (ex. une alerte DR n'est
  utilisable que si elle était connue au moment de la prévision).
- **Splits temporels contigus** : train < val < test. Jamais de découpage aléatoire. Le test ne sert qu'à l'évaluation finale.
- **Comparaisons équitables** : tous les modèles sont évalués sur exactement les mêmes instants, le même horizon,
  et (pour les variantes entraînées) avec un budget de calcul comparable et déclaré.
- **Reproductibilité** : toute source d'aléa a une seed explicite ; une expérience = une config JSON versionnée.
- **Robustesse** : un résultat n'est rapporté qu'avec au moins 3 seeds (moyenne ± écart-type) ou une justification écrite.
- **Baselines obligatoires** : toute nouvelle méthode est comparée au moins à la persistance J-1 et au naïf J-7.
- **Gain suspect** : un gain > 30 % sur une baseline forte doit être traité comme une fuite possible jusqu'à preuve du contraire.
