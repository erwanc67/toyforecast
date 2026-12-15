# Estimateur MinT-shrink : formule exacte et compatibilité avec la procédure du programme
- Question : quelle est la forme exacte de la réconciliation MinT et de l'estimateur de covariance « shrink » (cible,
  intensité λ, centrage) dans le papier et les implémentations de référence ? La procédure validée pour le programme
  (résidus de validation, normalisation par pas, 48 pas regroupés, sensibilités) les contredit-elle ?
- Date : 2026-12-15 · Sous-agents : doc-libs (litterature non nécessaire : il s'agit de vérifier une formule ;
  cartographe : rien dans le dépôt)
- Programme : `tsfm-tiny-archi`, cycle C0, commande 3/4 (vérification demandée par l'utilisateur avant la spec C1)

## Synthèse
- **Réconciliation** : ỹ = S (SᵀW⁻¹S)⁻¹ SᵀW⁻¹ ŷ, ce qui équivaut à la forme S [J − J W U (UᵀWU)⁻¹ Uᵀ] ŷ.
  - Elle est invariante à W → c·W (c > 0). Sous W_h = k_h·W, une seule matrice de réconciliation sert donc pour tous
    les pas.
  - Nixtla, hts et fabletools appliquent tous **un seul P à tous les horizons**.
- **Shrink** : les trois implémentations calculent le **même λ**, celui de Schäfer-Strimmer.
  - λ est calculé sur les corrélations et borné à [0, 1] ; la cible est la diagonale de la covariance empirique ;
    seuls les termes hors diagonale sont rétrécis.
  - **Divergence : le centrage.** Nixtla centre chaque série et divise par T − 1. hts, fabletools et FoReco (défaut
    `mse = TRUE`) ne centrent pas et divisent par n.
- **Horizons** : aucune référence ne normalise par pas ni n'estime par horizon. Le papier suppose W_h = k_h·W_1.
- **La procédure du programme ne contredit pas les références, mais n'en reproduit aucune.** C'est une extension à
  déclarer comme telle. La normalisation par k̂_h ne change pas la matrice de réconciliation une fois W fixée ; elle
  modifie seulement l'estimation de W et de λ, puisque λ n'est pas invariant à une mise à l'échelle par observation.
  C'est voulu.
- **Papier JASA 2019 non ouvert** (erreurs 403, pages vides). Ce qui concerne le papier vient de deux sources
  indirectes : la reformulation de la première autrice (Wickramasuriya 2021, arXiv 2103.11129) et le code `hts`, dont
  elle est l'autrice. **La formule de λ telle qu'imprimée dans le JASA n'est pas vérifiée.**

## Documentation technique (API, versions, pièges)
### Réconciliation
- **Papier, via Wickramasuriya 2021, éq. (4), p. 7-8** : ỹ_{t+h|t} = S (Sᵀ W_h⁻¹ S)⁻¹ Sᵀ W_h⁻¹ ŷ_{t+h|t}
  = S [J − J W_h U (Uᵀ W_h U)⁻¹ Uᵀ] ŷ_{t+h|t}.
  - Notations : Sᵀ = [Cᵀ ⋮ I_n], J = [0 ⋮ I_n], Uᵀ = [I_{m*} ⋮ −C] (agrégats en premier).
  - Hypothèses : prévisions de base sans biais ; W_h = k_h W_1 avec k_h > 0, erreurs « jointly covariance
    stationary ».
  - [arXiv 2103.11129](https://arxiv.org/pdf/2103.11129)
- **Nixtla**, `hierarchicalforecast/methods.py`, `MinTrace._get_PW_matrices_impl` :
  - forme J/U ; `P = J - np.linalg.solve(coef, dep).T @ Ut`, ni `inv` ni `pinv` ; entrées inférieures à 1e-10 mises
    à 0 ;
  - en cas de `LinAlgError`, message invitant à augmenter `mint_shr_ridge` ;
  - un seul P pour tous les pas (`S @ (P @ y_hat)`).
  - [methods.py](https://github.com/Nixtla/hierarchicalforecast/blob/main/hierarchicalforecast/methods.py)
  - La doc Nixtla contient une **coquille** (inverse manquante dans la première parenthèse) ; le code est correct.
    [doc](https://nixtlaverse.nixtla.io/hierarchicalforecast/methods.html)
- **fabletools**, `R/reconciliation.R`, `forecast.mdl_lst_reconcile_mint()` : en dense,
  `R <- t(S)%*%solve(W)` puis `P <- solve(R%*%S)%*%R` ; en creux, forme J/U.
  [reconciliation.R](https://github.com/tidyverts/fabletools/blob/master/R/reconciliation.R)
- **hts**, `R/MinT.R` : délègue à `LU()`, `CG()` ou `CHOL()` (corps non lus, à vérifier).
  [MinT.R](https://github.com/earowang/hts/blob/master/R/MinT.R)

### Estimateur shrink
- **hts**, `shrink.estim(x, tar)` et `lowerD(x)` dans `R/MinT.R` (code de la première autrice du papier) :
  ```r
  lowerD: diag(apply(x, 2, crossprod) / n)
  covm <- crossprod(x) / n
  corm <- cov2cor(covm)
  xs <- scale(x, center = FALSE, scale = sqrt(diag(covm)))
  v <- (1/(n * (n - 1))) * (crossprod(xs^2) - 1/n * (crossprod(xs))^2)
  diag(v) <- 0
  corapn <- cov2cor(tar)
  d <- (corm - corapn)^2
  lambda <- sum(v)/sum(d)
  lambda <- max(min(lambda, 1), 0)
  shrink.cov <- lambda * tar + (1 - lambda) * covm
  ```
  - Pas de centrage ; divisions par n.
  - Aucune gestion des NA.
  - Échec si W n'est pas définie positive (`is.posdef`).
  - Pas de contrôle du cas n < m.
  - D'après la doc CRAN, `residual` est une « Matrix of insample residuals » et `covariance = "shr"` signifie
    « Shrinking towards a diagonal unequal variances ».
  - [doc hts](https://search.r-project.org/CRAN/refmans/hts/html/MinT.html)
- **fabletools** : même code, avec `na.omit` et `complete.cases`. Les résidus sont `residuals(type = "response")`, sans
  restriction explicite à h = 1. Petite incohérence : n compte les lignes avant `na.omit`.
- **Nixtla**, `src/reconciliation.cpp`, `shrunk_covariance_ss_no_nans` (lignes approximatives) ; wrapper
  `_shrunk_covariance_schaferstrimmer_no_nans` dans `utils.py` :
  - **centrage par série** ; covariance divisée par T − 1 ;
  - même λ que hts, borné à [0, 1], appliqué aux termes hors diagonale ;
  - diagonale planchée à `mint_shr_ridge` (2e-8 par défaut) : c'est un plancher, pas un ajout.
  - [reconciliation.cpp](https://github.com/Nixtla/hierarchicalforecast/blob/main/src/reconciliation.cpp),
    [utils.py](https://github.com/Nixtla/hierarchicalforecast/blob/main/hierarchicalforecast/utils.py)
- **FoReco**, `shrink_estim(x, mse = TRUE)` : x est décrit comme « in-sample residuals or validation errors » ; avec
  `mse = TRUE` (défaut), les résidus « are not mean-corrected ». C'est un précédent pour l'usage de résidus de
  validation. [FoReco](https://danigiro.github.io/FoReco/reference/shrink_estim.html)
- **Équivalence des λ** (dérivation du sous-agent à partir du code, sans lecture directe de Schäfer et Strimmer 2005) :
  hts et Nixtla calculent λ = [Σ_{i≠j} Σ_k (w_k − w̄)² / (n(n − 1))] / Σ_{i≠j} w̄², avec w_k = x_ki·x_kj sur des données
  standardisées. La seule différence est le centrage, qui modifie à la fois λ et W.

### WLS diagonale (sensibilité s2)
- **Nixtla `wls_var`** : `Wdiag = nansum(residuals**2, axis=0) / residuals.shape[0] + 2e-8`, **non centré**. À
  l'inverse, Nixtla centre dans `mint_cov` et `mint_shrink` : l'implémentation n'est pas cohérente avec elle-même.
- **fabletools `wls_var`** : `diag(diag(covm))` avec `covm = crossprod(na.omit(res))/n`, non centré. C'est **la méthode
  par défaut** de `min_trace`.
- **hts** : pas d'option WLS dans `MinT` ; `combinef(..., weights = …)` non lu.

### Résidus, NaN, n < m (Nixtla)
- Les résidus sont toujours calculés en interne (`y_insample - y_hat_insample`) : on ne peut pas fournir sa propre
  matrice de résidus.
- Un garde-fou s'active si plus de 98 % des résidus sont quasi nuls.
- Aucun contrôle du cas n < m (seule la `LinAlgError` de `solve`), pas d'estimation par horizon, et pas de λ calculé
  sur un sous-ensemble.

### Tableau comparatif
| Point | Papier (via Wickramasuriya 2021) | Nixtla `mint_shrink` | hts `MinT(covariance="shr")` | fabletools `mint_shrink` |
|---|---|---|---|---|
| Forme de G | S(SᵀW⁻¹S)⁻¹SᵀW⁻¹ ≡ forme J/U | J/U, `solve` | LU / CG / Cholesky creux (non lu) | dense `solve` ; creux J/U |
| Cible | diagonale de la covariance empirique | idem | `lowerD` = diag(Σx²/n) | idem hts |
| λ | Schäfer-Strimmer (formule exacte non vérifiée) | Σ Var̂(r) / Σ r², borné | Σ v / Σ d, borné | idem hts |
| Centrage | non vérifié | **oui** (/(T − 1)) | **non** (/n) | **non** (/n) |
| Ridge | — | plancher 2e-8 | aucun (erreur si non définie positive) | aucun |
| Par horizon | non (un G sous W_h = k_h W_1) | non | non | non |
| WLS diagonale | variances in-sample à un pas | `wls_var` non centré + 2e-8 | `combinef` (à vérifier) | `wls_var` non centré, défaut |

## Littérature
| Titre | Année | Lien | Apport |
|---|---|---|---|
| Wickramasuriya, « Probabilistic forecast reconciliation under the Gaussian framework » | 2021 | [arXiv 2103.11129](https://arxiv.org/pdf/2103.11129) | Reformulation de MinT par la première autrice : formule, hypothèse W_h = k_h W_1, cible diagonale du shrink, WLS de Hyndman, Lee et Wang 2016 |
| Wickramasuriya, Athanasopoulos, Hyndman (JASA) | 2019 | [RePEc WP 2017-22](https://ideas.repec.org/p/msh/ebswps/2017-22.html) | **Non ouvert** (PDF en 403) |
| Steinmeister et Pauly | 2024 | [arXiv 2409.18550](https://arxiv.org/html/2409.18550v2) | Description qualitative seulement |

## Dans le dépôt (réutilisable / à étendre)
Aucune réconciliation dans le dépôt (voir `notes/toyforecast-cartographie.md`). L'implémentation sera en numpy, sans
dépendance à Nixtla : Nixtla ne permet ni de fournir des résidus de validation, ni de calculer λ sur un sous-ensemble.

## Implications pour le protocole
1. **La procédure validée (§4 du plan) tient.** Elle est à déclarer comme une **extension maison** : résidus de
   validation hors échantillon (précédent : FoReco), normalisation par pas et regroupement des 48 pas (aucun précédent).
2. **Centrage : à trancher.** Proposition : **ne pas centrer** (moments bruts, division par n). Ce choix suit hts
   (écrit par l'autrice du papier), fabletools et FoReco ; il est cohérent avec un critère d'erreur quadratique ; et il
   n'efface pas un éventuel biais des résidus, qui croît avec h, alors qu'un centrage global, après regroupement,
   retirerait une moyenne commune à tous les pas. La **même convention** s'applique à la sensibilité WLS (s2).
3. **Sensibilité s1 (λ sur 31 vecteurs indépendants) : définir le vecteur retenu par origine.**
   - Aucune référence ne calcule λ sur un sous-ensemble : il faudra l'implémenter (λ calculé sur un sous-ensemble,
     puis W = λ·diag(Ŝ) + (1 − λ)·Ŝ avec Ŝ estimée sur les 1 488 vecteurs).
   - Proposition : **un λ_h par pas**, sur les 31 vecteurs normalisés du pas h (indépendants entre origines), puis
     **la médiane des 48 λ_h**. Ce choix évite d'arbitrer un pas particulier et ne déforme pas la structure de
     corrélation, contrairement à une moyenne des 48 pas par origine.
4. **Contrôle de définie positivité explicite** : W doit être définie positive (λ > 0 après bornage, ou Ŝ de rang
   plein). Nixtla n'a pas ce contrôle et hts s'arrête sur une erreur. À tester dans la spec C1, avec un plancher de
   diagonale déclaré.
5. **Biais attendu** : le λ calculé sur 1 488 vecteurs corrélés est probablement trop petit. C'est ce que s1 encadre
   (déjà dans E6b).
6. **Hypothèse W_h ∝ W** : si la structure de corrélation change avec h, la normalisation scalaire ne corrige que
   l'échelle. C'est ce que s3 (tranches de 16 pas) encadre.

## Incertain / à vérifier
- **Texte du JASA 2019** : formule exacte de λ̂_D, définition de Ŵ_1 (1/T ou 1/(T − 1), centrée ou non), usage
  explicite de résidus in-sample à un pas, mises en garde sur T < m. Pistes : accès bibliothèque (DOI
  10.1080/01621459.2018.1448825) ou annexe figshare 7261613.
- Schäfer et Strimmer (2005) non consulté : l'équivalence des λ est une dérivation du sous-agent.
- Code hts non lu : `LU`, `CG`, `CHOL`, `combinef`. Variante NaN de Nixtla non recontrôlée ligne à ligne.
- Numéros de ligne approximatifs (lecture sur `main` / `master` le 2026-12-15) : à figer sur un commit avant la spec.

## Sources
Liens ci-dessus, tous ouverts par le sous-agent `doc-libs`, sauf le PDF du working paper Monash (403).
