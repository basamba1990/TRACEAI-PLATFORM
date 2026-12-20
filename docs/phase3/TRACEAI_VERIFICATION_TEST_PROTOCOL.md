# TRACEAI — protocole de tests de vérification

**Version :** 0.1.0  
**Statut :** EXÉCUTÉ SUR FIXTURES SYNTHÉTIQUES

## Commande

```bash
python3 -m pytest -q
```

## Scénarios couverts

Les tests utilisent des fichiers synthétiques créés dans des répertoires temporaires. Aucun fichier expérimental réel n’est modifié.

| Scénario | Résultat attendu |
|---|---|
| fichier original intact | `VERIFIED` |
| fichier source modifié | `FAILED`, hash incohérent |
| hash de manifeste incorrect | `FAILED` |
| manifeste altéré | `FAILED` |
| champ obligatoire absent | `FAILED` |
| version logicielle incohérente | `FAILED` |
| preuve source manquante | `INCOMPLETE` |
| résultats comparés différents | anomalie `RESULT_MISMATCH` |
| données CSV dupliquées | rejet structurel par la validation existante |

La couverture de validation CSV existante continue de s’exécuter avec les tests de la fondation. Ces tests vérifient des contrôles techniques et ne constituent pas une validation métrologique.
