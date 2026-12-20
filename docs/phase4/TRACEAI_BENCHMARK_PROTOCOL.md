# TRACEAI — protocole du benchmark thermique 1D

**Version :** 0.1.0  
**Statut :** PROPOSÉ POUR DÉVELOPPEMENT

## Paramètres déclarés

- Domaine : `0 ≤ x ≤ 1 m`.
- Conditions aux limites : `T(0) = T(1) = 300 K`.
- Conductivité proposée : `k = 2 W/(m·K)`.
- Source volumique proposée : `q = 100 W/m³`.
- Équation : `-k d²T/dx² = q`.
- Référence analytique : `T(x) = 300 + 25x(1-x)`.

Ces valeurs sont les paramètres d’un benchmark mathématique de développement. Elles ne sont pas des données expérimentales et ne définissent pas une propriété d’un système industriel.

## Exécution future

Une exécution numérique future devra enregistrer le solveur, sa version, l’environnement, le maillage, la discrétisation, les paramètres, les conditions initiales et aux limites, l’historique, les fichiers de sortie et leurs empreintes. Aucun solveur numérique n’est inclus dans cette tranche.

## Critères à examiner

Les écarts à la référence analytique, la convergence de maillage, l’ordre numérique et les critères d’arrêt restent à définir. Aucun seuil de réussite n’est fixé.
