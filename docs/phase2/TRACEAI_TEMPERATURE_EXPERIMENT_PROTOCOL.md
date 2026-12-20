# TRACEAI — protocole expérimental température

**Version documentaire :** 0.1.0  
**Statut :** PROPOSÉ — À EXAMINER  
**Périmètre :** préparation d’un premier cas expérimental, sans validation métrologique

## Objet

Ce protocole doit relier un fichier de données brutes à un mesurande défini, aux instruments utilisés, aux conditions expérimentales, aux informations d’étalonnage, aux calculs autorisés et au dossier de preuves numérique. Il ne constitue pas une approbation métrologique et ne définit pas de tolérance de conformité.

## Cas expérimental proposé

Le cas minimal compare l’indication d’un capteur de température soumis à évaluation à l’indication d’un instrument de référence dans un même dispositif thermique. Le dispositif peut être un bain agité, une enceinte ou un autre système dont le choix reste **INCONNU**.

Le mesurande, le fluide ou objet mesuré, la position de mesure et le régime thermique doivent être définis avant l’acquisition. Leur état actuel est **À EXAMINER**.

## Dispositif et instruments

| Élément | Contenu attendu | Statut |
|---|---|---|
| Capteur évalué | fabricant, modèle, série, technologie, résolution, plage, sortie | INCONNU |
| Référence | fabricant, modèle, série, certificat, domaine couvert | INCONNU |
| Montage | bain, enceinte, surface ou fluide ; schéma et positions | INCONNU |
| Acquisition | lecteur, logiciel, fréquence, format et horloge | PROPOSÉ |
| Conditions | température ambiante, stabilité, installation, immersion ou contact | À EXAMINER |

Une copie ou un identifiant du certificat d’étalonnage doit être associé à chaque instrument. Aucune information de certificat ne doit être inventée.

## Séquence proposée

1. Attribuer un identifiant d’expérience et une version de protocole.
2. Photographier ou schématiser le montage et enregistrer les positions.
3. Enregistrer les identifiants des instruments et les preuves d’étalonnage disponibles.
4. Installer les sondes selon une procédure écrite.
5. Définir le temps de stabilisation à partir d’un critère approuvé, non d’une valeur arbitraire.
6. Acquérir les observations avec des horodatages UTC explicites.
7. Enregistrer les conditions ambiantes et les événements pouvant influencer la série.
8. Préserver le fichier brut en lecture seule logique et calculer son empreinte.
9. Produire un rapport de validation structurelle sans conclure sur la conformité.

Le nombre de points, la durée de stabilisation, la fréquence et le nombre de répétitions sont **À EXAMINER** avec le responsable de l’expérience et un métrologue.

## Synchronisation et positionnement

Les deux indications doivent être associées à une base temporelle documentée. La simultanéité effective, le décalage des acquisitions et la méthode de synchronisation sont **INCONNUS**. La distance entre sondes, leur profondeur d’immersion et le gradient spatial doivent être enregistrés avant l’essai.

## Données et preuves à conserver

Le dossier doit conserver les données brutes, le manifeste de fichier, les métadonnées, les certificats ou leur statut, le protocole versionné, les événements d’acquisition, les paramètres logiciels, les erreurs de validation et les sorties calculées autorisées. Les originaux ne doivent pas être écrasés.

## Résultat autorisé dans cette phase

TRACEAI peut produire un dossier de provenance et une validation structurelle. Le statut métrologique reste `NOT_EVALUATED`. Aucun `PASS`, `FAIL`, correction, incertitude ou déclaration de conformité n’est activé.

## Références

Le cadre de l’incertitude et du vocabulaire est à examiner dans le GUM et le VIM [1] [2]. Les pratiques de calibration de thermomètres décrites par le NIST illustrent l’importance du type d’instrument, du domaine de température, de la référence et du dispositif de comparaison [3]. ISO/IEC 17025 concerne la compétence et le fonctionnement des laboratoires d’essais et d’étalonnage ; ce protocole ne revendique pas cette conformité [4].

## References

[1]: https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf/cb0ef43f-baa5-11cf-3f85-4dcd86f77bd6?version=1.24&t=1775224054694&download=true "JCGM 100:2008 — Guide to the expression of uncertainty in measurement"
[2]: https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf/f0e1ad45-d337-bbeb-53a6-15fe649d0ff1?version=1.24&t=1775224222346&download=true "JCGM 200:2012 — International Vocabulary of Metrology"
[3]: https://www.nist.gov/pml/sensor-science/thermodynamic-metrology/industrial-thermometer-calibrations "NIST — Industrial Thermometer Calibrations"
[4]: https://www.iso.org/standard/66912.html "ISO/IEC 17025:2017 — General requirements for the competence of testing and calibration laboratories"
