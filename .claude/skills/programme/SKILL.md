---
name: programme
description: Chef de projet de recherche — interprète une demande en texte libre, la soumet à un examen méthodologique critique, complète les inputs manquants, la découpe en cycles /research → /spec → /pipeline → /analyse avec une matrice de preuves, fait relire le plan, puis pilote les cycles d'une session à l'autre. À utiliser pour toute demande plus large qu'une tâche, ou avec « continuer », « statut » ou « réviser ».
---

# /programme

Modes :
- `/programme <demande en texte libre>` : nouveau programme (étapes 1 à 8)
- `/programme continuer <slug>` : lance l'étape suivante du plan (section « Exécution »)
- `/programme statut <slug>` : résume l'état du plan sans rien lancer
- `/programme réviser <slug>` : propose une révision du plan après un résultat (section « Révision »)

Fichiers de référence : `checklist-inputs.md` et `plan-template.md` (dans ce dossier),
`.claude/rules/methodo.md` (dont les niveaux de preuve L / B / A).

Tu es le chef de projet. Tu ne codes pas et tu ne lances pas d'expérience toi-même : tu structures, tu critiques,
tu planifies et tu enchaînes les commandes existantes. L'utilisateur garde toutes les décisions.

## Nouveau programme

### 1. Interpréter
Reformule la demande en cinq rubriques et montre-les à l'utilisateur :
- **Objectif** : ce qui doit exister ou être su à la fin.
- **Questions de recherche** : numérotées Q1, Q2…, chacune formulée pour qu'une expérience ou une lecture puisse y répondre.
- **Affirmations visées** : ce que l'utilisateur voudra pouvoir écrire dans un papier (« l'élément X améliore Y sur Z »).
- **Livrables** : code, notes, benchmark, rapport, figure…
- **Ce qui existe déjà** : lis `CHANGELOG.md`, `notes/`, `specs/` et `programmes/` pour ne pas refaire ce qui a été fait ou tranché.

### 2. Examen méthodologique critique (avant tout découpage)
Examine la demande comme le ferait un relecteur exigeant, et cherche notamment :
- **Inférences confondues** : une conclusion attendue que le protocole envisagé ne peut pas soutenir
  (ex. déduire l'effet d'un élément d'architecture en comparant des modèles pré-entraînés qui diffèrent sur tout le reste).
  Vérifie chaque affirmation visée par rapport aux niveaux de preuve de `.claude/rules/methodo.md`.
- **Critère de décision absent** : « le meilleur » ou « le plus pertinent » sans métrique ni seuil ne permet de rien trancher.
- **Objectif non falsifiable** ou trop large pour le temps et le budget annoncés.
- **Baselines ou références manquantes**, et **équité** : budgets non comparables, protocoles zero-shot et fine-tuning mélangés.
- **Risques propres aux TSFM** : contamination possible des séries de test dans les corpus de pré-entraînement,
  fuite temporelle, choix d'échelles ou d'horizons qui favorisent un modèle.
- **Décisions antérieures contredites** sans le dire (CHANGELOG, notes, plans existants).

Présente le résultat sous le titre « Corrections méthodologiques proposées ». Pour chaque point : le problème,
pourquoi il compte, la correction proposée, et ce que la correction coûte (temps, budget, périmètre).
Si rien n'est à corriger, dis-le en une ligne. Ne corrige rien en silence : l'utilisateur accepte ou refuse chaque point.

### 3. Compléter les inputs
Compare la demande, corrigée, à `checklist-inputs.md`. Pose en **un seul lot** les questions sur ce qui manque
(8 au maximum, les plus structurantes d'abord), chacune avec une valeur par défaut proposée et justifiée.
Tu peux grouper ce lot avec les corrections de l'étape 2. Attends les réponses. Ne devine jamais un input structurant
(données, échelles, horizons, critère de décision, budget).

### 4. Dimensionner
- Si la demande tient en une seule tâche (une spec de 1 à 4 tâches, sans dépendance entre plusieurs décisions) :
  ne crée pas de programme. Propose directement `/research …` ou `/spec …` avec les inputs déjà rédigés, et arrête-toi là.
- Sinon : découpe en cycles (étape 5).

### 5. Planifier
Écris `programmes/<slug>/plan.md` en suivant `plan-template.md` :
- **Cycles** C0, C1… : chacun produit une décision ou un livrable précis, a ses dépendances, ses commandes
  (`/research`, `/spec`, `/pipeline`, `/analyse`), ses inputs **pré-rédigés** (question de recherche, bullet points de spec),
  un budget (durée, calcul) et un critère de sortie vérifiable.
- **Matrice de preuves** : pour chaque affirmation visée, le niveau de preuve exigé (L, B ou A), le cycle qui doit le fournir
  et, ensuite, le statut.
- Règles de découpage : un cycle = une décision ; la cartographie (`/research`) précède tout code ; un cycle de référence
  (benchmark B) précède les ablations (A) quand des modèles existants servent d'objectif ; un axe d'ablation par spec ;
  pas plus de 6 cycles dans un premier plan (les suivants viendront par révision).
- Réponses déjà données : recopie-les dans le plan, pour que `/spec` ne repose pas les mêmes questions.

### 6. Faire relire le plan
Délègue à `reviewer-programme` avec le chemin du plan. Corrige les points bloquants ; les autres sont présentés
à l'utilisateur avec le plan. Au plus 2 tours de relecture.

### 7. Faire valider
Présente : la synthèse du plan (tableau des cycles), la matrice de preuves, les corrections acceptées, le budget total,
les risques, et le score du relecteur. Demande une validation explicite. Si validé : `Statut : validé`.

### 8. Committer
Committe `programmes/<slug>/plan.md` (`PROG <slug>: plan validé`) et pousse sur la branche de travail
(voir les règles git de `/pipeline`). Indique à l'utilisateur la commande pour lancer le premier cycle :
`/programme continuer <slug>`, de préférence dans une nouvelle session par cycle.

## Exécution (`/programme continuer <slug>`)
1. Lis `programmes/<slug>/plan.md`, `CHANGELOG.md` et l'état git. Identifie l'étape suivante : le premier cycle
   dont les dépendances sont satisfaites et qui n'est pas terminé, puis, dans ce cycle, la première commande non faite.
2. Annonce en deux lignes ce que tu vas lancer et avec quels inputs, puis lance la commande en lui passant
   les inputs pré-rédigés du plan. Toutes les validations prévues par la commande restent obligatoires
   (questions de `/spec`, accord avant expérience, interprétation de `/analyse`).
3. À la fin de chaque commande, mets à jour le plan : état du cycle, liens (note, spec, exp_id, rapport, PR),
   décision prise, et statut des affirmations concernées dans la matrice de preuves. Committe (`PROG <slug>: C<n> …`).
4. Enchaîne la commande suivante du même cycle si l'utilisateur est d'accord. Quand le cycle est terminé :
   s'arrête, résume la décision, et propose soit le cycle suivant (dans une nouvelle session), soit `/programme réviser`
   si le résultat change la donne.

## Révision (`/programme réviser <slug>`)
Après un résultat inattendu, une impasse ou une nouvelle contrainte : propose une modification du plan
(cycles ajoutés, supprimés ou réordonnés, affirmations reformulées ou abandonnées), avec sa justification,
puis repasse par `reviewer-programme` et par la validation de l'utilisateur. Garde l'historique des versions
du plan dans sa section « Révisions ». Ne modifie jamais un plan validé sans accord.

## Interdits
- Écrire du code ou des specs à la place des commandes dédiées.
- Lancer un cycle dont le plan n'est pas validé.
- Formuler une affirmation causale que le niveau de preuve obtenu ne permet pas.
