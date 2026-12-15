# Attention de groupe (inter-séries) dans les TSFM et prévision hiérarchique neuronale
- Question : quelles ablations publiées portent sur l'attention de groupe / inter-séries des TSFM, et sur l'apprentissage
  hiérarchique (modèle partagé ou par niveau, bout-en-bout, réconciliation BU / MinT sur la médiane, pondération des
  niveaux) ? Quel design reproduire pour l'attention de groupe et pour la tête multi-niveaux, à quel coût ?
- Date : 2026-12-14 · Sous-agents : litterature (doc-libs et cartographe non utiles ici : fiches des modèles en 3/4,
  dépôt en 4/4)
- Programme : `tsfm-tiny-archi`, cycle C0, commande 2/4 (affirmation E1 ; designs pour C3 et C4)

## Synthèse
- **Attention inter-séries** : une seule ablation publiée la retire à paramètres et pas d'entraînement fixés. C'est Toto
  1.0, avec +1,6 % de NLL sans elle, une NLL de pré-entraînement mesurée sur des données d'observabilité ; les seeds ne
  sont pas déclarées. Le reste se répartit ainsi :
  - modes d'inférence (Chronos-2) ;
  - remplacements de composant (Moirai, iTransformer) ;
  - comparaisons de systèmes (TimesFM-3, Toto 2.0).

  L'effet publié va de faible (Toto, Chronos-2 multivarié) à fort (iTransformer, Moirai), sur des protocoles non
  comparables.
- **Design de référence** : celui de Chronos-2. Des identifiants de groupe donnent un masque 2D ; l'attention
  temporelle et l'attention de groupe alternent ; le RoPE ne s'applique qu'en temps ; il n'y a **aucun encodage de
  position dans le groupe** (invariance par permutation) ; des groupes de tailles variables coexistent dans un même batch.
- **Hiérarchique** : **aucune ablation « modèle partagé vs modèle par niveau à budget égal »** trouvée. Sprangers et al.
  2024 comparent les scénarios Separate, Global et BU avec LightGBM, à budgets non égalisés.
- **Réconciliation a posteriori sur une base globale** : elle n'aide pas, ou aide moins que le BU ou le bout-en-bout.
  - HierE2E : la projection OLS dégrade DeepVAR sur 5 jeux sur 5.
  - Sprangers : Global + MinT-shrink reste derrière le BU.
  - La base locale ARIMA de HierarchicalForecast, où MinT ≥ BU, n'est pas notre cas.
- **Quantiles** : ils ne sont pas additifs. Réconcilier la médiane ne rend pas les autres quantiles cohérents (SHARQ),
  ce qui conforte P2.

## Documentation technique (API, versions, pièges)
Hors objet (fiches des modèles : commande 3/4). Détail de design relevé dans les papiers : voir « Implications ».

## Littérature
### Partie 1 — Attention inter-séries
| Titre | Année | Lien | Protocole | Résultat clé | Limites |
|---|---|---|---|---|---|
| Chronos-2 (Ansari et al.) | 2025 | [arXiv 2510.15821](https://arxiv.org/html/2510.15821v1) | 120 M (Small 28 M), 21 quantiles, pinball ; fev-bench, GIFT-Eval, Chronos Bench II ; multivarié de pré-entraînement entièrement synthétique | fev-bench SQL : win rate 90,7 %, skill 47,3 % ; GIFT-Eval WQL skill 51,4 %. ICL (groupe) vs univarié, mêmes poids : gain « modeste » sur le multivarié (26 tâches), plus fort sur les contextes courts, maximal avec covariables. Valeurs seulement en figures (3 et 4), **à vérifier** | Mode d'inférence, pas d'entraînement sans groupe ; les auteurs invoquent Takens pour expliquer le faible gain multivarié |
| Toto 1.0 (Cohen et al.) | 2025 | [arXiv 2505.14766](https://arxiv.org/html/2505.14766v2) | Annexe E, Table 19 : un composant retiré à la fois, 75 k pas, meilleure NLL de validation | Sans attention variate-wise (toutes les couches temporelles, paramètres constants) : **+1,6 % NLL** ; sans causal scaling +27,3 % ; sans mélange de Student-T +27,2 % ; sans loss robuste +11,1 % | NLL de pré-entraînement seulement ; seeds non déclarées ; ratio 11:1 temps/variable issu d'une recherche d'hyperparamètres |
| Toto 2.0 (Khwaja et al.) | 2026 | [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2) | Recherche d'hyperparamètres sur un proxy de 10 M : cadence de la couche variate (toutes les 2/3/4/6/12 couches) | Meilleure configuration : couche variate **en dernier** ; cadence et chiffres **non rapportés** | Aucune ablation multivarié vs univarié publiée |
| TimesFM-3 (blog Google Research) | 2026 | [blog](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/) | 330 M ; attention temporelle causale alternée avec une attention variate pleine | Le multivarié améliore l'univarié, sans chiffres | Comparaison de systèmes |
| Moirai 1.0 (Woo et al.) | 2024 | [arXiv 2402.02592](https://arxiv.org/html/2402.02592) | MoiraiSmall (14 M), Monash, MAE normalisée | Complet 0,655 ; any-variate attention (biais binaire même/autre variable + RoPE, séries aplaties) **remplacée par des plongements de variable appris additifs** : 0,904 ; sans packing 0,785 | Ablation sur Monash, majoritairement univarié ; support limité de la haute dimension (attention quadratique sur la séquence aplatie). **Voir la contradiction signalée plus bas** |
| iTransformer (Liu et al.) | 2023-24 | [arXiv 2310.06625](https://arxiv.org/html/2310.06625v4) | Lookback 96, horizons 96 à 720, 5 seeds | Table 3 : attention sur les variables + FFN temporel, ECL 0,178 MSE contre 0,202 en attention temporelle ; Traffic 0,428 vs 0,863 ; Weather : FFN/FFN légèrement meilleur (0,248) | Entraînement depuis zéro par jeu ; budget non déclaré |
| UniTST (Liu et al.) | 2024 | [arXiv 2406.04975](https://arxiv.org/html/2406.04975) | Attention plate sur (variable × patch) avec k dispatchers | Weather 0,242 vs 0,247 MSE avec / sans dispatchers, mémoire 5,1 vs 9,2 Go ; ECL et Traffic en dépassement mémoire sans dispatchers | Pas d'ablation temps / variable séparés |
| Crossformer (Zhang et Yan, ICLR 2023) | 2023 | [GitHub](https://github.com/Thinklab-SJTU/Crossformer) (README seul) | Two-Stage Attention : inter-temps puis inter-dimensions, routeurs | — | Papier non lu |
| CARD (Xue et al.) | 2023 | [arXiv 2305.12095](https://arxiv.org/abs/2305.12095) (résumé) | Attention « channel-aligned » | — | Résumé seulement |

### Partie 2 — Prévision hiérarchique
| Titre | Année | Lien | Protocole | Résultat clé | Limites |
|---|---|---|---|---|---|
| HierE2E (Rangapuram et al., ICML) | 2021 | [PMLR v139](https://proceedings.mlr.press/v139/rangapuram21a.html) | Labour, Traffic, Tourism(-L), Wiki ; CRPS ; 5 runs | CRPS Hier-E2E / DeepVAR (global, non projeté) / DeepVAR+ (projection à la prédiction) : Labour 0,0340 / 0,0382 / 0,0433 ; Traffic 0,0376 / 0,0400 / 0,0434 ; Tourism-L 0,1520 / 0,1581 / 0,1882 ; Wiki 0,2038 / 0,2294 / 0,2439. **La projection a posteriori dégrade sur 5 jeux sur 5** | Projection orthogonale (OLS), pas MinT ; covariance diagonale ; réglages séparés |
| Rangapuram et al. (AISTATS) | 2023 | [PMLR v206](https://proceedings.mlr.press/v206/rangapuram23a/rangapuram23a.pdf) (p. 1 à 8) | Hiérarchies temporelles ; un RNN par niveau + GCN + projection ; CRPS, 5 runs | Elec-15min (370 clients) : 0,114 vs DeepAR 0,127 | Hiérarchie temporelle, pas transversale ; tableau d'ablation non lu |
| SHARQ (Han, Dasgupta, Ghosh) | 2021 | [arXiv 2102.12612](https://arxiv.org/abs/2102.12612) (p. 1 à 6) | Pinball + pénalité de cohérence pondérée par niveau | Un quantile n'est pas additif ; « réconcilier la moyenne ne suffit pas » en probabiliste | Chiffres réels non lus ; cohérence approchée |
| PROFHiT (Kamarthi et al., KDD) | 2023 | [arXiv 2206.07940](https://arxiv.org/html/2206.07940v4) | 5 seeds, CRPS | Gains moyens de 41 à 88 % en CRPS ; sans cohérence, meilleur sur FB-Survey (1,17 vs 1,43), moins bon sur les jeux strictement cohérents | λ à régler par jeu ; hypothèse gaussienne |
| DPMN (Olivares et al., IJF) | 2023 | [arXiv 2110.13179](https://arxiv.org/abs/2110.13179) (résumé) | CRPS | ≈ −11,8 % (Tourism), −8,1 % (Favorita), non significatif (Traffic) | Données de comptage |
| CLOVER (Olivares et al.) | 2023-24 | [arXiv 2307.09797](https://arxiv.org/html/2307.09797v4) | 5 runs, sCRPS ; facteurs gaussiens aux feuilles, S·b | ≈ −15 % de sCRPS en moyenne, +8 % sur Labour ; perte **sans pondération de niveau** | Gaussien |
| Hierarchical Forecasting at Scale (Sprangers et al., IJF) | 2024 | [arXiv 2310.12809](https://arxiv.org/html/2310.12809v2) | M5 et bol.com, LightGBM, 10 seeds, RMSE relative au BU | Total : BU + perte hiérarchique 0,87 ; Separate 1,35 → MinT-shrink 1,15 ; **Global (tous niveaux) 1,46 → MinT-shrink 1,30** ; Global très instable selon la seed (σ 6,60 vs 0,21) ; aucun bénéfice des modèles séparés | Prévision ponctuelle, arbres ; budgets non égalisés |
| HierarchicalForecast (Olivares et al.) | 2022 | [arXiv 2207.03517](https://arxiv.org/html/2207.03517v6) | AutoARIMA, sCRPS, 10 seeds | BU vs MinTrace : Traffic 0,067 vs 0,050 ; Wiki2 0,417 vs 0,352 ; égalité sur Labour et Tourism-S | Base locale |
| Global tree forecasters collapse at the hierarchical aggregate (Islam et Mohammed) | 2026 | [arXiv 2609.27912](https://arxiv.org/html/2609.27912) | Leave-one-out | Un modèle global à arbres s'effondre à l'agrégat hors support ; un scaling par série corrige | Arbres ; un seul préprint ; conflit d'intérêts déclaré |
| MinT (Wickramasuriya, Athanasopoulos, Hyndman, JASA) | 2019 | [RePEc WP 22/17](https://ideas.repec.org/p/msh/ebswps/2017-22.html) (résumé) | — | Réconciliation à MSE minimale sous hypothèse de non-biais, forme close | Le shrinkage n'est pas dans le résumé ; **détail de l'estimateur à vérifier** |
| Probabilistic forecast reconciliation (Panagiotelis et al., EJOR) | 2023 | [RePEc](https://ideas.repec.org/a/eee/ejores/v306y2023i2p693-706.html) (résumé) | — | Réconciliation de densités ; le log score est impropre pour comparer prévisions réconciliées et non réconciliées | Texte non lu |
| Wickramasuriya (cadre gaussien) | 2021 | [arXiv 2103.11128](https://arxiv.org/abs/2103.11128) (résumé) | — | Base gaussienne : MinT minimise le log score | Résumé seulement |
| Ben Taieb, Taylor, Hyndman (JASA, compteurs britanniques) | 2021 | [RePEc](https://ideas.repec.org/a/taf/jnlasa/v116y2021i533p27-43.html) (résumé) | — | Prévisions probabilistes cohérentes ; des dépendances de basse dimension suffisent | Méthode exacte à vérifier |
| Paria et al. | 2021 | [arXiv 2106.07630](https://arxiv.org/abs/2106.07630) (résumé) | — | Cohérence approximative par bases globales | Résumé seulement |

### Ablations classées sur l'attention inter-séries (règle E1)
| Source | Facteur varié | Fixé | Gain | Classe |
|---|---|---|---|---|
| Toto 1.0, Table 19 | Attention variate retirée (toutes couches temporelles) | Paramètres, 75 k pas, données | +1,6 % de NLL sans elle | **un facteur, budget déclaré égal** (paramètres et pas) ; seeds non déclarées, donc en deçà du critère A de `methodo.md` ; NLL de pré-entraînement, pas une métrique de prévision |
| Moirai 1.0, Table 7 | Biais any-variate remplacé par des plongements de variable appris | MoiraiSmall, reste supposé identique (à vérifier) | 0,655 → 0,904 | partielle : l'identité de variable est encodée autrement, l'attention n'est pas supprimée |
| Chronos-2 | Groupes vs singletons à l'inférence | Mêmes poids | Qualitatif, chiffres en figure | partielle (mode d'inférence) |
| iTransformer, Table 3 | Attention / FFN par axe | Protocole ; budget non déclaré | ex. Traffic 0,428 vs 0,863 | partielle |
| UniTST, Table 3 | Dispatchers | Protocole | ≈ −0,005 MSE, mémoire −44 % (Weather) | partielle |
| Toto 2.0 | Cadence et position de la couche variate | Proxy de recherche d'hyperparamètres | Non rapporté | inexploitable |
| TimesFM-3, Toto 2.0 vs autres | Systèmes | — | — | comparaison de systèmes |

### Consensus et désaccords (conservés, non tranchés)
- **Consensus** :
  - On factorise temps et séries plutôt que d'aplatir (Toto, Chronos-2, TimesFM-3, Crossformer ; Moirai, qui aplatit,
    est limité en haute dimension).
  - L'attention de groupe est invariante par permutation.
  - Un modèle global multi-niveaux bat « local + réconciliation » (HierE2E).
  - La cohérence de la médiane n'entraîne pas celle des quantiles (SHARQ).
- **Valeur de l'attention inter-séries** : faible chez Toto et chez Chronos-2 multivarié, forte chez iTransformer et
  UniTST. Les protocoles diffèrent : NLL de pré-entraînement, zero-shot, entraînement depuis zéro avec un lookback de 96.
- **Fréquence de la couche de groupe** : à chaque bloc chez Chronos-2 (lecture du sous-agent, non explicitée dans le
  papier), un ratio 11:1 chez Toto, en dernière couche chez Toto 2.0. Aucune ablation chiffrée.
- **Pondération des niveaux** : somme non pondérée chez CLOVER et HierE2E, normalisation par taille d'agrégation chez
  Sprangers, λ par niveau chez SHARQ et PROFHiT. Aucune comparaison contrôlée.
- **MinT vs BU** : l'écart dépend de la base. Sur une base globale, la réconciliation aide peu ou dégrade (HierE2E avec
  OLS, Sprangers avec MinT-shrink en ponctuel). Sur une base locale ARIMA, MinT ≥ BU (HierarchicalForecast).
- **Moirai 1.0, Table 7 (0,904) : contradiction levée** (lecture ciblée du 2026-12-15, voir le complément plus bas). La
  ligne s'intitule « w/o Any-variate Attention », mais le texte précise un **remplacement** par des plongements de
  variable additifs appris. Formulation à citer : « remplacement des biais any-variate par des plongements de variable
  additifs » ; à éviter : « sans attention entre variables ».

## Complément (2026-12-15) : BiHRNN / HRNN, Moirai 1.0 Table 7, Chronos-2 groupe vs univarié
Lectures demandées par l'utilisateur avant la clôture de C0 (passage ciblé du sous-agent `litterature`).

### Modèle partagé vs modèle par nœud (E6)
| Titre | Année | Lien | Protocole | Résultat clé | Limites |
|---|---|---|---|---|---|
| BiHRNN (Vilenko) | 2025 | [arXiv 2503.01893](https://arxiv.org/html/2503.01893v1) | IPC États-Unis (350 nœuds), Canada (293), Norvège (52) ; split 75/25 ; un pas ; RMSE relatif à AR(1) ; hyperparamètres par Optuna-TPE ; ni seeds, ni epochs, ni taille rapportés | RMSE moyen BiHRNN 0,966 / 0,795 / 0,767 (US / CA / NO), HRNN 1,028 / 0,824 / 0,832, I-GRU 1,215 / 0,892 / 0,866. S-GRU (GRU partagé) **défini dans le texte, mais absent des tables** | Pas de chiffre sur le partage. Anomalie relevée : I-GRU et HRNN ont des valeurs headline identiques dans les trois tables |
| HRNN (Barkan, Benchimol, Caspi, Cohen, Hammer, Koenigstein ; IJF 2023) | 2020-23 | [arXiv 2011.07920v3](https://arxiv.org/pdf/2011.07920v3) (p. 1 à 20) | IPC-U américain, 424 nœuds sur 8 niveaux, 1994 à 2019 ; split 70/30 ; horizons 0 à 8 en récursif ; CV à 10 plis ; tests de Diebold-Mariano et MCS | Table 2, RMSE relatif aux horizons 0/1/2/3/4/8 : **S-GRU(4) 1,02 / 1,06 / 1,06 / 1,07 / 1,04 / 1,12** ; **I-GRU(4) 0,83 / 0,84 / 0,85 / 0,85 / 0,86 / 0,89** ; HRNN(4) 0,78 à 0,80 ; GBT(4) 0,83 à 0,86 | GRU **scalaire** (9 paramètres par nœud) : 1 jeu contre 424 ; S-GRU sans identifiant de nœud ni de niveau ; budget, epochs et seeds non rapportés |

Les deux papiers définissent S-GRU par « a single GRU is used for all the time series that comprise the CPI hierarchy ».

**Classement pour E1** : HRNN, Table 2, S-GRU vs I-GRU est une **ablation partielle**.
- Le partage des poids est le seul facteur nominal, mais la capacité varie d'un facteur 424.
- Le modèle partagé ne reçoit aucun identifiant de nœud.
- Aucun budget égal ni aucune seed ne sont déclarés.

BiHRNN est une **comparaison de systèmes**, sans chiffre sur le partage.

Les écarts avec E6 sont nombreux : 424 nœuds contre 3 niveaux, un modèle minuscule, aucun conditionnement par niveau,
pas de FLOPs égaux, prévision récursive à un pas. Ce que l'on peut en tirer : un modèle partagé de faible capacité et sans
identifiant fait pire que des modèles par nœud et qu'AR(1). On **ne peut pas** en déduire que le partage est inférieur à
budget égal. La source sert à motiver E6, pas à en prédire le sens. Elle confirme aussi un choix déjà fait : le bras
multi-tâches reçoit un plongement de niveau.

Les chiffres d'I-GRU diffèrent entre HRNN (0,83) et BiHRNN (1,215). Les périodes, les splits et le nombre de nœuds ne
sont pas les mêmes : ces chiffres ne sont pas comparables.

### Moirai 1.0, Table 7
- Légende : « Ablation study on Monash benchmark. The aggregated normalized MAE, similarly calculated as in Figure 3 is
  reported. »
- Intitulé exact de la ligne : « w/o Any-variate Attention », 0,904 (complet : 0,655).
- Texte de §4.3 : « Removing Any-variate Attention and using additive learned embeddings (randomizing variate index
  during training to encourage permutation invariance) instead, leads to suboptimal results, showcasing the strength of
  Any-variate Attention. »
- **Verdict** : la variante **remplace** le mécanisme (aplatissement des variables avec biais d'attention binaires) par
  des plongements additifs ; elle ne supprime vraisemblablement pas l'attention entre variables. Cette dernière nuance
  est une inférence du sous-agent à partir de la définition de §3.1.2, sans vérification dans le code. Classement :
  **ablation à un facteur sur l'encodage de l'identité de variable** (MoiraiSmall, Monash, seeds non vérifiées), pas sur
  la présence de l'attention de groupe.
- MoiraiSmall : 6 couches, d_model 384, ≈ 14 M.

### Chronos-2 : mode groupe (ICL) vs univarié, d'après le texte seulement
Les chiffres ne figurent que dans des figures (3, 4, 9 et 10) ; aucune table, annexe comprise d'après la page HTML.
Citation **qualitative seulement** :
- Le mode univarié est défini ainsi : « each time series in the batch is forecast independently, and covariates, if
  present, are ignored » (§5.2).
- Tâches univariées : « ICL provides improvements in skill score on univariate tasks », effet « especially strong on
  Chronos Benchmark II », jeu qui contient « many tasks with short contexts ».
- Tâches multivariées : « ICL yields only modest gains over univariate inference ».
- Tâches avec covariables : « The largest gains with ICL are observed on tasks with covariates ».
- Les études de cas (EPF-DE, Rossmann) sont choisies là où l'ICL gagne le plus : sélection favorable.
- Classement : **ablation partielle** (mode d'inférence d'un même modèle, sans réentraînement sans groupe).

### Conséquence pour E1 et le protocole
- Le classement global ne change pas. **Aucune ablation publiée** ne compare un modèle partagé multi-niveaux à un modèle
  par niveau à budget égal avec seeds : E6 apportera une information nouvelle, au niveau A.
- L'ablation à un facteur publiée la plus proche sur l'attention entre séries reste celle de Toto 1.0 (+1,6 % de NLL).
  Celle de Moirai porte sur l'encodage de l'identité de variable.
- Chronos-2 indique, au niveau L faible et en qualitatif, que l'attention de groupe aide surtout avec des covariables
  ou des contextes courts. Nous n'avons ni l'un ni l'autre (contexte de 336 pas, pas de covariables) : un effet modeste de
  l'axe (b) est plausible. C'est une attente, pas une prédiction.

## Dans le dépôt (réutilisable / à étendre)
Hors objet (commande 4/4).

## Implications pour le protocole
1. **Design de l'attention de groupe (décision (3) de C0, proposition)** : celui de Chronos-2.
   - Chaque bloc enchaîne l'attention temporelle (masque de l'axe (a) ; référence bidirectionnelle, RoPE) puis
     l'attention de groupe, qui s'applique à chaque indice de patch, y compris aux patchs futurs masqués.
   - Le masque 2D est construit à partir d'un `group_id`.
   - Il n'y a aucun encodage de position dans le groupe.
   - Des groupes de tailles hétérogènes coexistent dans un même batch.
   - La fréquence de référence est une alternance à chaque bloc. Les autres cadences (Toto, Toto 2.0) n'ont pas
     d'ablation chiffrée : **hors périmètre**, à signaler comme limite.
2. **Groupes** (déjà fixés dans le plan, C4) : en multi-tâches, le groupe est le sous-arbre de poste (31 séries) ; par
   niveau, ce sont les frères (4 nœuds bas, 6 bâtiments, et les 12 postes ensemble). Point soulevé par le sous-agent :
   dans le sous-arbre, sans encodage de position, **seul le plongement de niveau** (déjà présent dans la référence
   multi-tâches, P4) distingue parent et enfants. Un biais d'attention relationnel parent / enfant / frère, façon
   Moirai, n'est ablaté nulle part. C'est une option **hors périmètre**, à proposer seulement par révision.
3. **Tête multi-niveaux (décision (3) de C0, proposition)** : plongement de niveau additif sur les tokens, normalisation
   par instance sur le contexte seul (indispensable d'après 2609.27912, en version arbres), pinball sur 9 quantiles.
   - La pondération reste celle de P4 : tokens égaux par niveau, moyenne des pertes moyennes par niveau.
   - La littérature n'offre aucune comparaison contrôlée des pondérations. Le choix de P4 est donc **déclaré comme
     condition** et non justifié en L.
4. **Coût** (estimation du sous-agent, à mesurer en C1). Par couche, avec G séries par groupe, N tokens par série et
   une dimension d :
   - attention de groupe ≈ 4·G·N·d² + 2·G²·N·d ;
   - attention temporelle ≈ 4·G·N·d² + 2·G·N²·d.

   À P = 16 (N = 24) et G = 31, les termes quadratiques sont du même ordre (G² = 961, G·N = 744), et petits devant
   les projections dès que d ≥ 64. Le surcoût du bras « groupe » vient surtout des **projections supplémentaires**. Il
   faut donc ajuster d_ff pour égaliser les paramètres (déjà prévu, M3) et rapporter les FLOPs mesurés.
5. **Ce que E1 peut affirmer** :
   - Toto rapporte qu'à paramètres et pas égaux, retirer l'attention inter-séries coûte +1,6 % de NLL de
     pré-entraînement sur des données d'observabilité (un facteur, seeds non déclarées).
   - La réconciliation a posteriori n'améliore pas un modèle global : comparaisons partielles (HierE2E avec OLS,
     Sprangers avec arbres en ponctuel).
   - **Aucune** ablation publiée ne compare un modèle partagé à un modèle par niveau à budget égal : E6 apportera une
     information nouvelle, au niveau A.
6. **Attentes et pièges pour C3** :
   - Les résultats publiés laissent attendre que MinT et BU apportent peu sur une base globale (attente, pas une
     prédiction).
   - **Covariance MinT sur val-A** : 31 origines journalières pour 372 séries rendent la covariance empirique
     inutilisable. Le shrinkage est **obligatoire** (déjà prévu : MinT shrink) ; une option en blocs par sous-arbre
     (31 × 31) pourrait être déclarée en sensibilité exploratoire.
   - **MinT sur la médiane** est une heuristique : MinT est dérivé pour la MSE et des bases non biaisées. Il faut le
     dire dans E6b (cohérent avec P2).
   - Sprangers observe une forte instabilité du modèle global selon la seed : les 5 seeds et le bootstrap apparié se
     justifient.
7. **Pièges déjà couverts par le plan** :
   - FLOPs égaux et tokens par niveau égaux (P4, P10).
   - Groupes différents selon la stratégie (E8 le déclare).
   - Aucune fuite : les patchs futurs du groupe ne portent que des placeholders masqués, et la normalisation se fait sur
     le contexte seul. À vérifier par un test en C4 : le parent ne doit pas révéler la somme future des enfants.

## Incertain / à vérifier
- Moirai 1.0 Table 7 : seeds de l'ablation non vérifiées ; d_ff 1536 et 6 têtes de MoiraiSmall à vérifier dans la Table 4
  (6 couches, d_model 384, ≈ 14 M confirmés).
- Chronos-2 : aucune table ne compare l'ICL à l'univarié dans la page HTML ; l'annexe PDF n'a pas été relue page par
  page.
- Chronos-2 : cadence exacte de l'alternance temps / groupe.
- Toto 1.0 : nombre de seeds de l'ablation ; annexe A.2 (masques) non lue.
- MinT-shrink : forme exacte de l'estimateur (texte JASA non lu).
- Repéré, non lu :
  - textes intégraux de Crossformer, CARD, Panagiotelis 2023, Ben Taieb et al. 2021 ;
  - Lin et al. 2022 (LSTM hiérarchiques) et Almosova et Andresen 2019, cités par BiHRNN et HRNN ; Mancuso et al. (2006.00630) ; 2404.04070 ;
    2508.11372 ; 2507.22053 ;
  - ERM (Ben Taieb et Koo 2019), PERMBU, COSMIC, Leddam ;
  - tableau d'ablation de Rangapuram 2023.

## Sources
Toutes ouvertes par le sous-agent `litterature` (liens dans les tableaux ci-dessus). Profondeur de lecture : texte pour
Chronos-2, Toto, Toto 2.0, Moirai, iTransformer, UniTST, HierE2E, PROFHiT, CLOVER, Sprangers, HierarchicalForecast,
2609.27912 ; partielle pour Rangapuram 2023 et SHARQ ; résumé ou README seulement pour les autres.
