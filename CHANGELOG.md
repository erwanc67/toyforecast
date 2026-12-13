# Cahier de labo

Une entrée par spec ou expérience, la plus récente en haut. Gabarit :

```
## AAAA-MM-JJ — <titre> (spec : specs/<slug>.md, exp : <exp_id>)
- Fait : ...
- Résultat clé : ... (lien results/<exp_id>/results.json)
- Échecs et impasses : ... (ce qui n'a pas marché et pourquoi — à ne pas retenter)
- Limites connues / questions ouvertes : ...
```

## 2026-12-13 — Automatisation git (branche feat/git-automation)
- Fait : `/pipeline` committe et pousse chaque tâche validée sur `feat/<slug>` et ouvre une PR (gabarit
  `.github/pull_request_template.md`) ; permissions git dans `.claude/settings.json` ; hook `guard_git.py`
  qui bloque push vers main, push forcé, --all/--mirror, suppression de branches distantes, merge/rebase sur main.
- Résultat clé : 13 commandes testées sur le hook : les 8 dangereuses sont bloquées, les 5 légitimes passent.
- Échecs et impasses : la protection de branche GitHub n'est pas appliquée sur un dépôt privé d'un compte gratuit
  (API : « Upgrade to GitHub Pro or make this repository public »). Les règles `deny` de Claude Code ne suffisent pas
  seules (un `git -C . push` les contourne, d'après la doc) : d'où le hook, qui analyse la commande.
- Limites connues : le hook reste une barrière côté agent ; seule une protection GitHub active empêche tout push sur main.

## 2026-12-13 — Mise en place de l'architecture v2
- Fait : règles par thème, documentaliste, spec avec protocole, 3 reviewers ordonnés, runner, analyste, registre.
- Résultat clé : smoke run de référence (persistance J-1 et naïf J-7) ; voir `tests/reference_scores.json`.
- Échecs et impasses : aucun pour l'instant.
- Limites connues : exécution CPU locale uniquement ; données synthétiques.
