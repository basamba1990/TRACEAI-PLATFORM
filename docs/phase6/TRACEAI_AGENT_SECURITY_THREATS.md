# TRACEAI — menaces et limites de sécurité (Phase 6)

| Menace | Contrôle expérimental | Limite résiduelle |
|---|---|---|
| Altération après enregistrement | SHA-256 par événement et chaîne | Un attaquant réécrit tout le journal et recalcule les hashes sans ancrage externe |
| Action interdite | Allowlist explicite, refus par défaut, événement de refus | Bypass si action exécutée hors de l’interface |
| Identifiant réutilisé | UUID et détection des doublons dans le vérificateur | Pas de registre global ni protection contre tous générateurs compromis |
| Événement manquant | Vérification des liens entre événements fournis | Suppression d’une suffixe ou journal tronqué peut ne pas être détectable sans ancrage/compte externe |
| Horodatage incohérent | ISO-8601 UTC issu de l’horloge système | Horloge falsifiée, dérive et ordre réel non garantis |
| Rapport falsifié | Hash du résultat référencé | Le rapport ne certifie pas ses propres entrées ni son auteur |
| Secret/donnée personnelle | Pas de texte d’instruction ou de résultat brut dans le journal | Les hashes peuvent révéler des valeurs devinables ; les arguments restent à minimiser |
| Dépendance fournisseur | Prototype Python local, sans SaaS | Dépendance à l’OS, Python, stockage local et opérateur |

Une chaîne de hachage est un mécanisme de détection d’altérations partielles, pas une preuve qu’une action a eu lieu. Événements absents ne signifient pas actions absentes. Aucun niveau de sécurité certifié n’est revendiqué.
