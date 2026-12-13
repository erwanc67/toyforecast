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

## Niveaux de preuve
Toute affirmation d'un rapport, d'une note, d'un plan ou d'une PR est rattachée à un niveau de preuve :
- **L — littérature** : un ou plusieurs papiers lus. Les ablations publiées (un seul facteur varie, à budget égal)
  sont le niveau L le plus fort ; les comparaisons entre systèmes publiées sont plus faibles.
- **B — benchmark de systèmes** : comparaison de modèles existants (pré-entraînés ou non) sur nos données. Elle établit
  qu'un *système* est meilleur dans nos conditions. Elle ne permet **pas** d'attribuer ce gain à un élément particulier,
  car les systèmes diffèrent à la fois par l'architecture, la taille, les données et le budget de pré-entraînement,
  la tokenisation et l'exposition possible à nos séries de test.
- **A — ablation contrôlée** : notre propre modèle, un seul facteur varie, les autres (données, taille ou FLOPs,
  budget d'entraînement, protocole) sont fixés et déclarés, au moins 3 seeds.

Règles :
- Une affirmation **causale** sur un élément (« X améliore Y ») exige le niveau A, ou L avec une ablation publiée
  dans un contexte comparable, en le disant.
- Une affirmation fondée sur B seul se formule comme une comparaison de systèmes (« le modèle M obtient… »).
- Un résultat B ou A obtenu avec un modèle pré-entraîné s'accompagne d'une vérification ou d'une discussion
  de la contamination possible des séries de test.
