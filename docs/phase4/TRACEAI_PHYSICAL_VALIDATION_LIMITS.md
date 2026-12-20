# TRACEAI — limites de validation physique

**Version :** 0.1.0  
**Statut :** LIMITATIONS ACTIVES

Le benchmark analytique 1D ne constitue pas une validation expérimentale. Il ne représente pas automatiquement un transfert thermique industriel, un modèle CFD, un PINN, un jumeau numérique ou un système multiphysique.

Aucune donnée expérimentale n’est fournie. Aucune affirmation sur une réalité physique, une précision instrumentale, une généralisation ou une conformité ne peut être déduite du benchmark.

Pour un futur PINN, les données d’entraînement, de validation et de test devront être séparées. Une erreur faible sur les données d’entraînement ne suffira pas à déclarer le modèle validé.

Les règles métrologiques Phase 2 restent inchangées et `metrology.status` demeure `NOT_EVALUATED`.
