# Spec : <titre court>

- Statut : brouillon | validée | terminée (exp <exp_id>)
- Notes utilisées : `notes/<sujet>.md` (ou « aucune — justification »)
- Programme : `programmes/<slug>/plan.md`, cycle C<n> (ou « hors programme »)
- Affirmations visées et niveau de preuve fourni (L / B / A) : ...
- Demande d'origine (bullet points de l'utilisateur, recopiés tels quels) :
  - ...

## 1. Hypothèse
Ce qu'on cherche à montrer ou à mesurer, en une ou deux phrases falsifiables.

## 2. Questions posées et réponses
| # | Question | Réponse de l'utilisateur |
|---|---|---|

## 3. Hypothèses non confirmées (à valider explicitement)
- H1 : ...

## 4. Protocole
- Données : générateur, n_days, paramètres
- Split : fractions val/test (temporel, contigu)
- Modèles comparés : nouveaux + baselines obligatoires (persistance J-1, naïf J-7)
- Horizon et mode d'évaluation : J+1 glissant, mêmes instants pour tous
- Métriques : MAE, RMSE, nMAE (agrégation : ...)
- Seeds : [...] (≥ 3)
- Config prévue (`configs/<slug>.json`) :
  ```json
  {"name": "<slug>", "spec": "specs/<slug>.md", "seeds": [0, 1, 2], "n_days": 120, "models": null}
  ```
- Durée estimée : ... (au-delà de 10 min : accord explicite requis)
- Ce qui serait un résultat suspect : ...

## 5. Périmètre
- Inclus : ...
- Hors périmètre : ...

## 6. Tâches
### T1 — <titre>
- Fichiers : `src/...`, `tests/...`
- Critères d'acceptation :
  - [ ] T1-CA1 : ... (commande de vérification : `...`)
  - [ ] T1-CA2 : `python -m pytest -q` passe
### T2 — ...

## 7. Critères globaux
- [ ] `ruff check src tests` ne signale rien
- [ ] Smoke run OK sur dépôt propre
- [ ] `tests/reference_scores.json` inchangé (ou changement justifié dans CHANGELOG)
