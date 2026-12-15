# 120 · L’ordre des signes trahit-il un tri par le scribe ?

**14–15 décembre 2026. Aucun déchiffrement.** L’ordre à l’intérieur des groupes est très contraint. Un mécanisme précis ne suffit pourtant pas à l’expliquer. Supposons qu’un scribe note toujours les exemplaires d’une même lettre ensemble en parcourant un alphabet, comme sur une liste ou en faisant un seul tour de cercle. Même en lui laissant changer l’ordre pour chaque mot, il faut concéder des exceptions nombreuses ou confondre une part considérable de l’écriture.

[Photos et variantes](PHOTOS.md) · [Question et décisions initiales](PROTOCOLE.md) · [Méthode et reproduction](METHODS.md) · [Sources et crédits](SOURCES.md)

## Une preuve sur le parchemin

Sur [f14r.3](https://collections.library.yale.edu/iiif/2/1006100/1110,618,409,91/full/0/default.jpg), regarder juste avant la plante. Un rond et une boucle sur une oblique, puis à nouveau le rond et la boucle. On lit `olol` en EVA, `OEOE` chez Currier. Le couple revient sur [f17v.3](https://collections.library.yale.edu/iiif/2/1006107/1670,795,400,130/full/0/default.jpg) et [f23r.8](https://collections.library.yale.edu/iiif/2/1006118/940,891,436,115/full/0/default.jpg). Les quatre transcriptions s’accordent sur cette alternance à ces trois endroits.

Si O et E ont deux valeurs différentes qui doivent être groupées, une liste peut écrire `OOEE` ou `EEOO`. Sur un cercle on peut aussi couper au milieu de l’une des deux paires, donnant `OEEO` ou `EOOE`. **Aucune coupure ne donne `OEOE`.** Changer le sens de lecture n’aide pas. Les [quatre clés compatibles avec une citation de 2018](../2026-12-14-cle-hebraique/resultats/03-ligne/keys.csv) attribuent toutes deux valeurs différentes à ces signes, yod et shin. La ligne même de l’exemple contient `APAM`. Si les trois signes y sont distincts, comme le demandent les quatre clés, les deux A restent séparés par P dans un sens et M dans l’autre. [La photographie et les lectures concurrentes](PHOTOS.md) montrent pourquoi cette objection dépend de la transcription.

Ce résultat vaut si le scribe range les exemplaires d’une lettre ensemble. **Il ne vaut pas pour une anagramme quelconque.** [Hauer et Kondrak](https://aclanthology.org/Q16-1006.pdf#page=9) signalent en moyenne 0,996 paire mal ordonnée par groupe avec leur ordre approché. Leur hypothèse de réarrangement est plus large que le modèle étudié ici. Je ne dispose pas du fichier exact de leurs 43 pages. L’essai porte sur la [version publique CD 2a](https://www.voynich.nu/data/CD2a-n.txt) en traitant séparément les ensembles A et B. Je ne reproduis pas leur score.

## Combien de lettres distinctes peut-on réellement ranger ?

Accordons gratuitement des signes muets, plusieurs symboles pour une lettre, et même des mots entièrement effacés. Un seul symbole par valeur distincte suffit pour obtenir une sous-suite qui respecte encore le rangement. Une recherche sur tous les ensembles possibles de représentants donne un plafond. Dans les six cas suivants, on connaît également [un ordre qui atteint le plafond](resultats/05-verification/orders.csv) en effaçant les autres signes.

| CD, groupes de texte P0 lisibles | Liste fixe | Cercle à sens fixe | Cercle à sens variable |
|---|---:|---:|---:|
| A, 6 919 groupes, 34 signes différents | 20 | 24 | 27 |
| B, 8 801 groupes, 35 signes différents | 22 | 24 | 27 |

Ce tableau donne des nombres de **rangs distincts**. La coïncidence avec des tailles d’alphabet est trompeuse. L’ordre témoin à 22 rangs en B ne garde que **4 257 caractères sur 38 671**, soit 11,0 %. D’autres solutions de même taille pourraient en garder davantage. À l’opposé, si aucun signe ne peut être muet et qu’aucun groupe n’est excepté, les seules alternances à deux signes obligent une seule valeur à occuper au moins **88,3 % en A et 96,5 % en B**, même sur le cercle. [Détail des signes forcés à l’égalité](resultats/03-bornes/CD-components.csv).

Dans les deux cas à sens fixe, les triplets pris isolément donnaient d’abord une limite de 25. Une [vérification supplémentaire](resultats/05-verification/triples.csv) a réduit ce plafond à 24. En A, si l’on coupe le cercle au signe 2, [f3r.19](https://collections.library.yale.edu/iiif/2/1006080/1385,2345,660,150/full/0/default.jpg) exige M avant 4, [f19v.8](https://collections.library.yale.edu/iiif/2/1006111/1264,968,622,155/full/0/default.jpg) exige 4 avant F, [f16r.1](https://collections.library.yale.edu/iiif/2/1006104/770,415,517,166/full/0/default.jpg) exige F avant M. Le cycle est impossible si les quatre rangs sont distincts. En B, le cycle correspondant dépend de deux lectures particulièrement fragiles. Le maximum exact est une propriété de l’édition retenue.

## Et si le scribe changeait l’ordre en cours de route ?

L’[étalonnage](ETALON.md) sur 38 passages hébreux de 1 500 mots montre une fréquence maximale de 13,36 % pour une même lettre. Pour tester à quel coût on peut éviter la concentration, j’ai accordé jusqu’à **20 % du texte lu par lettre**. C’est un repère explicite, il n’a rien d’universel. Le scribe peut choisir n’importe quel nombre de valeurs, réutiliser plusieurs signes pour une même valeur et supprimer des signes, pourvu qu’il le fasse de façon constante dans chaque série. Le budget de signes muets compte toutes leurs occurrences **avant** retrait des groupes exceptionnels.

Les [premières bornes locales](resultats/03-bornes/weights.csv) devenaient peu informatives avec 1 % de groupes incertains. J’ai donc ajouté une [épreuve annoncée après ce constat](SUIVI.md). Les occurrences d’une même lettre doivent former un seul bloc circulaire par mot. L'ordre des blocs peut changer **à chaque mot**, ce qui est encore plus favorable que les trois modèles initiaux. Une première énumération laisse chaque lettre choisir ses retraits. La [contre-vérification](VERIFICATION.md) retire d’abord les mots obligatoirement incompatibles pour toutes les lettres ensemble, puis autorise encore des retraits supplémentaires optimistes par lettre.

| Part des caractères que l’on peut rendre muets | Au moins ces groupes à écarter en A | Au moins ces groupes à écarter en B |
|---|---:|---:|
| 0 % | 908 / 6 919 (13,12 %) | 751 / 8 801 (8,53 %) |
| 5 % | 769 (11,11 %) | 646 (7,34 %) |
| 10 % | 621 (8,98 %) | 506 (5,75 %) |
| 20 % | **244 (3,53 %)** | **334 (3,80 %)** |

[Résultats recalculés en partant du fichier CD](resultats/05-verification/audit.csv). Le premier calcul donnait respectivement 241 et 334 à la dernière ligne. En A, son exemple à 241 laissait encore 4 128 occurrences pour la classe ARM sur au plus 19 549 après ces retraits. Le second calcul tient compte de cette difficulté. **On ne sait pas si ces nombres de retraits suffiraient.** Ce sont des minimums nécessaires. Ils ne mesurent ni les erreurs des transcripteurs ni les fautes des scribes.

Les deux méthodes exploitent les douze signes les plus fréquents, en conservant les autres au dénominateur sans rien exiger de leur ordre. La [première énumération](resultats/04-communs/joint.csv) donne également, avec 20 % de signes muets, les limites ci-dessous. Les transcriptions, ensembles et mains se recouvrent. Il ne s’agit pas de répétitions indépendantes.

| Découpage, séries complètes | A | B |
|---|---:|---:|
| ZL, signes composés | 291 / 9 276 | 421 / 18 936 |
| IT, signes composés | 337 / 10 988 | 467 / 22 098 |
| GC, caractères de l’édition | 290 / 9 884 | 414 / 20 266 |
| ZL, caractères EVA | 615 / 9 276 | 604 / 18 936 |
| IT, caractères EVA | 709 / 10 988 | 742 / 22 098 |

Le seuil de **1 %** de groupes à retirer est dépassé dans les 39 ensembles analysés, y compris les versions restreintes aux lignes CD et les séries par main ayant au moins mille groupes. Les exemples contradictoires n'ont pas à être les mêmes dans les différentes éditions. L’[inventaire](resultats/02-corpus/inventory.csv) détaille les absences et les écarts.

## Portée

La méthode de départ a laissé les 22 valeurs réelles possibles dans les 228 contrôles à clé cachée. La recherche additionnelle et sa seconde implémentation ont également passé leurs [contrôles](resultats/05-verification/tested.json). Ce sont des validations de l’inégalité et de sa capacité à détecter des impossibilités. On ne sait pas retrouver par ce moyen les noms des lettres, leur langue ou le sens d’un seul mot.

J’écarte donc ce **rangement en un tour** avec clé stable, unités spécifiées, au plus 20 % de signes muets, au plus 20 % pour une même lettre et au plus 1 % de groupes exceptionnels. Une clé qui change, un signe qui a plusieurs lectures, un même son écrit en plusieurs endroits d’une table, une coupure perdue entre deux groupes ou une suite à plusieurs tours peuvent lever l’obstacle. Ces résultats n’écartent ni une langue ni toutes les transpositions.
