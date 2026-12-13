# Moyenne des K derniers jours similaires comme baseline de prévision de charge résidentielle
- Question : la moyenne, créneau par créneau, des K derniers jours « similaires » (même jour de semaine ou même type de jour)
  est-elle une baseline pertinente pour la prévision J+1 de la charge d'un foyer, et comment la définir sans fuite du futur ?
- Date : 2026-12-13 · Sous-agents : litterature / cartographe (doc-libs non lancé : aucune librairie en jeu)

## Synthèse
- La baseline est définie de façon opérationnelle dans les règles de calcul des baselines DR (CBL) : 10-of-10, High 5 of 10,
  High 3 of 5 pondéré, 4/4. Les jours de la fenêtre y sont strictement antérieurs au jour prévu, et les jours d'événement et
  les fériés en sont exclus ([CAISO/Nexant 2017a](https://www.caiso.com/Documents/2017BaselineAccuracyWorkGroupFinalProposalNexant.pdf)).
  En prévision, on la trouve sous les noms « SMA-pW » ([Haben et al.](https://ar5iv.labs.arxiv.org/html/1804.02955))
  ou « N-same-day » ([Kychkin & Chasparis](https://arxiv.org/html/2501.19234v1)).
- Une seule comparaison lue oppose directement J-1, J-7 et la moyenne des p dernières semaines. Elle porte sur des agrégats
  basse tension d'environ 45 foyers, au pas horaire. SMA-4W y obtient un MAPE de 15,72, contre 18,67 pour J-7 et 20,26 pour J-1
  ([Haben et al.](https://ar5iv.labs.arxiv.org/html/1804.02955)). Aucune comparaison équivalente n'a été trouvée au niveau d'un foyer individuel.
- Les résultats divergent sur la définition du « jour similaire ». Sur 3 bâtiments, la moyenne des 10 derniers jours calendaires
  bat celle des mêmes jours de semaine ([Kychkin & Chasparis](https://arxiv.org/html/2501.19234v1)).
- Principal piège : l'ajustement intrajournalier des CBL utilise des heures du jour J. Il est inadmissible pour une prévision J+1.

## Documentation technique (API, versions, pièges)
Sans objet : l'implémentation n'utilise que numpy et pandas, déjà dans le dépôt. Aucune API externe n'a été documentée.

## Littérature
| Titre | Année | Lien | Protocole | Résultat clé | Limites |
|---|---|---|---|---|---|
| Short Term Load Forecasts of Low Voltage Demand and the Effects of Weather (Haben, Giasemidis, Ziel, Arora) | 2018 (arXiv ; IJF 2019) | [ar5iv 1804.02955](https://ar5iv.labs.arxiv.org/html/1804.02955) | 100 départs BT à Bracknell (Royaume-Uni), env. 45 foyers chacun, pas horaire. Test sur 53 jours (oct.–nov. 2015), horizons J+1 à J+4. Baselines LD (J-1), LW (J-7) et SMA-pW | MAPE : LD 20,26, LW 18,67, SMA-4W 15,72, SMA-5W 15,73. Le SMA à p optimisé sur la validation donne 15,80, ce qui n'améliore pas un p fixe | Une seule zone, test court en automne, fériés non traités, MAPE. **À vérifier** : comment LD est calculé au-delà de 24 h |
| Hourly STLF for Residential Buildings and Energy Communities (Kychkin, Chasparis) | 2025 | [arXiv 2501.19234](https://arxiv.org/html/2501.19234v1) | 3 bâtiments à Wels (Autriche), pas de 15 min, J+1 glissant, RMSE relatif | N-day (10 derniers jours) 0,621, N-same-day 0,731, XGBoost 0,659, LSTM 0,653 | 3 bâtiments seulement, N du N-same-day non précisé, période de test peu documentée |
| Next-day Load Forecasting with Smart Meter Data Using Global RNNs (Genov et al.) | 2023 (preprint) | [engrXiv](https://engrxiv.org/preprint/download/2863/5320/4160) | Données CER (Irlande), 909 foyers, pas de 30 min, test sur les 30 derniers jours, horizon 24 h | MAE : J-1 0,419, meilleur LSTM 0,331. Pas d'écart moyen notable entre les profils jour ouvré et week-end | Ni baseline « jours similaires » ni J-7. Un seul split |
| Load Forecasting for Households and Energy Communities: Are DL Models Worth the Effort? (Moosbrugger et al.) | 2025 | [arXiv 2501.05000](https://arxiv.org/html/2501.05000) | London Smart Meters, groupes de 1 à 100 foyers, J+1 sur 24 pas, test sur le 4e trimestre 2013, nMAE | J-7 : nMAE de 57,25 % pour 1 foyer, 12,79 % pour 50, 10,10 % pour 100. Avec moins de 6 mois de données, J-7 bat les modèles profonds | Ni baseline « moyenne de K jours » ni J-1. Un seul dataset |
| Household Electricity Demand Forecasting – Benchmarking (Veit et al.) | 2014 | [arXiv 1404.0200](https://arxiv.org/pdf/1404.0200) | 2 foyers (TUM, REDD), horizons de 15 min à 24 h, comparaison d'une stratégie « day type » et d'une fenêtre glissante | La stratégie « day type » améliore presque toutes les méthodes. Les méthodes battent rarement la persistance | 2 foyers, peu de données, persistance non journalière |
| CAISO Baseline Accuracy Work Group Proposal (Nexant) | 2017 | [PDF CAISO](https://www.caiso.com/Documents/2017BaselineAccuracyWorkGroupFinalProposalNexant.pdf) | Document normatif. En résidentiel, jours ouvrés : les 10 jours ouvrés précédents, hors événements et fériés, dont on garde les 5 plus chargés. Week-end : 3 jours sur 5 avec des poids 50/30/20. Ajustement sur le jour J | Recommandations de baselines par segment de clients | Pas d'évaluation détaillée |
| CAISO Baseline Accuracy Assessment (Bode, Ciccone, Nexant) | 2017 | [PDF CAISO](https://www.caiso.com/Documents/CaliforniaISOBaselineAccuracyAssessmentNexant.pdf) | Données horaires sur 2 ans, environ 104 000 clients, jours placebo à forte charge, agrégats de 500 sites, MPE et CV(RMSE) sur la fenêtre de l'événement | Résidentiel climatisé : la baseline 10/10 a un biais de −12,7 à −13,7 %. Les variantes proposées le ramènent à −1,5 à −4 % | Erreur mesurée sur la fenêtre de l'événement seulement, sur agrégats et jours atypiques, avec ajustement sur le jour J : non transposable à une prévision J+1 |
| When Bias Matters (Wijaya, Vasirani, Aberer), IEEE TSG | 2014 | [notice EPFL](https://infoscience.epfl.ch/record/197120?ln=en) | Seuls la notice et le résumé ont été lus | Pour le profit, le biais de la baseline compte plus que sa précision | Méthodes et chiffres **à vérifier** |
| Review of Low Voltage Load Forecasting (Haben et al.) | 2021 | [ar5iv 2106.00006](https://ar5iv.labs.arxiv.org/html/2106.00006) | Revue, lue à environ 45 % | Les moyennes simples sont des benchmarks exigeants. Au niveau d'un foyer, les erreurs ponctuelles souffrent de la « double pénalité » | Recommandations non lues |

**Contradictions, conservées et non tranchées**
- Définition du « jour similaire ». Chez Haben (agrégats, Royaume-Uni), la moyenne des mêmes jours de semaine bat J-7 et J-1.
  Chez Kychkin (3 bâtiments), les 10 derniers jours calendaires battent les mêmes jours de semaine.
  Chez Genov (CER), il n'y a pas d'écart moyen notable entre jour ouvré et week-end.
- Classement J-1 / J-7. J-7 bat J-1 chez Haben. Genov et Moosbrugger n'utilisent chacun qu'une seule des deux baselines.
- Les protocoles ne sont pas comparables entre eux (métriques, agrégation, durée du test, horizons) : aucun chiffre n'est transposable d'une étude à l'autre.

## Dans le dépôt (réutilisable / à étendre)
- `src/toyforecast/data.py:8,11-46` : 48 pas par jour (pas de 30 min), 120 jours par défaut à partir du 2025-01-01 (un mercredi).
  Les week-ends ont un facteur 1,15 sur la charge de journée. Pas de jour férié.
  Événements DR de 18 h à 20 h sur des jours tirés au hasard, avec une réduction de 30 %. La colonne `dr` existe mais n'est pas transmise aux modèles.
- `src/toyforecast/models.py` : interface `fit(train)` / `predict(history, horizon)`. `_future_index` est réutilisable.
  `SeasonalNaive` suppose un historique sans trou qui se termine à minuit.
  Le registre `MODELS` instancie les modèles sans argument (`cls()`), donc une entrée par valeur de K.
- `src/toyforecast/benchmark.py:13-19` : `rolling_day_ahead` passe à `predict` uniquement `series.iloc[:start]`, ce qui garantit structurellement l'absence de fuite.
  `run()` évalue tous les modèles sur les mêmes instants.
- `src/toyforecast/run_experiment.py` : la config ne transmet aucun paramètre de modèle.
  Un modèle ajouté à `MODELS` est pris en compte automatiquement quand `models: null`.
- Tests à étendre :
  - le patron de non-fuite de `tests/test_core.py:56` ;
  - `tests/reference_scores.json`, en ajoutant le nouveau modèle sans modifier les entrées existantes
    (exemple de valeurs actuelles, seed 42 sur 120 jours : nMAE de 0,1197 pour J-1 et 0,1185 pour J-7) ;
  - le test oracle `tests/test_oracle.py:20`.

## Implications pour le protocole
- La moyenne ne doit porter que sur des jours strictement antérieurs au jour prévu, sans aucun ajustement intrajournalier
  de type CBL. C'est cohérent avec la garde de `rolling_day_ahead`.
- Les CBL excluent les jours d'événement de la moyenne ([CAISO 2017a](https://www.caiso.com/Documents/2017BaselineAccuracyWorkGroupFinalProposalNexant.pdf)).
  Dans le dépôt, cette exclusion exigerait de transmettre `dr` aux modèles. Les jours DR passés sont connus au moment de la
  prévision, donc l'exclusion ne crée pas de fuite.
- K : la valeur de 4 est cohérente avec l'optimum de 4 à 5 semaines observé par Haben, et Haben n'observe aucun gain en optimisant p.
  Si K est sélectionné, il doit l'être sur la validation, jamais sur le test.
  Avec des jours de même jour de semaine, l'historique requis est d'au moins 7K jours, soit 28 jours pour K = 4.
- Métriques : MAE et nMAE plutôt que MAPE. Le biais moyen serait informatif, mais il est hors du jeu de métriques actuel.
- Ordre de grandeur : aucune référence lue ne porte sur un foyer individuel. Le gain est à mesurer et non à présupposer.
  Une fois en place, cette baseline devient une « baseline forte » au sens de la règle sur les gains suspects.

## Incertain / à vérifier
- Comment Haben calcule LD (J-1) pour des horizons au-delà de 24 h.
- La valeur de N du modèle N-same-day chez Kychkin.
- Méthodes et chiffres de Wijaya et al. 2014 : seul le résumé a été lu.
- Repérés mais non ouverts : Mohajeryami (variantes High, Low et Mid X of Y en résidentiel), PJM « High 4 of 5 »,
  NYISO CBL, Todd et al. (LBNL, spillover), Wang & Tang (arXiv 2011.10681), Meyer et al. (arXiv 2410.09487).
- La transposabilité aux données synthétiques du dépôt, dont la saisonnalité hebdomadaire se réduit à un facteur 1,15 le week-end :
  la différence entre « même jour de semaine » et « jour ouvré / week-end » y est probablement faible.
  C'est une hypothèse, pas un résultat.

## Sources
- [Haben et al. 2018, arXiv:1804.02955](https://ar5iv.labs.arxiv.org/html/1804.02955)
- [Kychkin & Chasparis 2025, arXiv:2501.19234](https://arxiv.org/html/2501.19234v1)
- [Genov et al. 2023, engrXiv](https://engrxiv.org/preprint/download/2863/5320/4160)
- [Moosbrugger et al. 2025, arXiv:2501.05000](https://arxiv.org/html/2501.05000)
- [Veit et al. 2014, arXiv:1404.0200](https://arxiv.org/pdf/1404.0200)
- [CAISO/Nexant 2017a, BAWG Proposal](https://www.caiso.com/Documents/2017BaselineAccuracyWorkGroupFinalProposalNexant.pdf)
- [CAISO/Nexant 2017b, Baseline Accuracy Assessment](https://www.caiso.com/Documents/CaliforniaISOBaselineAccuracyAssessmentNexant.pdf)
- [Wijaya et al. 2014, notice EPFL](https://infoscience.epfl.ch/record/197120?ln=en)
- [Haben et al. 2021, revue, arXiv:2106.00006](https://ar5iv.labs.arxiv.org/html/2106.00006)
