# TRACEAI — limitations de la vérification indépendante

**Version :** 0.1.0  
**Statut :** LIMITATIONS ACTIVES

- L’indépendance est partielle : le vérificateur partage la convention de manifeste, la version logicielle et la représentation JSON avec la production.
- La tranche actuelle ne vérifie pas encore un paquet multi-fichiers, une chaîne complète de provenance, les certificats, les métadonnées expérimentales ou les journaux d’événements.
- `reproduction_engine` compare des résultats déjà matérialisés ; il ne rejoue pas une acquisition ni un calcul métrologique.
- La comparaison canonique ne définit pas de tolérance numérique et ne compare pas de température selon une règle de conformité.
- Les statuts `VERIFIED`, `FAILED` et `INCOMPLETE` sont exclusivement techniques.
- Aucun calcul d’incertitude, facteur de couverture, tolérance, bande de garde ou décision PASS/FAIL n’est implémenté.
- Les fixtures sont synthétiques et ne prouvent pas la validité d’un protocole expérimental.
- `metrology.status` reste `NOT_EVALUATED`.
