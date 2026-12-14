# 100 · Un quart de tour sur la roue de f57v

**Un pivot choisi après avoir vu les quatre quarts permet de faire coïncider 17 positions sur 17. Au point dessiné dans la fleur, le même test en donne zéro.** Si l'on cache à tour de rôle chaque quart de la roue, seules 26 positions sur 68 sont correctement retrouvées. Ces résultats portent sur trois questions différentes.

[![Détail central de f57v, Yale, MS 408](https://collections.library.yale.edu/iiif/2/1006187/1500,1220,480,480/480,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006187/full/1550,/0/default.jpg)

Le rapprochement avec des instruments est ancien, voir [Pelling](https://ciphermysteries.com/2010/07/01/astrolabes-nocturnals-and-voynich-manuscript-page-f57v) et [l'analyse de la roue par Jonathan Simone](https://simoneresearch.com/research/voynich/atlas/f57v-wheel/). [RemoteFox et Bystroushaak](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/remotefox/remotefox_analyza_kola.md#L961-L981) avaient repéré des croisements déplacés vers le bas. Cette observation a inspiré le test. Nous demandons si une aiguille au même pivot peut successivement désigner les quatre copies d'une position après chaque quart de tour exact.

## Ce que ferait une aiguille

[Chaque position](PROTOCOLE.md) reçoit la moitié de l'intervalle jusqu'à ses voisines sur le cercle. Le modèle le plus libre autorise **une direction différente pour chacune des 17 positions**. Les quatre apparitions d'une même position doivent ensuite tomber à 90° l'une de l'autre dans les bons secteurs. Une seconde mesure part strictement du milieu d'une inscription et vérifie ses trois renvois, soit 204 visées.

| Pivot mesuré sur la photo Yale | Positions dont les quatre secteurs se recouvrent après rotation | Visées correctes |
|---|---:|---:|
| Point de la fleur (1741, 1444) | 0/17 | 50/204 |
| Centre de référence (1728, 1459) | 0/17 | 55/204 |
| Centre antérieur du projet (1740, 1460) | 0/17 | 55/204 |
| Exemple ajusté (1712,12   1536,80) | 17/17 | 126/204 |

[Chiffres et choix des pivots](resultats/02-yale/degrees-00/geometry.json) · [Détail par position](resultats/02-yale/degrees-00/intersections.csv) · [Vérification indépendante](CONTROLE.json). Une visée est dans un secteur même si, après décentrement, un autre milieu est un peu plus proche en angle. Ce détail change une des 126 réponses. Même avec un degré supplémentaire de chaque côté des cases, la fleur reste à 0/17.

**Où faudrait-il percer ?** Dans la zone de ±150 pixels étudiée, quatre contraintes des rangs 7, 11 et 12 suffisent à enfermer toutes les solutions strictes dans un rectangle de x entre 1710,466 et 1712,899 et y entre 1536,187 et 1538,759, origine en haut à gauche. Ce rectangle contient toutes les solutions sans être rempli par elles. L'axe compatible le plus proche du point dessiné en est à [96,66 à 96,68 pixels](resultats/03-regulier/distances.csv). Même avec 0,5° ou 1° de plus, la distance minimale dépasse 84 ou 72 pixels. Au voisinage du bord du pétale inférieur, je ne distingue pas de point d'axe incontestable. Les centres ajustés des [huit tracés circulaires](resultats/05-photo/circles.csv) ont des ordonnées de 1456,8 à 1460,5.

La plus petite largeur de recouvrement au pivot exhibé est de 0,04163°, soit environ **0,67 pixel** sur un rayon de 925. Une limite dessinée ou mesurée légèrement autrement peut donc faire basculer cette solution. La [rectification d'ellipse, la seconde photo et les positions fondées sur l'encre](resultats/05-photo/diagnostics.csv) conservent la possibilité d'ajuster 17 positions quand on recalcule l'axe et continuent à échouer au point marqué. Le transfert du relevé sur l'autre prise de vue réutilise la segmentation. Il ne constitue pas une annotation indépendante.

## Essayer de prédire un quart qu'on ne voit pas

Le [premier essai](resultats/02-yale/degrees-00/geometry.json) donnait 21/68. Deux limites des secteurs d'apprentissage utilisaient les voisins déjà cachés. Nous avons conservé ce calcul, [corrigé la fuite](BORDS.md), puis vérifié que remplacer arbitrairement les coordonnées cachées ne change plus l'entrée du calcul. La règle corrigée donne **7, 10, 7 puis 2 sur 17**, soit 26/68, dont 22/60 hors extrémités. Sur 100 cas construits avec une vraie graduation, 99 donnent 68/68 et un 67/68. [Lectures cachées](resultats/04-masque/holdout.json).

Le test de [graduations uniformes](resultats/03-regulier/regular.csv) à 68 cases échoue dans toute la zone, même avec le degré de tolérance. À 72, nous avons permis un rang double inconnu par quart et n'avons pas exigé le bon pointage de ce rang. Les 17 choix échouent sans marge et à 0,5°. À 1° les rangs doubles 12, 13 ou 14 deviennent compatibles sous cette convention permissive.

## Un ajustement parfait peut se produire sans instrument

- Sur la [volvelle de Lambeth MS 454, f. 26r](https://monumentoffame.org/2023/04/14/reconstructing-a-medieval-volvelle/), le test des renvois donne 48/48 heures et 82/94 demi-heures visibles. Sur 100 exemples positifs construits et 100 contradictoires, le test de compatibilité les sépare tous. [Étalonnage](CADRAN.md).
- Après le résultat, on a [redistribué les blancs](ESPACES.md) en conservant les 68 largeurs mesurées, leur ordre et la fermeture. Avec la même permutation des blancs intérieurs pour les quatre quarts, 93/250 dessins laissent trouver un axe donnant 17/17. Avec une permutation différente par quart, 62/250. En redistribuant les 67 blancs à la suite, 66/250. [Comptages](resultats/06-espaces/status.json). Ces simulations construisent des contre-exemples. Elles ne mesurent pas la probabilité historique d'une intention.

Nous écartons le réglage exact au point de la fleur sous ces conventions, ainsi que la grille régulière de 68 dans la zone fixée. Une aide visuelle approximative, des gestes à angle variable, une autre roue ou une table restent possibles. La fonction du dessin et la valeur des signes restent inconnues.

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
