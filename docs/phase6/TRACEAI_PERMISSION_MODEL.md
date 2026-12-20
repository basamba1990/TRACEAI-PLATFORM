# TRACEAI — modèle de permissions (Phase 6)

`Policy` est une allowlist explicite d’outils et de noms relatifs de fichiers. Toute règle absente est refusée. La lecture résout le chemin et interdit la sortie du répertoire racine autorisé. L’addition accepte uniquement deux scalaires numériques finis. La création du rapport ne produit qu’une sortie de démonstration locale.

`ALLOW`/`DENY` documente la décision du prototype à l’appel. `VERIFIED` n’implique pas qu’un système externe a empêché le contournement du processus. Le modèle ne couvre ni isolation OS, concurrence, liens symboliques malveillants en temps réel, privilèges administrateur, ni outils qui ne passent pas par cette interface. Le répertoire est une fixture de test, jamais un répertoire utilisateur choisi implicitement.
