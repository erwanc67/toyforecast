# Protocole de référence OPSD, v0 (point de contrôle indicatif)

Statut : **proposition reconstruite**. Le script d'origine du résultat « NRMSE médian ≈ 75,6 % » n'a pas été retrouvé. Ce protocole devient la référence déclarée du benchmark. L'écart avec 75,6 % est rapporté à titre indicatif et n'est **pas** un critère d'acceptation (correction M3).

## 1. Données

- Source : Open Power System Data, *Household Data*, version 2020-04-15 (licence CC-BY ; attribution dans `opsd/README_opsd_household_data_2020-04-15.txt`).
- Fichier : `household_data_15min_singleindex.csv` ; horodatage `utc_timestamp` = début de période, en UTC.
- Les colonnes sont des **compteurs cumulés en kWh**. L'énergie par pas est la différence première.
- Séries retenues : les 6 foyers résidentiels `DE_KN_residential{1..6}`. Les bâtiments `industrial*` et `public*` sont exclus de la tâche « foyer ».

| Foyer | Période `grid_import` | PV | Export mesuré | Heures valides (horaire) |
|---|---|---|---|---|
| residential1 | 2015-05-21 → 2017-03-12 | oui | non | 15 871 |
| residential2 | 2015-04-15 → 2017-02-01 | non | non | 15 796 |
| residential3 | 2016-02-28 → 2017-07-08 | oui | oui | 11 902 |
| residential4 | 2015-10-10 → 2018-02-04 | oui | oui | 20 358 |
| residential5 | 2015-10-26 → 2019-05-01 | non | non | 30 802 |
| residential6 | 2015-10-24 → 2018-04-08 | oui | oui (depuis 2016-05-13) | 21 532 |

Mesuré sur le fichier : aucune différence négative dans les compteurs résidentiels. Une part des valeurs est interpolée par OPSD (colonne `interpolated`) : rapporter cette part par foyer.

## 2. Cibles

- **Tâche de contrôle (T-ctrl)** : cible = `grid_import`, l'énergie importée du réseau. C'est la cible la plus probable du résultat d'origine. **À confirmer par Erwan.** Pour les foyers avec PV (1, 3, 4, 6), c'est une charge nette d'autoconsommation, pas la consommation.
- **Tâche consommation (T-cons)**, distincte : consommation = import + PV − export, seulement là où les trois sont mesurés (residential3, 4, 6 sur leur période commune). residential1 est exclu de T-cons faute d'export mesuré.

## 3. Prétraitement

1. Énergie par quart d'heure = `diff()` du compteur. Une différence négative (remise à zéro) donne NaN.
2. Agrégation **horaire** : somme des 4 quarts d'heure, et NaN si l'un manque (`min_count=4`). Unité : kWh/h.
3. Le travail se fait en UTC. Les variables calendaires éventuelles sont calculées en Europe/Berlin.
4. Pas d'imputation de la cible. Le contexte suit la règle du §4.

## 4. Découpage et origines

- Par foyer, ordre chronologique. Les premiers 80 % de la plage horaire valide forment l'historique, les 20 % restants le test.
- Origines : chaque jour à **00:00 Europe/Berlin** dans la période de test, stride 24 h.
- Contexte : les 168 h qui précèdent l'origine. Il peut déborder sur l'historique, puisque c'est du passé.
- Horizon : 24 h.
- Une origine est retenue si sa cible des 24 h est complète et si son contexte compte au plus 5 % de NaN. Dans ce cas, le contexte est imputé par interpolation linéaire, et cette imputation est déclarée. Rapporter le nombre d'origines retenues et rejetées par foyer.

## 5. Modèle

- `amazon/chronos-2` : révision Hugging Face et version de `chronos-forecasting` figées et rapportées. Le chef de projet a signalé le passage de la librairie à la 3.0.0 : rapporter la version utilisée et, si possible, la dernière 2.x en sensibilité.
- Univarié, aucune covariable, prévision indépendante de la composition du batch (`cross_learning=False`), quantiles 0,1 à 0,9, prévision ponctuelle = médiane (q0,5).

## 6. Métriques

- **NRMSE (point de contrôle)** : pour chaque foyer h, `NRMSE_h = 100 × RMSE_h / mean(y_h)`, où RMSE et moyenne sont calculées sur l'ensemble des (origine × pas d'horizon) du test de h. On rapporte la **médiane sur les 6 foyers**.
- Variantes rapportées en sensibilité : NRMSE normalisé par l'étendue (max − min sur le test), NRMSE moyenné par origine au lieu d'être poolé, résolution 15 min.
- On rapporte aussi la MAE, le skill MAE relatif au seasonal naive journalier et la CRPS/WQL.

## 7. Lecture du point de contrôle

L'écart avec 75,6 % est présenté avec ses causes candidates : la cible (import ou consommation), les foyers inclus, la résolution, la définition du NRMSE, la version du modèle, les origines du split et le traitement des trous. Une note antérieure signale que les statistiques publiées sur OPSD présentaient déjà des écarts avec les données : c'est une raison de plus pour s'en tenir à un contrôle indicatif.
