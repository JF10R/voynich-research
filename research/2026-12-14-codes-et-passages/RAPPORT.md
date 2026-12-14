# 104 · Retrouver le passage avant d’en lire la suite

**Aucun passage validé.** Un chiffre peut avoir dix manières d’écrire une même lettre. S’il se lit sans hésitation, deux groupes écrits identiques doivent quand même donner la même lettre. Cette contrainte permet de chercher une source sans connaître la clé. Sur les transcriptions du Voynich, **87 essais** désignent un seul départ et prédisent assez de lettres pour être jugés. Les 87 se trompent sur la suite. Beaucoup d’essais se recouvrent ou se répètent. Le test manque encore de sensibilité sur les passages pauvres en répétitions.

## Une fausse piste que l’on peut vérifier

De f104v.16, quatrième groupe, à f104v.25, septième groupe, ZL donne 96 emplacements dans la convention qui joint les séparations incertaines. Quatre sont masqués. Dans la bibliothèque, deux segments respectent **toutes** les égalités nécessaires. Tous deux proviennent d’une liste de numéros en chiffres romains dans [le fichier 1279](resultats/01-references/register.csv), aux décalages 286 et 506. Les 96 places n’imposent que deux prédictions au-delà des 64 premières. La règle exigeait un seul départ et six prédictions. Cette rencontre a été relevée après coup, dans la [contre-vérification de tous les rapprochements](resultats/06-relecture/all.csv).

| Observation à prolonger | Valeur imposée | Lettre normalisée rencontrée dans les deux cas |
|---|---|---|
| `aiin`, vu à [f104v.16](../../voynich_20261028/data/ZL3b-n.txt#L6948), revient deux places après le bloc à f104v.25, rang 9 | `x` | `u` |
| `qotchdy`, vu à f104v.17, revient cinq places avant le bloc à f104v.15, rang 10 | `i` | `x` |

Le rapprochement ne survit donc pas à une courte extension. [Les quatre contradictions et les coordonnées](resultats/06-relecture/beyond.csv) · [Journal de la recherche](resultats/04-manuscrit/predictions.csv)

## Une lettre par groupe

Le détecteur reçoit les égalités entre positions anonymisées dans les 64 premiers groupes d’une fenêtre de 96. On autorise toutes les équivalences supplémentaires dans le texte de référence. Il faut au moins huit répétitions concernant quatre graphies. On compare ces contraintes à **94 764 094 départs** dans les 2 571 documents assez longs pour 96 lettres. On ne choisit un départ que s’il est unique. Il faut prédire au moins six positions dans les 32 suivantes, issues d’au moins trois graphies. Chaque nouvelle égalité de la suite doit aussi tenir. La règle doit donner le même résultat sur l’autre transcription.

[La bibliothèque](resultats/01-references/register.csv) comprend 2 691 documents normalisés, dont des chapitres et des notices isolés. Ils ne correspondent pas à 2 691 auteurs ou sources indépendantes. On y trouve notamment des textes latins, des témoins italiens, des traductions bibliques, des recettes et des notices botaniques. Des œuvres plus tardives, des titres et des numéros peuvent également correspondre par accident. [Provenance des ajouts](resultats/01-references/added.json) · [Périmètre numérique](resultats/01-references/index.json)

| Édition, séparations incertaines | Fenêtres dans les deux sens | Début admissible | Aucun départ | Plusieurs | Suite trop peu contrainte après départ unique | Suite erronée | Succès |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL, séparer | 2 164 | 1 458 | 1 393 | 29 | 12 | 24 | 0 |
| ZL, joindre | 1 892 | 1 109 | 1 056 | 29 | 9 | 15 | 0 |
| IT, séparer | 2 092 | 1 388 | 1 321 | 31 | 12 | 24 | 0 |
| IT, joindre | 2 092 | 1 388 | 1 321 | 31 | 12 | 24 | 0 |

Les deux lignes IT sont identiques. Les deux sens et les passages qui se chevauchent réutilisent aussi les mêmes traits. Les 87 résultats erronés correspondent à 124 lettres justes sur 733 en comptant ces recouvrements. Par exemple, le départ 26 784 du document latin médiéval 49 est seul à satisfaire le début d’un essai à rebours sur f39r. Il obtient une lettre sur six dans la suite. Le [témoin sans message de Timm et Schinner](resultats/03-timm/summary.csv) propose cinq départs uniques évaluables, tous erronés. [Décomptes par sens](resultats/04-manuscrit/summary.csv) · [Comparaison des prédictions une à une](resultats/06-relecture/predicted.csv)

### Pourquoi ce zéro ne suffit pas

Le moteur retrouve la position unique et la suite exacte dans **37 cas sur 40** en chiffrant de nouveaux extraits connus, plusieurs graphies par lettre. Les trois autres admettent plusieurs départs. Aucune des 80 perturbations n’est déclarée correcte. Mais ces témoins apportent entre 21 et 32 égalités de départ. Les 87 essais jugés du Voynich en apportent seulement 8 à 13. [Calibration initiale](resultats/02-tests/calibration.json)

Après observation de cet écart, j’ai reconstruit une série de témoins présentant les mêmes nombres de répétitions, de masques et d’occurrences par forme dans chaque partie que les fenêtres ZL séparées. L’ordre des positions y est différent. Le détecteur retrouve **1 087 des 1 229** extraits qui fournissent assez de prédictions, soit 88,4 %. Les 142 restants sont ambigus. Sur les seuls 24 profils des rapprochements évalués, il en retrouve 17. Il ne valide aucun des 1 229 échanges de deux positions dans la suite. [Plan du contrôle tardif](PUISSANCE.md) · [Résultats](resultats/09-appariement/summary.json)

Le seuil de 90 % est manqué dans ce contrôle plus réaliste. Je retire donc toute prétention à écarter généralement une lettre par groupe. Les égalités contradictoires observées restent vérifiables pour chaque départ précis. Un passage hors de la bibliothèque, un décalage de lecture, des coupures différentes ou des départs non échantillonnés restent possibles.

## Un mot par groupe

Le même test d’identification sur des mots a échoué **dès les témoins**. Le programme réussit 28 fois sur 40, hésite onze fois et, dans un cas, deux découpages compatibles au début ne donnent pas les mêmes prédictions ensuite. Le bon départ était toujours présent. L’exigence était de 36 succès et aucun leurre accepté. La recherche de tels passages dans le Voynich n’a donc pas été lancée. [Décisions et cas individuels](resultats/02-tests/calibration.csv)

Une autre épreuve, fixée séparément, pose une question globale. Supposons que toute la prose P0 de la classe A ou de la classe B recopie **un passage continu d’une seule référence** avec une valeur stable par groupe dans cette classe. Les deux classes peuvent avoir des clés et des références différentes. On peut permettre autant de variantes que nécessaire pour écrire un mot.

- En A, 51 paires de groupes identiques parmi 4 051 voisinages admissibles imposent au moins 51 répétitions de mots. Le nombre total de positions est majoré par 11 394 dans les conventions de ce calcul. Sur les 397 documents qui possèdent un découpage au moins aussi long, seuls deux gardent une fenêtre de cette longueur avec assez de répétitions.
- En B, 107 paires identiques parmi 9 930 voisinages avec une borne haute de 22 686 positions. Un document sur 103 conserve une fenêtre assez riche. [Loci et graphies](resultats/05-frontiere/repeats.csv) · [Mesure par famille](resultats/05-frontiere/summary.csv)
- Une [condition ajoutée après ce premier compte](AUDIT_SUPPLEMENTAIRE.md) écarte aussi ces fenêtres. Si un groupe apparaît au moins neuf fois, sa lecture doit revenir au moins neuf fois. En A, il faut au moins 49 paires identiques dont le mot atteint cette fréquence. Dans la source 35, [*I promessi sposi*](https://www.gutenberg.org/ebooks/45334), les deux découpages atteignent au mieux 39 et 47. Dans la source 445, `augustine/iulianus1.txt`, il faut 20 répétitions de mots comptant au moins 155 occurrences. Le maximum est zéro. Pour B, les deux découpages de la source 35 échouent aux fréquences minimales de quatre et six. [Certificats par source et par découpage](resultats/07-frequence/witness.csv)

Le [complément sur les textes courts](SHORT.md) contrôle tous les découpages qui n’atteignent pas la borne haute. En additionnant les dispositions longues et courtes, aucun des 3 975 flux issus des 2 691 documents ne satisfait ces conditions nécessaires avec tous les accords locaux retenus. C’est une exclusion **conditionnelle à la transcription et à la fidélité de la copie**. Aucun autre livre, traduction, florilège ou usage général du latin n’est exclu.

Le résultat se fragilise si l’on exige que les deux éditions s’accordent sur **tous les groupes après retrait des balises**. Il reste 16 répétitions obligatoires en A et 41 en B. Avec cette seule information, sept sources longues restent possibles en A, trois en B. En comptant aussi les formes courtes, **12 documents en A et 4 en B** restent ouverts. Une borne insuffisante ne prouve aucun alignement. Le [complément après examen](PARATEXTE.md) montre que ces derniers documents échouent tous si chaque ligne conservée est une suite de mots consécutifs sans réutilisation de positions. Il donne une vérification courte qui n’exige ni l’ordre des lignes ni une fenêtre de longueur imposée. En retirant ses quatre lignes centrales contestées par d’autres transcriptions, [les tests combinés](resultats/14-retrait/summary.json) éliminent encore toutes les dispositions. [Contrôle de fréquence](resultats/07-frequence/summary.json) · [Toutes les longueurs](resultats/08-courts/summary.json)

## Correction du carnet

L’[ancien test](../2026-12-16-repertoire/RAPPORT.md) affirmait que le rapport du nombre de répétitions à l’attente après brassage pouvait uniquement diminuer en autorisant plusieurs graphies par mot. Le [contre-exemple de l’étude 84](../2026-12-12-initiales-masquees/resultats/14-repetitions/proof-by-example.json) avait déjà identifié le problème. La correction est maintenant portée dans le rapport concerné. Ici, avec une même suite claire de six mots, on obtient les rapports 0, 1 et 3. Sur 5 832 petits cas vérifiés, le rapport monte 2 112 fois et baisse 2 508 fois. Les comptes des [47 extraits de référence](resultats/01-references/replication.csv) sont reproduits. C’est l’inférence tirée de leur quotient qui demandait correction. [Démonstration](AUDIT.md) · [Énumération](resultats/02-tests/ratio.json)

[Plan initial](PROTOCOLE.md) · [Conventions](CONVENTIONS.md) · [Méthode en anglais et reproduction](METHODS.md)
