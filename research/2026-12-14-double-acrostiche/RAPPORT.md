# 117 · Un message répété dans les deux marges ?

**Sur f76v, les lignes 2 et 4 commencent toutes les deux par `s` et finissent respectivement par `y` et `l`.** Cette paire, commune à ZL et IT, suffit à contredire une même lecture verticale avec deux alphabets fixes et bijectifs sur les lignes 1 à 36, lues des deux côtés de haut en bas. Dans un autre système, les deux signes de droite pourraient valoir la même lettre. Que reste-t-il si on accorde au scribe cette liberté partout ?

## Ce qui se passe quand on tolère plusieurs graphies

Pour pouvoir donner le même message à gauche et à droite, marquer les rangs où une même lettre est obligatoire. Deux lignes commençant par la même unité doivent porter la même lettre dans le message. Deux lignes finissant par la même unité aussi. Poursuivre de proche en proche. Sur les 36 premières lignes de f76v dans ZL, une seule lettre devient obligatoire à 31 emplacements. Une autre suffit aux rangs 1, 11, 16 et 25. Le rang 35 reste libre. Même en choisissant séparément tous les signes incertains, on arrive au maximum à **trois lettres différentes**. La [ligne du calcul](resultats/03-bords/richest.csv) donne chaque position et le plus petit rang de sa classe. Les deux alphabets peuvent différer entièrement.

Dans la [préface d’Aldhelm](https://theriddleages.bham.ac.uk/riddles/post/aldhelm-preface/), le message obtenu deux fois sur 36 lignes utilise **15 lettres différentes**. Dans tout le registre du Voynich exploré ici, le maximum est **cinq en ZL et trois en IT**. Le cas à cinq se trouve en lisant les deux colonnes en sens opposés, des étoiles de f112r.23 à f113r.48. Il suppose deux extrémités masquées à gauche et une à droite. On peut donc écarter un message ayant la diversité de celui d'Aldhelm dans le cadre défini. Une devise répétant trois lettres, par exemple, serait une autre question.

## Couverture du calcul

| Registre | Départs sur 36 lignes, ZL / IT | Lettres possibles au maximum, ZL / IT | Départs sur 23 lignes, ZL / IT | Initiales distinctes au maximum, ZL / IT |
|---|---:|---:|---:|---:|
| Lignes P0 seules | 352 / 340 | 3 / 3 | 872 / 853 | 13 / 12 |
| Lignes avec reprises rattachées | 382 / 370 | 4 / 3 | 960 / 941 | 15 / 15 |
| Lignes signalées par une grande étoile | 253 / 253 | 5 / 3 | 279 / 279 | 12 / 11 |
| Entrées entre ces étoiles | 253 / 253 | 3 / 2 | 279 / 279 | 12 / 11 |

Le tableau donne les départs avant changement de sens ou de découpage en signes. Les maxima autorisent les caractères séparés ou les signes regroupés. Les 9 824 comparaisons sur 36 rangs comptent les deux transcriptions, deux découpages et deux sens relatifs. **Aucune table bijective ne passe les 24 premières lignes.** Le nombre de prédictions ensuite évaluables est donc nul. On publie une paire de rangs contradictoires pour [chaque comparaison](resultats/03-bords/windows.csv). Le deuxième essai, inspiré de l'[hymne de Sedulius](https://www.thelatinlibrary.com/sedulius.solis.html), nécessite 23 unités toutes différentes d’un même côté. Aucune des [9 484 fenêtres](resultats/03-bords/alphabet.csv) ne les offre, ni à gauche ni à droite, même en comptant absolument tous les signes incertains comme nouveaux. Les fenêtres voisines se recouvrent. Les deux transcriptions portent sur le même document.

## Le contrôle a aussi fait une fausse identification

Sur la [préface réelle](resultats/01-etalon/edges.json), avec ou sans recodage bijectif sans bruit, neuf des douze dernières lettres peuvent être annoncées à partir des 24 premières. Les neuf sont justes. Sur 200 autres messages, l’emplacement étant caché dans un texte de 100 lignes, 181 ont une localisation unique correcte, 17 en ont plusieurs. Dans un cas le seul départ désigné est faux et dans un autre aucun départ n’est désigné. Dans le [cas erroné](CALIBRATION.md), décaler le début d’un rang permet davantage de prédictions. Aucun des 200 passages sans insertion ne passe. Prédire une partie d’une marge ne garantit donc ni l’endroit précis du début ni la lecture du message.

## Ce que le résultat laisse ouvert

Ce calcul dépend de la définition des lignes et des entrées, de la fidélité des transcriptions et de la stabilité du rapport entre signe et lettre sur chaque bord. Il ne teste ni les inscriptions brèves ni les mots entiers, ni des vers dont les limites tombent à l’intérieur des lignes. Les témoins latins utilisent les vers ou les strophes de l’édition et supposent donc leurs frontières connues. Les photos des 9 824 configurations n'ont pas été vérifiées une à une. Aucun cas positif ne demandait la validation supplémentaire prévue.

[Protocole](PROTOCOLE.md) · [Décisions](DECISIONS.md) · [Départ caché](CHERCHE.md) · [Méthode et reproduction](METHODS.md) · [Chiffres détaillés](resultats/03-bords/summary.csv) · [Registres complets](resultats/03-bords/register.csv)
