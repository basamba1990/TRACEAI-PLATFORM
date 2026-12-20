# TRACEAI — modèle d’incertitude température

**Version :** 0.1.0  
**Statut :** PROPOSÉ — À EXAMINER, AUCUN CALCUL ACTIVÉ

## Sources candidates

Les sources candidates comprennent la référence, le capteur évalué, la résolution, la répétabilité, la synchronisation temporelle, la stabilité, l’environnement, l’installation et les gradients spatiaux. Cette liste est une liste d’examen, pas une liste de contributions retenues.

| Contribution candidate | Donnée nécessaire | Statut |
|---|---|---|
| Référence | certificat, domaine et incertitude | INCONNU |
| Capteur | spécification ou étalonnage | INCONNU |
| Résolution | résolution réelle du système de lecture | INCONNU |
| Répétabilité | série répétée selon protocole | INCONNU |
| Synchronisation | horodatages et décalage caractérisé | INCONNU |
| Stabilité | observations temporelles et critère approuvé | À EXAMINER |
| Gradient | position et étude spatiale | INCONNU |

## Forme générale à examiner

Pour une différence entre deux indications, une forme générale peut être écrite :

```text
u_c²(ΔT) = u²(T_sensor) + u²(T_reference) − 2 cov(T_sensor, T_reference)
```

Cette expression ne sera pas codée comme modèle opérationnel avant l’identification des grandeurs d’entrée et des corrélations. Le GUM et GUM-6 sont les références de travail pour le modèle et sa propagation [1] [2].

Le choix d’un facteur de couverture et d’une incertitude élargie n’est pas arrêté. Les tableaux NIST consultés montrent que des incertitudes annoncées peuvent dépendre du type d’instrument et de la plage, et que certaines composantes peuvent être exclues du périmètre d’une calibration donnée [3]. Ces valeurs ne doivent pas être réutilisées pour TRACEAI.

## Décisions interdites dans cette phase

TRACEAI ne doit pas supposer une contribution nulle, une indépendance, une distribution, un facteur `k`, une tolérance ou une bande de garde. Une information absente doit être enregistrée comme manquante et conduire à `NOT_EVALUATED` pour la conclusion métrologique.

## Porte d’approbation

Le modèle ne pourra devenir opérationnel qu’après revue du mesurande, du dispositif, des contributions et des corrélations par une personne compétente. Aucune approbation n’est enregistrée.

## References

[1]: https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf/cb0ef43f-baa5-11cf-3f85-4dcd86f77bd6?version=1.24&t=1775224054694&download=true "JCGM 100:2008 — Guide to the expression of uncertainty in measurement"
[2]: https://www.bipm.org/documents/20126/2071204/JCGM_GUM_6_2020.pdf/d4e77d99-3870-0908-ff37-c1b6a230a337?version=1.15&t=1775224426559&download=true "JCGM GUM-6:2020 — Developing and using measurement models"
[3]: https://www.nist.gov/pml/sensor-science/thermodynamic-metrology/industrial-thermometer-calibrations "NIST — Industrial Thermometer Calibrations"
