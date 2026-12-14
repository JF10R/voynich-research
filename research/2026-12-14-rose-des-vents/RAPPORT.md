# 103 · Les douze rayons et les noms des vents

Sur [le panneau central f68v2](https://collections.library.yale.edu/iiif/2/1006197/3400,528,2300,2330/1350,/0/default.jpg), huit inscriptions rayonnent depuis une figure à huit pointes. Quatre autres inscriptions comportent chacune une étoile interposée. La disposition suggère de comparer les douze emplacements à une rose des vents. **Aucun des quatre couples n’a la structure exigée par la lecture testée.** Les écarts suffisent pour écarter une règle de composition régulière. Le sujet de l’image reste ouvert.

[![Panneau de Yale](https://collections.library.yale.edu/iiif/2/1006197/3400,528,2300,2330/580,/0/default.jpg)](https://collections.library.yale.edu/catalog/2002046?child_oid=1006197)

## Un scribe qui permet de prévoir des noms

Entre deux directions, on peut nommer deux vents par les deux mêmes éléments dans l’ordre inverse. C’est exactement le cas des quatre couples germaniques d’un [tableau conservé à Munich, Clm 18628, f. 105r](https://glossen.germ-ling.uni-bamberg.de/glossed_contents/12806). On prend les six inscriptions de trois quadrants et on fait chercher au programme tous les découpages qui permettraient de composer les deux inscriptions cachées du quatrième. Il ignore le sens et la longueur de chaque élément.

| Témoin | Paires qui permutent deux éléments | Paires reconstituées exactement sur quatre |
|---|---:|---:|
| [Carré de Munich](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00105698_00222/pct:6,7,64,62/1250,/0/default.jpg), composés germaniques | 4 | 4 |
| [Roue de Munich, Clm 15825, f. 1r](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00065180_00005/pct:22,30,39,30/full/0/default.jpg), composés germaniques | 3 | 0 |
| Carré de Munich, noms latins des mêmes vents | 0 | 0 |
| Voynich, même en choisissant librement entre les deux transcriptions pour chaque rayon | 0 | 0 |

Dans le carré, cacher le quatrième couple donne une seule réponse, `nordostan / ostannord`, correcte. Dans la roue, les six autres noms imposent `nordunostan / ostannordun`. La [lecture imprimée](https://archive.org/download/diealthochdeuts03stei/page/n623_w1350.jpg) donne `Nordastan / Ostannord`. Une petite variation suffit à mettre en défaut la prévision même sur un vrai diagramme de vents. Le latin est encore plus parlant. On sait ce que désigne le tableau, et le test échoue sur tous les couples. [Relevés](resultats/01-munich/names.csv) · [Prédictions](resultats/01-munich/held.csv)

## Ce qui manque dans le Voynich

Les positions portant une étoile séparent les couples. On ne les utilise pas comme traductions de directions connues. Une permutation d’éléments stables, même avec une même terminaison, doit conserver le nombre de chaque caractère. Entre .15 et .16, par exemple, on a `adairchdy.aiin` et `dchedal.daiin` dans les deux éditions. Il faut au moins quatre changements unitaires pour rétablir les seuls effectifs après effacement des espaces. Les nombres ci-dessous donnent aux deux transcriptions le bénéfice de chaque désaccord.

| Rayons de f68v2 | Inscriptions entières | Premier groupe | Dernier groupe |
|---|---:|---:|---:|
| .9 et .10 | 5 | 3 | 3 |
| .12 et .13 | 6 | 3 | 4 |
| .15 et .16 | 4 | 4 | 1 |
| .18 et .7 | 4 | 3 | 2 |

Au minimum **19 éditions de caractères EVA** pour les inscriptions entières. On n’additionne pas les colonnes. Un trait de plume pourrait changer plusieurs caractères de transcription. Aucune des six inscriptions laissées en place par un masquage ne forme avec les cinq autres une chaîne de trois couples satisfaisant le modèle, quel que soit le quadrant caché. Le lecteur s’abstient donc à chaque fois. [Texte brut et repères](resultats/02-yale/rays.csv) · [Toutes les comparaisons](resultats/02-yale/local.csv) · [Sorties avec masquage](resultats/02-yale/hidden.csv)

## Portée de l’épreuve

Les images ont été examinées pour leur disposition. Les graphies de Munich viennent de Steinmeyer et Sievers, *Die althochdeutschen Glossen*, III, 1895, [p. 608, MLXVII, b et d](https://archive.org/download/diealthochdeuts03stei/page/n623_w1350.jpg). Les deux témoins avaient été lus avant le contrôle interne. Les noms pâles de la [roue](https://glossen.germ-ling.uni-bamberg.de/glossed_contents/12771) n’ont pas été retranscrits à l’aveugle. Côté Voynich, ZL et IT diffèrent aux rayons .9, .13 et .18. Ce sont deux lectures des mêmes signes. Les alignements étaient fixés avant le calcul sur les transcriptions. Un contrôle ultérieur du latin sur l’image et la note 5 a rétabli `Affricus` et la distinction entre u et v. Les décisions restent inchangées.

Le calcul réussit les 100 séries artificielles sans suffixe et les 100 avec suffixe. Aucune des 100 séries formées de couples qui permutent localement sans partager les mêmes éléments entre quartiers ne passe les quatre prédictions. Des chaînes fabriquées au hasard avec la bonne règle suffisent donc aussi à réussir. Sur le carré, huit des 384 réarrangements qui conservent les paires donnent encore les quatre bonnes prédictions dans l’ordre direct. [Contrôles](resultats/01-munich/control.json) · [Essais artificiels](resultats/01-munich/trials.csv)

Rien ici ne tranche entre vents, étoiles ou autre chose. Le résultat concerne les mots composés avec quatre éléments stables et leurs positions. Un vocabulaire sans cette construction, des abréviations variables ou des rayons contenant des phrases échappent à la preuve.

[Plan de départ](PROTOCOLE.md) · [Méthode anglaise et reproduction](METHODS.md)
