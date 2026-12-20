# TRACEAI — plan de tests Phase 7

| Scénario | Attendu |
|---|---|
| Archive intacte | `VERIFIED`, structure/versions/hashes/RO-Crate cohérents |
| Fichier modifié | `REJECTED` par taille/hash |
| Fichier supprimé | `INCOMPLETE`/liste divergente |
| Manifeste modifié | `REJECTED` par digest référencé dans package.json |
| Version inconnue | `REJECTED` avant d’interpréter les conclusions |
| Paquet incomplet | `INCOMPLETE` si fichier obligatoire absent |
| Signature invalide | N/A : aucune signature implémentée et aucune revendication de signature |
| Traversée de chemin / symlink | Rejet, aucune extraction dans le système de fichiers |

Exécution observée : `45 passed in 0.11s`; compilation Python et `git diff --check` réussis. Le smoke test CLI producteur/destinataire est terminé hors ligne sur une source synthétique et a retourné `RECORDED` puis `VERIFIED`. Les tests sont logiciels et synthétiques, non une certification de sécurité.
