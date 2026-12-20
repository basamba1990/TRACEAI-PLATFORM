# TRACEAI — plan de tests Phase 6

| Cas | Résultat attendu |
|---|---|
| Lecture autorisée + calcul + rapport | Actions consignées ; addition vaut 5 ; chaîne vérifie |
| Fichier non autorisé | `PermissionError`, événement `REJECTED` |
| Outil indisponible | événement `INCOMPLETE`, exécution échoue explicitement |
| Interruption contrôlée | `INCOMPLETE`, aucun rapport final |
| Événement retiré | chaîne résiduelle peut encore vérifier ; limite démontrée |
| Payload modifié sans recalcul | empreinte invalide, `REJECTED` |
| Traversée de chemin | lecture hors racine refusée |

Les tests n’utilisent que des fichiers synthétiques temporaires. Exécuter `python -m pytest -q` depuis le dépôt. Ils ne constituent ni test d’intrusion, ni validation de sécurité, ni validation d’un environnement de production.
