# TRACEAI — comparaison d’interopérabilité, Phase 7

Comparaison fondée sur les spécifications officielles consultées le 20 décembre 2026; chaque technologie couvre une couche différente.

| Technologie | Apport pertinent | Limite pour ce paquet | Décision prototype |
|---|---|---|---|
| JSON (RFC 8259) | Sérialisation textuelle pour données structurées. L’objet JSON n’a pas d’ordre sémantique. Les clés dupliquées entraînent un comportement divergent. [1] | N’impose ni vocabulaire applicatif ni validation de l’intégrité | Format descripteur/manifeste en UTF-8; rejeter les clés dupliquées |
| JSON Schema 2020-12 | Langage déclaratif pour annoter et valider la structure JSON. [2] | Ne définit pas l’empaquetage, la provenance ou une politique de confiance | Épingler 2020-12 pour une validation formelle future; le prototype utilise un validateur manuel |
| CSV / RFC 4180 | Format de table et type MIME text/csv documentés dans un RFC informatif. [3] | Le RFC signale qu’il n’existe pas de spécification unique implémentée uniformément | Conserver les octets comme artefact; conserver séparément le contrat des colonnes |
| JSON-LD 1.1 | JSON avec des termes liés à des IRI via un contexte. [4] | L’interprétation dépend du contexte et de l’expansion sémantique | Réservé aux métadonnées RO-Crate; aucune récupération réseau du contexte pendant la vérification |
| W3C PROV / PROV-O | Vocabulaire/modèle d’entités, activités et agents pour l’échange de provenance. [5] | Ne remplace pas le conteneur, les empreintes ou la confiance | Extension possible si un graphe de provenance riche est requis |
| RO-Crate 1.1 | Profil recommandé pour empaqueter et décrire ressources de recherche avec JSON-LD. [6] | Ne couvre pas à lui seul l’authenticité cryptographique | Base choisie pour le graphe racine et les relations de fichiers |
| SPDX 3.0 | Standard ouvert axé sur les informations de composants logiciels et SBOM. [7] | Ne modélise pas toutes les preuves, données et rapports du paquet | Réserver aux artefacts logiciels pertinents, pas comme enveloppe racine |
| DSSE 1.0.2 | Enveloppe qui signe le type et les octets du payload selon une procédure d’encodage pré-authentifiée. [8] | Les algorithmes et clés de confiance sont convenus hors bande; la signature ne valide pas la vérité du contenu | Candidat futur; omis avant définition des clés, identités, révocation et besoin |

## Conclusion

Adopter ZIP + métadonnées RO-Crate 1.1 comme hypothèse de packaging, JSON pour l’index d’intégrité TRACEAI, JSON Schema pour une future validation formelle de structure; conserver les données dans leur format natif. PROV et SPDX s’emploient comme vocabulaires/artefacts complémentaires selon besoin, pas comme conteneur universel. Le profil proposé n’est pas présenté comme conformité Ro-Crate complète ni comme standard reconnu.

## References

[1]: https://www.rfc-editor.org/rfc/rfc8259 "RFC 8259 JSON Data Interchange Format"
[2]: https://json-schema.org/draft/2020-12 "JSON Schema Draft 2020-12"
[3]: https://www.rfc-editor.org/rfc/rfc4180/ "RFC 4180 Common Format and MIME Type for CSV Files"
[4]: https://www.w3.org/TR/json-ld11/ "JSON-LD 1.1 W3C Recommendation"
[5]: https://www.w3.org/TR/prov-o/ "PROV-O W3C Recommendation"
[6]: https://www.researchobject.org/ro-crate/1.1/ "RO-Crate Metadata Specification 1.1"
[7]: https://spdx.dev/use/specifications/ "SPDX Specifications"
[8]: https://github.com/dsse-lf/dsse/blob/master/protocol.md "DSSE Protocol Version 1.0.2"
