# toyforecast

Bac à sable pour apprendre un pipeline d'agents Claude Code : **spec → implémentation → run → review**.

## Le pipeline
1. `/spec` + tes bullet points : Claude lit le repo, te pose ses questions, écrit `specs/<slug>.md`. Tu valides.
2. `/pipeline specs/<slug>.md` : le sous-agent `implementer` code et teste, puis le sous-agent `reviewer`
   (indépendant, lecture seule) vérifie chaque critère d'acceptation. Deux tours de correction au maximum.
3. Tu relis le diff et la PR.

Garde-fou automatique : le hook `.claude/hooks/post_edit.py` lance `ruff` après chaque fichier modifié.

## Fichiers des agents
- `CLAUDE.md` : contexte et règles du projet
- `.claude/skills/spec/`, `.claude/skills/pipeline/` : les deux commandes
- `.claude/agents/implementer.md`, `.claude/agents/reviewer.md` : les sous-agents
- `.claude/settings.json` : le hook

## Premier exercice proposé
```
/spec
- ajouter un modèle "moyenne des 4 derniers mêmes jours de semaine"
- l'ajouter au benchmark
```
