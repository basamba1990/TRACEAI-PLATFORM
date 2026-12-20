# TRACEAI — schéma du paquet, Phase 7

La version prototype `0.1.0` a les quatre fichiers racine obligatoires `package.json`, `manifest.json`, `ro-crate-metadata.json` et `README.md`; les fichiers de preuve résident sous `source-data/`. Les noms d’archive doivent être relatifs POSIX, uniques, sans `..`, liens symboliques ou séparateurs Windows. Le paquet doit contenir au moins un fichier de données.

`package.json` porte `format=TRACEAI_EVIDENCE_PACKAGE`, `schema_version`, `package_id`, `created_at`, producteur et digest du manifeste. `manifest.json` porte `manifest_schema=traceai.package-manifest/0.1.0`, algorithme `sha256`, une liste de chemins, tailles et empreintes. `ro-crate-metadata.json` suit la forme RO-Crate 1.1 minimale (`@context`, graphe, racine Dataset et descripteur CreativeWork). JSON UTF-8; clés dupliquées rejetées par le vérificateur.

Le code Python constitue le validateur prototype effectif; il n’est pas présenté comme une implémentation JSON Schema 2020-12. Les plafonds de taille/entrée sont des limites locales d’essai, pas une garantie de résistance aux archives malveillantes. Aucune signature n’est incluse.
