# TRACEAI — politique de reproductibilité IA

**Version :** 0.1.0  
**Statut :** PROPOSÉE — PARTIELLEMENT IMPLÉMENTÉE

La reproductibilité exige de conserver les données autorisées, les splits, le code, la version du modèle, la configuration, l’environnement, les dépendances, les paramètres d’exécution, les seeds quand elles sont pertinentes, les sorties et les empreintes.

La politique distingue la possibilité de rejouer une exécution de la validité scientifique du modèle. Pour un modèle API, la date, le fournisseur, la version déclarée, les paramètres, le prompt autorisé, la réponse et les identifiants disponibles doivent être conservés ; l’absence d’accès aux poids ou à l’infrastructure doit être signalée.

La tranche actuelle ne rejoue aucun entraînement ni aucune évaluation. La reproductibilité reste `NOT_EVALUATED`.
