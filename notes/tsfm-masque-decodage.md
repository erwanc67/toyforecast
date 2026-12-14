# Masque causal / bidirectionnel et décodage AR / une passe dans les TSFM : ablations publiées
- Question : quelles ablations publiées par les auteurs de TSFM isolent (i) le masque d'attention (causal vs bidirectionnel)
  et (ii) le décodage (autorégressif vs une passe) ; à quel budget, quelle échelle, quel gain ? Lequel des deux isoler pour
  un modèle de 1 à 10 M, et avec quelle valeur de référence pour l'autre ? L'argument « la passe unique évite l'accumulation
  d'erreur AR » est-il soutenu par une ablation publiée ?
- Date : 2026-12-14 · Sous-agents : litterature (doc-libs et cartographe non utiles ici : la cartographie du dépôt est la
  commande 4/4 de C0)
- Programme : `tsfm-tiny-archi`, cycle C0, commande 1/4 (affirmation E1, proposition P3)

## Synthèse
- **Masque** : aucune ablation à un facteur et à budget égal publiée par les auteurs des modèles listés. Toutes les
  comparaisons encodeur/décodeur confondent masque, objectif et mode d'inférence, et elles se contredisent
  (Moirai 2.0, Moirai-MoE et Timer pré-entraîné en faveur du décodeur ; Yehya et al. 2026 et Timer de zéro en faveur de
  l'encodeur). Rien à 1–10 M.
- **Décodage** : ablations partielles **concordantes** (TiRex 35 M, Kairos 10–53 M, figure TimesFM, Chronos-2 en inférence
  seule) en faveur du multi-patch / une passe, **gain concentré sur les horizons longs** ; à horizon court, écart faible ou
  inversé.
- **Argument « évite l'accumulation d'erreur AR »** : soutenu seulement par des ablations partielles (surtout TiRex, sur
  xLSTM) ; aucune ablation propre sur transformer ; contre-exemples à horizon court. Niveau L faible, restreint aux
  horizons longs.
- **Proposition du sous-agent** : isoler le **masque**, avec un décodage fixé **en une passe**. C'est le seul des deux
  facteurs qui peut varier seul : avec des tokens futurs masqués, causal et bidirectionnel ont le même objectif, le même
  nombre de tokens supervisés et le même coût d'inférence.
- Aucune entrée ne satisfait « ablation à un facteur à budget égal » au sens de `methodo.md` (un facteur, budget déclaré
  égal, ≥ 3 seeds).

## Documentation technique (API, versions, pièges)
Hors objet de cette note (fiches techniques = commande 3/4 de C0). Vérifications d'existence faites au passage :
- **TimesFM-3** : confirmé par le blog Google Research du 31/08/2026 (Jain et Sen) : 330 M de paramètres, > 1 000 Md de
  points (réels et synthétiques), decoder-only avec attention temporelle **causale** alternée avec une attention complète
  entre variables, patchs de 32, décodage **non autorégressif** par Contiguous Patch Masking (méthode de TiRex), 9 quantiles.
  **Ni papier, ni ablation.** Le dépôt GitHub indique que les horizons longs « assemblent plusieurs patchs de sortie ».
  [blog](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/) ·
  [GitHub](https://github.com/google-research/timesfm)
- **Toto 2.0** : arXiv 2605.20119 (v1 19/05/2026, v2 04/06/2026) ; 5 tailles (4m, 22m, 313m, 1B, 2.5B) ; la fiche HF du
  4m indique 4,14 M de paramètres. [arXiv](https://arxiv.org/abs/2605.20119) ·
  [HF Toto-2.0-4m](https://huggingface.co/Datadog/Toto-2.0-4m)

## Littérature
| Titre | Année | Lien | Protocole | Résultat clé (facteurs étudiés) | Limites |
|---|---|---|---|---|---|
| Chronos-2 (Ansari et al.) | 2025 | [arXiv 2510.15821](https://arxiv.org/html/2510.15821) | Ablations §5.4 sur la taille (28/120 M), les données synthétiques et le contexte long ; fev-bench, GIFT-Eval, Chronos Bench II | Encodeur seul (type T5), sortie multi-patch en une passe. **Aucune ablation du masque ni du décodage** | Chiffres en figures ; recouvrement partiel de GIFT-Eval avec l'entraînement |
| TimesFM (Das et al.) | 2023-24 | [arXiv 2310.10688](https://arxiv.org/abs/2310.10688) | §6.2 Fig. 3b : output_patch_len de 8 à 128, horizon 512, ETT, MAE | MAE en baisse monotone quand le patch de sortie s'allonge (moins de pas AR). Annexe A.4 : PatchTST encodeur-décodeur 200 M à FLOPs égaux, qui n'isole pas l'effet decoder-only selon les auteurs | Pas de chiffres ; taille, données et budget de l'ablation non précisés |
| TiRex (Auer et al.) | 2025 | [arXiv 2505.23719](https://arxiv.org/html/2505.23719) | Table 1 ; xLSTM 35 M, 500 k pas, batch 256 ; ±0,002 CRPS sur 6 seeds (modèle complet) | Next-patch AR → CPM multi-patch : CRPS GIFT-Eval 0,445 → 0,411 (−7,6 %) ; long 0,370 → 0,325 (−12 %) ; court 0,471 → 0,455 (−3,4 %) ; Chronos-ZS WQL 0,589 (AR) vs 0,592 (AR légèrement meilleur). Multi-patch naïf 0,424. Transformer RoPE 0,422 | Univarié ; égalité de taille et de pas entre variantes non déclarée |
| Moirai 2.0 (Liu et al.) | 2025-26 | [arXiv 2511.11698v3](https://arxiv.org/html/2511.11698v3) | Table 2 : ajouts successifs depuis Moirai 1.0 small, GIFT-Eval ; taille, pas et seeds non déclarés | Encodeur → décodeur : MASE 0,946 → 0,929, CRPS 0,65 → 0,647. Décodage AR multi-quantiles (9×9 → 9) : MASE 0,744 → 0,736, CRPS 0,553 → 0,533. Le nouveau corpus (0,929 → 0,85) et la perte quantile (0,85 → 0,744) pèsent beaucoup plus | Le résumé attribue l'essentiel des gains au décodeur et au décodage récursif, ce que la Table 2 ne soutient pas |
| Toto 2.0 (Khwaja et al.) | 2026 | [arXiv 2605.20119](https://arxiv.org/html/2605.20119) | Balayages d'architecture §4.2 ; 4m et 22m à 3,40 T points, 400 k pas | Passage AR (Toto 1) → CPM une passe : **seulement la latence** comparée (§5.5 : 16 passes vs 1 pour 1 024 pas). Causalité non ablatée | Résultats des balayages CPM non tabulés |
| Toto 1.0 (Cohen et al.) | 2025 | [arXiv 2505.14766](https://arxiv.org/abs/2505.14766) | Ablations de composants en NLL (Fig. 3B) | Decoder-only causal, échantillonnage AR ; pas d'ablation masque/décodage dans les parties lues | Annexe E non lue |
| Sundial (Liu et al.) | 2025-26 | [arXiv 2502.00816](https://arxiv.org/html/2502.00816) | Ablations objectif (TimeFlow 0,290 / MSE 0,296 / diffusion 0,314), RoPE, Pre-LN | Décodeur causal, multi-patch AR ; pas d'ablation masque/décodage | – |
| TTM (Ekambaram et al.) | 2024 | [arXiv 2401.03955](https://arxiv.org/html/2401.03955) | Ablations DRS, patching adaptatif, RPT | MLP-Mixer, sortie directe ; pas d'ablation masque/décodage | – |
| Moirai-MoE (Liu et al.) | 2024 | [arXiv 2410.10469](https://arxiv.org/html/2410.10469) | Table 3, small (6 couches, d=384), LOTSA, Monash | Objectif encodeur masqué vs decoder-only : MAE 0,78 vs 0,75 (−3,8 %) ; décodeur à 50 k pas ≈ encodeur à 100 k pas (figure) | Masque et inférence suivent l'objectif ; une seule seed apparente |
| Timer (Liu et al.) | 2024 | [arXiv 2402.02368](https://arxiv.org/html/2402.02368) | Table 1 : encodeur seul vs décodeur seul, de zéro ou pré-entraîné, 1/5/20 % des données cibles | PEMS 20 % : encodeur 0,173 / 0,164 ; décodeur 0,153 / 0,126. **À 1 %, de zéro : encodeur meilleur** (0,286 vs 0,328) | Taille et budget non déclarés |
| Timer-XL (Liu et al.) | 2024-25 | [arXiv 2410.04803](https://arxiv.org/html/2410.04803) | Table 6 : masque causal ou plein **sur les covariables** seulement, EPF, contexte 168, horizon 24 | Causal 0,302 / 0,262 vs non causal 0,316 / 0,273 (MSE / MAE). Table 5 : comparaison de systèmes | Une tâche ; budget non précisé |
| Effets de la taille de patch (Yehya et al.) | 2026 | [arXiv 2611.02750](https://arxiv.org/html/2611.02750) | ≈ 255 M par famille, mêmes données, 100 k pas, batch 512, 1 à 5 seeds | Encodeur (bidirectionnel, une passe, reconstruction masquée) pousse la frontière de précision ; décodeur (causal, AR) meilleur en latence et ≈ 8× moins coûteux à entraîner au meilleur point | Normalisation, encodage positionnel et tête diffèrent aussi ; FLOPs non égaux ; pas de petite échelle |
| Kairos (Feng et al.) | 2025 | [arXiv 2509.25826](https://arxiv.org/html/2509.25826) | Table 2, GIFT-Eval MASE normalisée ; taille d'ablation non précisée (10 / 23 / 53 M) | AR 1 patch 0,753 vs 2 tokens par pas 0,738 ; long 0,848 vs 0,794 ; court 0,705 vs 0,709 (AR 1 patch légèrement meilleur) | Reste AR dans les deux cas |
| Dynamic Multi-Step Decoding (Kim, Lee, Song) | 2026 | [arXiv 2610.34409](https://arxiv.org/html/2610.34409) | Poids de Chronos-2 (≈ 120 M) figés, seul le déroulement varie ; fev-bench, MASE, IC bootstrap 95 % | AR complet vs une passe : −3,11 % de skill ; −10,73 % pour H ≥ 9, les 19 tâches perdues | Inférence seulement sur un modèle entraîné en une passe : biais contre l'AR |
| Stratégies multi-pas, NN5 (Ben Taieb et al.) | 2011-12 | [arXiv 1108.3259](https://www.arxiv.org/abs/1108.3259) | Comparaison de stratégies (résumé seul lu) | Multi-sorties meilleures | Non transformer |
| Direct vs itéré (Marcellino, Stock, Watson) | 2005-06 | [CEPR DP 4976](https://econpapers.repec.org/RePEc:cpr:ceprdp:4976) | ≈ 170 séries macro US, AR linéaires | **L'itéré bat généralement le direct**, avantage croissant avec l'horizon | Linéaire ; le direct est plus robuste en cas de mauvaise spécification |

### Ablations classées (règle E1)
| Papier, emplacement | Facteur varié | Fixé | Échelle | Gain | Classe |
|---|---|---|---|---|---|
| TiRex T1 (1) vs (3) | Next-patch AR vs CPM (masque causal conservé ; objectif et inférence changent) | Données, pipeline ; taille et pas non déclarés égaux | 35 M | CRPS −7,6 % (long −12 %, court −3,4 %) ; Chronos-ZS : AR légèrement meilleur | partielle |
| TiRex T1 (2) vs (3) | Multi-patch naïf vs CPM | idem | 35 M | 0,424 vs 0,411 | partielle |
| TimesFM Fig. 3b | Longueur du patch de sortie (nombre de pas AR) | non précisé | non précisé | baisse monotone, sans chiffres | partielle |
| Moirai 2.0 T2, 1.0 small → v0 | Encodeur masqué → décodeur (masque + objectif + inférence) | données, perte, projection | small (11,4 M pour Moirai 2.0 small) | MASE −1,8 %, CRPS −0,5 % | partielle |
| Moirai 2.0 T2, v2 → v3 | AR multi-quantiles vs autre variante AR (pas AR vs une passe) | le reste | small | MASE 0,744 → 0,736 | partielle |
| Moirai-MoE T3 | Objectif encodeur masqué vs decoder-only | taille, données | small | MAE −3,8 % | partielle |
| Timer T1 | Encodeur vs décodeur | données | non précisé | dépend du pré-entraînement et du volume de données | partielle |
| Timer-XL T6 | Masque causal ou plein sur covariables | le reste | non précisé | MSE 0,302 vs 0,316 | quasi à un facteur, périmètre étroit, budget non précisé |
| Timer-XL T5 | PatchTST / UniTST vs Timer / Timer-XL | – | – | 0,176 / 0,170 vs 0,169 / 0,166 | comparaison de systèmes |
| Yehya et al. 2026 | Familles encodeur / décodeur | données, pas, d_model, couches | ≈ 255 M | encodeur meilleur (figures) | partielle (pas égaux, FLOPs différents) |
| Kairos T2 | AR 1 patch vs 2 tokens par pas | non confirmé | 10–53 M | 0,753 vs 0,738 | partielle |
| Dynamic decoding | Déroulement à l'inférence (Chronos-2) | poids, fenêtres | ≈ 120 M | AR −3,11 % (H ≥ 9 : −10,73 %) | partielle, inférence seule |
| Toto 2.0, TimesFM 2.x/3, Chronos-2, Sundial, TTM, Toto 1 | – | – | – | **pas d'ablation publiée sur ces facteurs** | – |

### Consensus et désaccords (conservés, non tranchés)
- Décodage : le multi-patch / une passe aide surtout aux horizons longs ; à horizon court, écart faible ou inversé.
- Masque : les résultats confondus se contredisent (voir Synthèse).
- Tendance des modèles récents (comparaison de systèmes, non causale) : Toto 2.0 et TimesFM-3 combinent masque causal et
  une passe (CPM) ; Chronos-2 combine bidirectionnel et une passe ; Moirai 2.0 reste AR.
- Littérature classique sans verdict : itéré meilleur chez Marcellino-Stock-Watson (AR linéaires), multi-sorties meilleur
  chez Ben Taieb et al. (NN5).
- « AR » recouvre des pratiques différentes : réinjection de la médiane, expansion 9×9 (Moirai), échantillonnage de
  trajectoires (Toto 1).

## Dans le dépôt (réutilisable / à étendre)
Hors objet (commande 4/4 de C0). Le dépôt ne contient actuellement aucun modèle transformer.

## Implications pour le protocole
1. **Facteur isolé proposé : le masque** (causal vs bidirectionnel), avec un décodage fixé **en une passe** et des tokens
   futurs masqués. À l'appui : c'est le seul des deux facteurs qui varie seul, puisque l'objectif, les tokens supervisés et
   le coût d'inférence restent identiques. C'est aussi le facteur le moins tranché dans la littérature, et rien n'est
   publié à 1–10 M.
2. **Pour h = 48, l'effet attendu du décodage est probablement petit.** Avec des patchs de 16 à 24, cela fait 2 à 3
   patchs de sortie, alors que les gains publiés se concentrent sur les horizons longs. C'est une inférence du
   sous-agent : la taille de patch du plan reste à fixer.
3. **La valeur de référence « une passe » change de justification.** Elle ne vaut plus « par simplicité » mais par trois
   raisons : (i) les ablations partielles de TiRex et Kairos (L faible) ; (ii) le coût d'inférence ; (iii) c'est la seule
   valeur compatible avec les deux masques.
4. **Si l'on isolait plutôt le décodage**, il faudrait fixer le masque à **causal** et non à bidirectionnel, car l'AR
   efficace (teacher forcing parallèle, cache KV) suppose un masque causal. Ce choix ferait varier ensemble : l'objectif
   (next-patch ou spans masqués), le nombre de tokens supervisés par séquence, le biais d'exposition, le traitement des
   quantiles réinjectés, la renormalisation à chaque pas et le coût d'inférence (k passes contre 1). Le budget serait à
   déclarer en pas, en tokens supervisés et en FLOPs.
5. **L'argument « évite l'accumulation d'erreur AR »** est à formuler au niveau L faible, restreint aux horizons longs. Il
   repose sur des ablations partielles (TiRex sur xLSTM, figure TimesFM, Kairos) et sur une étude en inférence seule
   biaisée, avec des contre-exemples à horizon court.
6. **Exigences de protocole.** Au moins 3 seeds, car les ablations publiées sont souvent à une seed. Rapporter le WQL
   **et** l'erreur **par pas d'horizon** (de 1 à 48), pour voir si une accumulation apparaît à notre échelle.

## Décision de l'utilisateur (2026-12-14)
- Axe (a) = **masque causal vs bidirectionnel** ; décodage fixé **en une passe** avec tokens futurs masqués ;
  **référence : bidirectionnel**.
- **Portée de l'affirmation (E9)** : dans les deux bras, seules les positions futures sont supervisées. Le bras causal
  n'est donc **pas** un decoder-only « standard » : TimesFM et Toto supervisent toutes les positions du contexte
  (next-patch). E9 porte sur **l'effet du masque à objectif et supervision fixés**, jamais sur une comparaison
  « encoder-only vs decoder-only ». Les résultats publiés encodeur/décodeur cités plus haut, qui confondent masque,
  objectif et supervision, ne sont donc pas directement comparables à E9.
- Ajouts pour la spec : erreur **par pas d'horizon** (1 à 48) en plus du WQL.
- Restent à faire en C0 : taille de patch (défaut 16) ; lecture de Chronos tables 7 à 10, de l'annexe E de Toto 1.0 et
  de Moirai 1.0.

## Incertain / à vérifier
- Licence des poids de TimesFM-3 : contradictoire selon les sources secondaires (à vérifier sur la fiche HF ; commande 3/4).
- Date exacte de mise à disposition de Toto 2.0 : papier le 19/05/2026, collection HF le 11/05, sortie GitHub en avril
  selon une source secondaire.
- Taille et nombre de paramètres exacts de Moirai-MoE small ; taille du modèle d'ablation de Kairos.
- Annexe E de Toto 1.0, tables 7 à 10 de Chronos (T5 vs GPT-2) : non lues, et peut-être pertinentes pour le masque.
- DLinear (IMS/DMS) : seul le résumé a été lu.
- Repéré, non lu : Moirai 1.0 (2402.02592), LightGTS (2506.06005), 2609.23378, 2607.23146, Ben Taieb et Atiya 2016,
  Proietti 2008, McCracken et McGillicuddy 2017 ; blogs Datadog, Salesforce et MarkTechPost.
- Chiffres lus sur figures (Chronos-2 §5.4, TimesFM Fig. 3b, Yehya et al.) : non reportés.

## Sources
Toutes ouvertes par le sous-agent `litterature` : liens dans le tableau ci-dessus, plus
[TimesFM v4 html](https://arxiv.org/html/2310.10688v4), [Toto 1.0 html](https://arxiv.org/html/2505.14766),
[Moirai 2.0 résumé](https://arxiv.org/abs/2511.11698), [Chronos](https://arxiv.org/html/2403.07815),
[DLinear (résumé)](https://arxiv.org/abs/2205.13504).
