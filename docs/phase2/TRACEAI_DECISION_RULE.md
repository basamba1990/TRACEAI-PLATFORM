# TRACEAI — règle de décision température

**Version :** 0.1.0  
**Statut :** PROPOSÉE — NON APPROUVÉE

## Objet

Une règle de décision doit relier une exigence spécifiée, un résultat de mesure et l’incertitude à une déclaration de conformité. TRACEAI ne possède pas encore d’exigence produit, de tolérance ni de responsabilité de décision approuvée.

## États logiciels provisoires

| État | Signification dans la préparation |
|---|---|
| `NOT_EVALUATED` | aucun modèle et aucune règle approuvés pour une conclusion métrologique |
| `INCONCLUSIVE` | les preuves ou paramètres requis pour conclure sont insuffisants |
| `PASS` | réservé à une future règle approuvée et versionnée |
| `FAIL` | réservé à une future règle approuvée et versionnée |

Le code actuel ne doit produire ni `PASS` ni `FAIL` de conformité.

## Éléments à décider avant activation

- spécification applicable et source de la tolérance ;
- limites et inclusivité des bornes ;
- utilisation ou non de l’incertitude ;
- bandes de garde ;
- risque de fausse acceptation et de faux rejet ;
- rôle du client, du laboratoire et du responsable de décision ;
- version et date d’entrée en vigueur de la règle.

JCGM 106 traite du rôle de l’incertitude dans l’évaluation de la conformité [1]. ILAC G8:09/2019 est une guidance sur les règles de décision et les déclarations de conformité [2]. Ces documents doivent être examinés avec le contexte contractuel et technique réel. Ils ne fournissent pas une tolérance universelle pour TRACEAI.

## État actuel

La règle est une proposition documentaire. Aucun critère numérique n’est activé et aucun statut de conformité n’est produit.

## References

[1]: https://www.bipm.org/documents/20126/2071204/JCGM_106_2012_E.pdf/fe9537d2-e7d7-e146-5abb-2649c3450b25?version=1.19&t=1775224174499&download=true "JCGM 106:2012 — The role of measurement uncertainty in conformity assessment"
[2]: https://ilac.org/?ddownload=122722 "ILAC G8:09/2019 — Guidelines on Decision Rules and Statements of Conformity"
