# Cahier de labo

Une entrée par spec ou expérience, la plus récente en haut. Gabarit :

```
## AAAA-MM-JJ — <titre> (spec : specs/<slug>.md, exp : <exp_id>)
- Fait : ...
- Résultat clé : ... (lien results/<exp_id>/results.json)
- Échecs et impasses : ... (ce qui n'a pas marché et pourquoi — à ne pas retenter)
- Limites connues / questions ouvertes : ...
```

## 2026-12-13 — Mise en place de l'architecture v2
- Fait : règles par thème, documentaliste, spec avec protocole, 3 reviewers ordonnés, runner, analyste, registre.
- Résultat clé : smoke run de référence (persistance J-1 et naïf J-7) ; voir `tests/reference_scores.json`.
- Échecs et impasses : aucun pour l'instant.
- Limites connues : exécution CPU locale uniquement ; données synthétiques.
