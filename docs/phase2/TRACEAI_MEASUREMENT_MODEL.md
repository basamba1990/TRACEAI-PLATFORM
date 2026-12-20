# TRACEAI — modèle de mesure température

**Version :** 0.1.0  
**Statut :** PROPOSÉ — NON APPROUVÉ

## Mesurande

Le mesurande doit décrire la grandeur réellement déterminée, l’objet ou milieu, la position, la base temporelle et les conditions d’utilisation. Pour le premier cas TRACEAI, ces éléments restent **INCONNUS** tant que le dispositif expérimental n’est pas choisi.

## Indications comparées

Le calcul logiciel provisoire peut représenter une différence entre indications :

```text
ΔT_i = T_sensor,i − T_reference,i
```

Cette expression est une sortie calculée possible. Elle ne définit pas à elle seule une erreur de mesure complète ni une évaluation de conformité.

## Variables à documenter

| Variable | Description | Statut |
|---|---|---|
| `T_sensor` | indication du dispositif soumis à évaluation | PROPOSÉ |
| `T_reference` | indication de la référence | PROPOSÉ |
| unité | unité explicitement déclarée et justifiée | À EXAMINER |
| instant | instant ou intervalle associé à l’indication | À EXAMINER |
| position | emplacement spatial de la mesure | INCONNU |
| conditions | état thermique et environnemental | INCONNU |
| correction | correction éventuelle de l’indication | BLOQUÉ — APPROBATION REQUISE |

## Modèle complet à établir

Le modèle final doit identifier les grandeurs d’entrée, la fonction de mesure, les coefficients de sensibilité, les distributions, les contributions de type A et B lorsqu’elles sont pertinentes, les corrélations et les unités. Le GUM fournit le cadre général à examiner ; le VIM fournit le vocabulaire de référence [1] [2].

Aucune correction de calibration ne doit être appliquée dans TRACEAI avant que son signe, son domaine, sa méthode d’interpolation et son incertitude soient approuvés.

## État d’approbation

Aucun mesurande réel, instrument, montage ou modèle complet n’est approuvé. Le moteur reste limité à l’intégrité, à la provenance et à la préparation de données. Le statut métrologique est `NOT_EVALUATED`.

## References

[1]: https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf/cb0ef43f-baa5-11cf-3f85-4dcd86f77bd6?version=1.24&t=1775224054694&download=true "JCGM 100:2008 — Guide to the expression of uncertainty in measurement"
[2]: https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf/f0e1ad45-d337-bbeb-53a6-15fe649d0ff1?version=1.24&t=1775224222346&download=true "JCGM 200:2012 — International Vocabulary of Metrology"
