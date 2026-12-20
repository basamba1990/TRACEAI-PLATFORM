# TRACEAI — spécification de vérification scientifique

**Version :** 0.1.0  
**Statut :** EXTENSION INITIALE — BENCHMARK MATHÉMATIQUE UNIQUEMENT

## Pré-requis vérifiés

La Phase 1.1 est implémentée et testée. La Phase 3 fournit une vérification technique de manifestes et de provenance. Le dépôt était propre et synchronisé avec GitHub au commit `35f2375`, et 22 tests passaient avant cette extension.

## Périmètre implémenté

TRACEAI contient maintenant un descripteur de benchmark thermique analytique 1D dans `scientific_benchmark.py`. Il enregistre explicitement l’équation, le domaine, les conditions aux limites, `k`, `q`, l’identifiant du benchmark et les cinq dimensions de vérification dans des champs séparés.

La fonction analytique est la référence mathématique déclarée :

```text
T(x) = 300 + 25 x (1 - x), pour 0 ≤ x ≤ 1
```

Le module n’est pas un solveur CFD et ne revendique aucune validation physique.

## Dimensions distinctes

1. Intégrité des fichiers.
2. Vérification computationnelle de l’exécution par rapport à la spécification.
3. Vérification numérique de convergence, discrétisation et erreurs.
4. Validation physique par comparaison à des observations indépendantes.
5. Reproductibilité d’une exécution documentée.

Chaque dimension est indépendante et initialisée à `NOT_EVALUATED` dans la spécification du benchmark.
