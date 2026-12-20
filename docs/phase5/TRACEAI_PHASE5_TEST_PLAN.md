# TRACEAI — plan de tests Phase 5

**Version :** 0.1.0  
**Statut :** EXÉCUTÉ SUR FIXTURES SYNTHÉTIQUES

## Scénarios

| Scénario | Résultat attendu |
|---|---|
| trois splits distincts et déclarés synthétiques | structure acceptée |
| artefact et empreinte correspondants | intégrité `VERIFIED` |
| artefact modifié | intégrité `FAILED` |
| split dupliqué | contrôle technique `FAILED` |
| résultats d’évaluation absents | `evaluation_quality = NOT_EVALUATED` |
| données industrielles ou personnelles | non utilisées dans cette tranche |

Commande exécutée : `python3 -m pytest -q`. Les tests utilisent des fichiers temporaires synthétiques et ne constituent pas une validation de modèle IA.
