# 114 · Une étoile, deux numéros

**Le 7 juin 1415, compter les personnages conduit à `okam`. Compter les légendes conduit à `otalshy`.** La seconde convention retrouve les trois dessins proposés par [END](https://end.rito.one/solved/sky.html). Elle suggère une question vérifiable sur leurs inscriptions. La suite `ta`, commune à ces trois légendes, échoue au contrôle suivant sur deux autres signes.

[Protocole avant le calcul](PROTOCOLE.md) · [Étalonnage](CALIBRATION.md) · [Méthode et reproduction](METHODS.md) · [Détails de Yale vérifiés](details.tsv) · [Résultats](resultats/03-epreuve/summary.csv)

## Quel dessin pour la seule éclipse totale à Prague ?

La [photographie des deux étoiles](https://collections.library.yale.edu/iiif/2/1006203/4860,750,1030,805/full/0/default.jpg) permet de voir les deux candidats ensemble. Au-dessus des jumeaux, une main rejoint une étoile dessinée à la plume avec un point au milieu, vers (531,284) dans le détail. Plus bas à droite, une petite étoile ocre pleine sans contour sombre net se trouve vers (715,495). Le bras voisin est très pâle.

Le Soleil avance de 23,813° à 23,892° dans les Gémeaux entre le début et la fin de la phase partielle locale. Il est à 23,851° au maximum local recalculé, à 23,853° à l’heure de l’inventaire et à 23,897° au maximum mondial du catalogue de la NASA. Les trois valeurs restent **dans la 24e case**, qui va de 23° inclus à 24° exclu.

Une [figure au voisinage du pli](https://collections.library.yale.edu/iiif/2/1006203/4180,852,735,992/full/0/default.jpg) n’a pas de légende distincte lisible. [La transcription le signale explicitement](../../voynich_20261028/data/ZL3b-n.txt#L3675-L3685). Elle figure au rang 19 de la liste, entre `orary` et `okyd`. La différence s'accumule une seule fois.

| Inscription ZL et IT | Locus | Personnage | Légende | Étoile |
|---|---|---:|---:|---|
| `okam` | f72r2.25 | **24** | 23 | Au trait fin |
| `otalshy` | f72r2.26 | 25 | **24** | Ocre pleine |

Il serait trop fort de conclure à une erreur intentionnelle ou à un événement encodé. Un décalage inférieur à un cinquième de degré suffirait au scribe pour passer une limite. La donnée précise est la différence entre les deux règles dans la convention moderne retenue.

## Les trois exemples sont-ils homogènes ?

| Date julienne | Magnitude locale publiée | Rang calculé | Lecture des détails |
|---|---:|---|---|
| 19 octobre 1408 | 0,477 | Scorpion 5 | [f73r.6](https://collections.library.yale.edu/iiif/2/1006206/240,650,1190,1265/full/0/default.jpg), une tache sombre touche le bas de l'étoile au-dessus de `otaly`. |
| 7 juin 1415 | 1,013 | Gémeaux 24 | [f72r2.25 ou .26](https://collections.library.yale.edu/iiif/2/1006203/4860,750,1030,805/full/0/default.jpg), selon ce que l'on compte. |
| 26 juin 1424 | 0,955 | Cancer 14 | [f72r3.16](https://collections.library.yale.edu/iiif/2/1006203/6550,480,880,595/full/0/default.jpg), sous `ytairal` la limite circulaire coupe le corps à hauteur des hanches. |

Les calculs retrouvent les 83 éclipses au moins en partie visibles à Prague de 1301 à 1500. Dans la période 1395–1445 de la comparaison, l’éclipse de 1408 arrive **dixième sur dix-neuf** par magnitude locale. Celle du 17 juin 1433 est deuxième avec 0,989. Les trois images remarquées n’épuisent donc pas les événements les plus importants. Tache, pigment et découpe du corps sont trois critères différents. L'inventaire ne donne pas de règle commune permettant de décider à l’avance quel détail visuel serait retenu pour l’événement suivant.

[Les 19 événements, y compris les deux signes non représentés](resultats/03-epreuve/positions.csv) · [Les deux règles de rang pour chaque événement](resultats/03-epreuve/readings.csv)

## Une prédiction réfutable sur les mots

Le groupe `ta` dans `otaly`, `otalshy` et `ytairal` est notre observation exploratoire. Elle a été choisie sur les trois exemples. Si elle marquait systématiquement les fortes éclipses locales, on devrait la retrouver aux cinq autres dates atteignant la magnitude 0,8 indiquée par la table des grandes éclipses. Les deux façons de compter donnent ici les mêmes cinq emplacements. Les degrés restent identiques pendant toute la phase partielle locale dans chaque cas.

| Date | Locus | ZL | IT | Décision |
|---|---|---|---|---|
| 29 octobre 1399 | f73r.16 | `oked[a:o]l` | `okedal` | Abstention sur une variante |
| 16 juin 1406 | [f72r3.4](https://collections.library.yale.edu/iiif/2/1006203/6800,215,900,550/full/0/default.jpg) | `oraiinam` | `or.aiin.am` | **Aucun `ta`** dans les deux découpages |
| 15 avril 1409 | [f71v.5](https://collections.library.yale.edu/iiif/2/1006203/1100,310,1195,910/full/0/default.jpg) | `otchody` | `otchody` | **Aucun `ta`** dans les deux éditions |
| 12 février 1431 | f70v2.4 | `otar?` | `otar` | `ta` apparent dans les deux, abstention car ZL est incomplet |
| 17 juin 1433 | f72r3.6 | `oto@192;aiin` | `otosaiin` | Abstention sur un caractère spécial |

Au sommet de la couronne du Cancer, l'inscription traverse la zone entre deux personnes sous l’étoile à cœur jaune, vers (356,286) dans le détail. Pour le Taureau, elle se lit en diagonale à droite de la personne coiffée de vert et vêtue de rouge dans le récipient, vers (941,649). Ces contrôles concernent les deux inscriptions et le rang. L’orthographe EVA dépend des transcriptions. L’ambiguïté des blancs du Cancer ne peut créer un `t` dans les deux lectures.

Les [marques artificielles](resultats/02-indices/control.csv) ont été retrouvées aux cinq rangs et les deux retraits simulés détectés. L’épreuve des photos donne **deux contre-exemples et trois abstentions**. Il serait trompeur de compter cinq échecs. Les deux contre-exemples suffisent pour rejeter `ta` comme marque constante dans ce modèle. La présence éventuelle d'une éclipse particulière, le lieu de rédaction, la fonction des personnages et le sens des mots restent indéterminés.

[Données des trois lectures par locus](../2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv) · [Catalogue NASA du XVe siècle, Fred Espenak et Jean Meeus](https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html) · [Source des rangs](https://end.rito.one/solved/data/all_299_figures.json) · [Visibilité locale publiée](https://end.rito.one/solved/data/prague_view.json)
