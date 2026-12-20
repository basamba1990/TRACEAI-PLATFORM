# TRACEAI — protocole de vérification indépendante, Phase 7

1. Recevoir le ZIP comme fichier non fiable; ne pas l’extraire dans le système de fichiers.
2. Ouvrir l’archive et rejeter noms dupliqués, chemins absolus/parent, liens symboliques, tailles excessives et schéma inconnu.
3. Vérifier présence du descripteur, manifeste, README et métadonnées RO-Crate.
4. Valider l’index de paquet, le digest SHA-256 du manifeste, la liste exacte et les longueurs/digests des contenus.
5. Vérifier que le profil JSON-LD RO-Crate minimal a un descripteur metadata et un Dataset racine.
6. Émettre le rapport local `VERIFIED`, `REJECTED` ou `INCOMPLETE`, les axes de contrôle et les anomalies. Les affirmations embarquées ne sont pas des verdicts.

Le CLI `traceai-package verify` fonctionne en local, sans base TRACEAI ni réseau. Une vérification réussie établit cohérence des octets présents avec le manifeste reçu, et non identité, exhaustivité historique, absence d’actions cachées, vérité des affirmations ou validité scientifique.
