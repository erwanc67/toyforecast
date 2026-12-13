# Règles de calcul (toujours chargées)

- Exécution **locale sur CPU uniquement** pour l'instant (pas de GPU). Un cluster GPU pourra être branché plus tard
  sur l'étape « runner » sans changer le reste du pipeline.
- Smoke run (`configs/smoke.json`) : doit tourner en moins de 30 s. Le lancer avant toute expérience complète.
- Toute expérience complète : durée estimée écrite dans la spec. Au-delà de 10 minutes, demander l'accord de l'utilisateur.
- Dépendances autorisées : numpy, pandas (+ pytest, ruff en dev). Demander avant d'en ajouter une.
- Seul le runner `python -m toyforecast.run_experiment` écrit dans `results/` et `experiments/registry.csv`.
