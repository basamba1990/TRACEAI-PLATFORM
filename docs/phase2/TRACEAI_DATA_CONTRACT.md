# TRACEAI — contrat de données température

**Version :** 0.1.0  
**Statut :** PROPOSÉ — À EXAMINER

## Fichier brut

Le fichier source doit être conservé sans modification et identifié par son nom, sa taille, son empreinte SHA-256, son origine déclarée et son identifiant d’expérience. Le hash établit une identité d’octets relative au manifeste ; il ne décrit pas l’exactitude de la mesure.

## Champs proposés

| Champ | Type proposé | Statut |
|---|---|---|
| `timestamp_utc` | chaîne ISO-8601 UTC | PROPOSÉ |
| `reference_temperature_c` | nombre déclaré en °C | PROPOSÉ |
| `sensor_temperature_c` | nombre déclaré en °C | PROPOSÉ |
| `sensor_id` | chaîne | PROPOSÉ |
| `reference_instrument_id` | chaîne | PROPOSÉ |
| `experiment_id` | identifiant externe | À EXAMINER |
| `protocol_version` | chaîne versionnée | À EXAMINER |
| `temperature_unit` | valeur explicite, contrat logiciel actuel `degC` | PROPOSÉ |
| conditions | objet versionné | INCONNU |

Le logiciel ne doit pas deviner une unité, un fuseau horaire, une valeur absente ou une correction.

## Métadonnées associées

Le paquet doit pouvoir référencer les instruments, certificats disponibles, domaine d’application, conditions, méthode d’acquisition, opérateur déclaré, versions logicielles, protocole et événements de transformation. Les certificats et données industrielles ne doivent pas être inventés.

## Conservation et provenance

L’original, le manifeste, les validations, les paramètres et les versions doivent rester liés. Une transformation doit créer un nouvel artefact et conserver la relation avec l’original. Les erreurs de lecture et informations manquantes doivent être visibles.

## Comportements non définis

Le protocole expérimental doit encore préciser les valeurs nulles, les colonnes supplémentaires, la précision décimale, les doublons, la synchronisation et les règles de rejet. Les comportements actuellement implémentés sont des contrôles logiciels provisoires, pas des exigences expérimentales approuvées.

## Statut métrologique

Tout paquet produit avant approbation du modèle et de la règle de décision reste `NOT_EVALUATED`.
