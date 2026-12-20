# TRACEAI — spécification d’assurance IA

**Version :** 0.1.0  
**Statut :** EXTENSION INITIALE — CONTRÔLE TECHNIQUE UNIQUEMENT

## Pré-requis vérifiés

Les phases antérieures sont présentes et testées : Phase 1.1 (`8ddc2ef`, `e5278a6`), Phase 2 documentaire (`402b62d`), Phase 3 (`1159e52`, `35f2375`) et Phase 4 (`cf30162`). Le dépôt était synchronisé avec `origin/main` et 25 tests passaient avant cette extension.

## Portée

TRACEAI documente les preuves disponibles pour un système IA : données, modèle, configuration, environnement, évaluation et limites. Une preuve d’intégrité ou de reproductibilité ne constitue pas une preuve de qualité, de sécurité, de validité ou de fiabilité générale.

## Architecture retenue

La première tranche regroupe le contrat minimal dans `traceai.ai_assurance` afin d’éviter neuf modules sans responsabilité réellement indépendante. Les responsabilités sont séparées dans le contrat : provenance des données, identité/intégrité du modèle, configuration, environnement, protocole d’évaluation, benchmark, reproductibilité et rapport d’assurance.

## Axes séparés

`integrity`, `provenance`, `reproducibility`, `evaluation_quality` et `limitations_risks` ont des statuts indépendants. Aucun statut global de fiabilité IA n’est produit.

## Statuts

`VERIFIED`, `FAILED`, `INCOMPLETE` et `NOT_EVALUATED` décrivent uniquement des contrôles techniques effectivement réalisés.
