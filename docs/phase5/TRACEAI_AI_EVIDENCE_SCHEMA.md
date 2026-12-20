# TRACEAI — schéma d’évidence IA

**Version :** 0.1.0  
**Statut :** PROPOSÉ, PARTIELLEMENT IMPLÉMENTÉ

## Sections

- `case_id` : identifiant du dossier.
- `data.synthetic` et `data.splits` : origine déclarée et séparation `train`, `validation`, `test`.
- `model` : identifiant, version et empreinte de l’artefact.
- `training` : configuration, environnement et statut d’exécution.
- `evaluation` : protocole, métriques déclarées et résultats conservés, sans valeur inventée.
- `limitations` : limites et risques connus.
- `axes` : statuts séparés des cinq axes.

## Règles

Les données synthétiques doivent être explicitement marquées. Les trois splits doivent être distincts. Une empreinte SHA-256 établit une correspondance d’octets, pas une qualité scientifique. Les résultats absents restent `None` et ne sont pas remplacés par une métrique fictive.

Les modèles accessibles uniquement par API doivent enregistrer fournisseur, identifiant, version déclarée, date, paramètres, entrées autorisées, réponse et identifiant de requête lorsqu’ils sont disponibles. L’absence de poids ou d’infrastructure empêche de prétendre à une reproduction exacte.
