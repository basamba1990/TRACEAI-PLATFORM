# TRACEAI — spécification d’échange de preuves, Phase 7

**Statut :** prototype local expérimental, profil proposé `TRACEAI_EVIDENCE_PACKAGE/0.1.0`; non approuvé comme standard.

## Choix

Archive ZIP autoportante contenant `package.json`, `manifest.json`, `ro-crate-metadata.json`, `README.md` et des fichiers sous `source-data/`. La description de contenu suit un profil minimal compatible avec la structure RO-Crate 1.1; une enveloppe d’intégrité TRACEAI relie les octets du manifeste au descripteur et liste par chemin chaque fichier. L’outil de vérification lit directement l’archive avec la bibliothèque standard, sans serveur TRACEAI ni téléchargement de contexte.

## Éléments identifiés

- `package_id`: UUID; `schema_version`: version du format du paquet, séparée de `producer.software_version`.
- `created_at`: timestamp ISO 8601 UTC du système producteur.
- `manifest`: chemin et SHA-256 du manifeste; le manifeste liste SHA-256 et taille des fichiers de contenu.
- `claims`: authenticité et validité scientifique explicitement `NOT_EVALUATED`.
- Les données fournies sont copiées, pas modifiées; les liens symboliques de la source sont refusés.

## Vérification / décisions

Le destinataire contrôle structure, liste exacte, versions, métadonnées RO-Crate de base, hash du manifeste et hashes/taille des contenus. Tout résultat producteur est traité comme une donnée non fiable : le rapport de vérification indépendant du paquet décrit uniquement les tests locaux opérés.

Aucune signature n’est implémentée en Phase 7 : l’échange ne dispose pas encore de politique de confiance, distribution/révocation de clés ou besoin de preuve d’identité. Intégrité, authenticité, identité, autorité et validité scientifique sont des propriétés distinctes. Le schéma reste expérimental et extensible après revue.
