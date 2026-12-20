# TRACEAI — spécification de vérification indépendante

**Version :** 0.1.0  
**Statut :** IMPLÉMENTATION INITIALE — contrôle technique uniquement

## Périmètre

La première tranche vérifie un manifeste JSON et le fichier source associé. Elle contrôle la structure minimale du manifeste, l’existence du fichier, son nom, sa taille, son SHA-256, la version logicielle déclarée et le maintien de `metrology.status = NOT_EVALUATED`.

Le vérificateur ne conclut pas sur l’exactitude d’une mesure, la validité d’un étalonnage, la traçabilité métrologique ou la conformité.

## Architecture réellement implémentée

- `verification_report` : objets structurés de rapport et d’anomalie.
- `manifest_validator` : contrôles indépendants des champs et du schéma.
- `provenance_validator` : lecture binaire et recalcul indépendant du SHA-256, de la taille et du nom.
- `version_validator` : comparaison avec une version attendue.
- `independent_comparator` : comparaison canonique de résultats déjà matérialisés.
- `reproduction_engine` : frontière explicite pour la comparaison future, sans recalcul métrologique.
- `evidence_verifier` : orchestration et attribution du statut.
- `verification_cli` : commande `traceai-verify`.

Le vérificateur ne rappelle pas `build_manifest` pour recalculer le hash. La dépendance partagée restante est la convention de schéma, la version logicielle et la représentation JSON ; cette limite est déclarée et doit être réduite lors d’une revue ultérieure.

## Statuts techniques

| Statut | Règle |
|---|---|
| `VERIFIED` | Toutes les vérifications demandées passent. |
| `FAILED` | Une preuve présente est incohérente ou altérée. |
| `INCOMPLETE` | Une preuve nécessaire manque ou ne peut pas être évaluée. |
| `NOT_EVALUATED` | Réservé à une vérification non exécutée ; ce n’est pas un statut métrologique. |

Le rapport conserve toujours `metrology_status = NOT_EVALUATED` pour les paquets produits par la fondation actuelle.
