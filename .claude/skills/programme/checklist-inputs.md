# Checklist des inputs d'un programme de recherche

Pour chaque rubrique : est-elle donnée par l'utilisateur, déductible sans ambiguïté du dépôt ou du CHANGELOG,
ou manquante ? Seules les rubriques manquantes et structurantes font l'objet d'une question.

## Objet
- Objectif final et livrables attendus
- Affirmations visées (ce qui doit pouvoir être écrit à la fin)
- Lien avec des travaux ou décisions antérieurs

## Données
- Jeux de données (nom, période, pas de temps) et droits d'usage / confidentialité
- Échelles ou niveaux d'agrégation (foyer, bâtiment, poste, DSO…)
- Découpage temporel (train / val / test, holdout saisonnier)
- Données de pré-entraînement éventuelles, et risque de recouvrement avec le test (contamination)

## Tâche de prévision
- Horizon(s) et pas de temps, longueur de contexte
- Type de prévision : ponctuelle, quantiles, distribution
- Covariables : lesquelles, connues à quel moment (passées / futures connues)

## Modèles et méthodes
- Modèles ou familles à couvrir, baselines obligatoires
- Contraintes : from scratch, librairies imposées, licences
- Plage de tailles de modèle et justification attendue

## Évaluation et décision
- Métriques (et agrégation : par série, par échelle, globale)
- **Critère de décision** : ce qui permet de dire qu'une option est retenue (métrique, seuil, compromis précision / coût)
- Nombre de seeds, tests statistiques éventuels
- Niveau de preuve exigé pour chaque affirmation (L, B, A)

## Ressources
- Calcul disponible (CPU / GPU, heures), budget par cycle
- Échéances (conférence, revue, rapport de projet)
- Ce qui doit rester sous la décision de l'utilisateur au-delà des portes habituelles
