# TRACEAI — provenance des simulations

**Version :** 0.1.0  
**Statut :** CADRE PROPOSÉ

Une future preuve de simulation devra relier un identifiant de modèle, une version de solveur, l’environnement logiciel, les dépendances, les paramètres physiques, les conditions, la discrétisation, la configuration, les entrées, les sorties, l’historique et les empreintes SHA-256.

Les fichiers originaux doivent être conservés. Toute transformation doit produire un nouvel artefact lié à l’original. Les données d’entraînement, de validation et de test doivent être distinguées lorsqu’un modèle d’apprentissage sera étudié.

Le benchmark actuel ne contient aucun résultat d’expérience ni observation physique. Sa provenance se limite à la spécification mathématique déclarée et au code de référence analytique.
