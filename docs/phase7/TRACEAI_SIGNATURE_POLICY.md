# TRACEAI — politique de signature, Phase 7

## Décision

Aucune signature numérique n’est activée dans le prototype. Aucune clé n’est générée, embarquée, gérée, renouvelée, révoquée ou validée. Le digest détecte les changements accidentels/partiels par rapport aux valeurs contenues dans le paquet; un auteur capable de reconstruire l’archive peut recalculer ces valeurs.

## Distinctions

- **Intégrité** : les octets correspondent aux digests référencés.
- **Authenticité** : le contenu a été signé par une clé contrôlée selon un mécanisme donné.
- **Identité** : rattachement de la clé à une personne/organisation vérifiée.
- **Autorité** : droit de cette identité à émettre cette affirmation.
- **Validité scientifique/métrologique** : qualité de la méthode et des données, hors portée d’une signature.

DSSE est un candidat d’enveloppe, pas une politique de confiance. Avant d’ajouter signature, définir type/encodage du payload signé, clés de confiance et sources, algorithmes, rotation, révocation/expiration, identité autorisée, erreurs de vérification et gestion d’horodatage. La signature d’un résultat producteur ne doit jamais être interprétée comme validation de sa vérité.
