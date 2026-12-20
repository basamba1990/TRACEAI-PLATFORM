# TRACEAI — spécification d’assurance d’agent (Phase 6)

**Version :** 0.1.0 — prototype local, statut expérimental.

## Objectif et périmètre

Documenter les événements observables d’un agent local déterministe dans un répertoire de test. Le prototype démontre un contrat et des contrôles, pas une surveillance universelle ni une certification. Il exécute une lecture explicitement autorisée, une addition de deux constantes et la production d’un rapport synthétique.

## Composants retenus

- Identité agent/modèle : événements du recorder ; le modèle est déclaré absent (code déterministe).
- Registre d’instructions : non séparé ; un hash d’instruction de démo limite la duplication et l’exposition du texte. Une évolution multi-agent/versionnée justifierait un registre dédié.
- Registre d’outils et permissions : tuple explicite `Policy`, refus par défaut, nom d’outil et ressource consignés.
- Enregistreur : événements UTC chaînés dans le processus, export JSON.
- Intégrité : SHA-256 canonique et lien vers l’événement précédent, vérification locale.
- Vérificateur d’action : comparaison politique/outil au point d’appel. Ce n’est pas une référence indépendante ni une preuve d’exécution externe.
- Rapport : sortie locale incluant limites et statut métrologique `NOT_EVALUATED`.

Les interfaces sont regroupées dans `traceai.agent_assurance`; aucun service, base distribuée, API ou module redondant n’est introduit.

## Sens des statuts

- `RECORDED` : l’implémentation a ajouté un événement au journal local ; l’action peut ne pas avoir été exécutée correctement.
- `VERIFIED` : contrôle technique déterminé réussi (par exemple décision de permission conforme à la règle présente, ou intégrité de la chaîne conservée) ; pas une preuve externe d’exécution.
- `REJECTED` : une permission explicite refuse l’action ou le vérificateur détecte une incohérence ; le rejet n’établit pas qu’aucune action parallèle n’a eu lieu.
- `INCOMPLETE` : outil absent, interruption ou absence d’événements empêchant de terminer/inspecter le cas.
- `NOT_EVALUATED` : question hors du périmètre implémenté, notamment l’identité d’un modèle IA ici absent et toute qualité métrologique/scientifique.

Ces états ne confondent pas action enregistrée, permission déclarée, exécution réelle, réussite fonctionnelle et validité scientifique.
