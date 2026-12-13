# Spec : <titre court>

- Statut : brouillon | validée
- Demande d'origine (bullet points de l'utilisateur, recopiés tels quels) :
  - ...

## Objectif
Une ou deux phrases : ce qui doit exister à la fin et pourquoi.

## Questions posées et réponses
| Question | Réponse de l'utilisateur |
|---|---|
| ... | ... |

## Hypothèses (à valider explicitement)
- H1 : ...

## Périmètre
- Inclus : ...
- Hors périmètre : ...

## Changements prévus
| Fichier | Changement |
|---|---|
| `src/toyforecast/...` | ... |
| `tests/...` | ... |

## Contraintes méthodologiques applicables
Rappeler les règles de `CLAUDE.md` concernées (fuite d'information, splits, seeds, mêmes instants d'évaluation).

## Critères d'acceptation (vérifiables un par un)
- [ ] CA1 : ...
- [ ] CA2 : `python -m pytest -q` passe
- [ ] CA3 : `ruff check src tests` ne signale rien
- [ ] CA4 : `python -m toyforecast.benchmark` affiche la nouvelle ligne / colonne attendue
