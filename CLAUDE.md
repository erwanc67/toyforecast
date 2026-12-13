# toyforecast — bac à sable du pipeline d'agents de recherche

Package Python de prévision de charge d'un foyer sur **données synthétiques**. Sert à roder le pipeline
comprendre → spécifier → construire → vérifier → expérimenter → capitaliser, avant de l'appliquer au code de thèse.

## Commandes
- Installer : `pip install -e ".[dev]"`
- Tests : `python -m pytest -q`  ·  Lint : `ruff check src tests`
- Smoke run (rapide, CPU) : `python -m toyforecast.run_experiment configs/smoke.json`
- Expérience : `python -m toyforecast.run_experiment configs/<nom>.json`

## Où sont les choses
- `src/toyforecast/` : code (data, split, models, metrics, benchmark, run_experiment)
- `configs/` : une config JSON par expérience · `results/<exp_id>/` : sorties du runner (ne jamais éditer à la main)
- `specs/` : specs validées · `notes/` : notes de documentation et de littérature (avec sources)
- `CHANGELOG.md` : cahier de labo · `experiments/registry.csv` : registre des expériences (écrit par le runner)

## Règles d'or (détail dans `.claude/rules/`)
1. Si une information manque ou est ambiguë : **poser la question à l'utilisateur**, ne jamais deviner en silence.
2. Pas de code sans spec validée dans `specs/`. Pas d'ajout hors périmètre.
3. Les chiffres viennent du runner (`results/`), jamais d'un résumé rédigé par un agent.
4. Ne jamais inventer une référence, une API ou un résultat. Ce qui n'est pas vérifié est marqué « à vérifier ».
5. Ne jamais déclarer une tâche terminée si un test ou un critère d'acceptation échoue.
6. Consigner dans `CHANGELOG.md` ce qui a été fait, ce qui a échoué et pourquoi.
7. Git : travailler sur la **branche de travail** — dans une session cloud, la branche attribuée par la session
   (souvent `claude/…`) ; en local, `feat/<slug>`. Committer et pousser chaque étape validée, ouvrir une PR vers `main`.
   Jamais de push vers `main`, de push forcé ni de merge : le merge est la décision de l'utilisateur.

## Point d'entrée
- Demande large ou en texte libre → `/programme <demande>` (découpage en cycles, examen méthodologique, plan).
- Tâche déjà bien délimitée → `/research`, `/spec`, `/pipeline`, `/analyse` directement.
