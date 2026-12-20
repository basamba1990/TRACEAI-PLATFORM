# TRACEAI — protocole d’audit agent (Phase 6)

1. Créer un répertoire temporaire contenant un fichier synthétique `authorized.txt`.
2. Instancier l’agent avec une allowlist ne contenant que ce fichier.
3. Exécuter la lecture, l’addition 2+3, puis générer le rapport ; exporter les événements.
4. Vérifier les empreintes et liens conservés, puis comparer chaque `permission_check` à la politique déclarée.
5. Répéter avec fichier interdit, outil absent, interruption après lecture, événement omis et altération du journal.
6. Joindre le code/version, les entrées synthétiques, la commande et sorties des tests. Séparer faits enregistrés, interprétations et inconnues.

Un résultat `VERIFIED` est restreint à la cohérence structurelle et cryptographique des événements conservés. Il ne valide ni exécution réelle, exhaustivité, exactitude du rapport ni qualité de décision.
