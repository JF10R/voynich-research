# 119 · Une barre d’encre permet-elle de choisir entre deux lettres ?

**14 décembre 2026.** On peut reconnaître un trait plus appuyé entre deux petits arcs du manuscrit. L’utiliser pour retrouver deux lectures proposées échoue dès qu'on change de pages. **Je ne retiens ni cette clé de lecture, ni la clé inversée.**

[Question et seuils](PROTOCOLE.md) · [Mesure](MESURE.md) · [Étalonnage](ETALON.md) · [Méthode et reproduction](METHODS.md) · [Sources et crédits](CREDITS.md)

## Trois endroits où regarder le même couple de mots

Dans les trois détails, repérer les deux groupes voisins transcrits `chol.chody` en EVA et `1oe.1o89` dans GC. Ils commencent par un petit signe en forme de banc. Regarder la traverse horizontale au milieu de chaque banc, avant le rond. Le premier porterait **m**, le second **n**, si les valeurs attribuées à ces deux groupes sur f2v.3 étaient constantes. On attend donc une seconde barre plus forte.

| Détail Yale et positions ZL | Première barre | Seconde barre | Jugements sur le centre |
|---|---:|---:|---|
| [f2v.3](https://collections.library.yale.edu/iiif/2/1006079/665,793,1596,140/full/0/default.jpg) · [4 et 5](../../voynich_20261028/data/ZL3b-n.txt#L113) | 2,41 | 4,47 | trois pour la seconde |
| [f47v.10](https://collections.library.yale.edu/iiif/2/1006167/1855,2627,471,119/full/0/default.jpg) · [5 et 6](../../voynich_20261028/data/ZL3b-n.txt#L2047) | 3,22 | 2,29 | trois pour la première |
| [f49r.15](https://collections.library.yale.edu/iiif/2/1006170/635,2437,449,127/full/0/default.jpg) · [2 et 3](../../voynich_20261028/data/ZL3b-n.txt#L2115) | 4,25 | 4,55 | trois pour la seconde |

Les nombres sont des épaisseurs apparentes en pixels de densité normalisée. Exemple choisi **après mesure** pour montrer le problème. À la relecture des scans, le deuxième banc de f47v.10 est particulièrement pâle. Sur f49r.15 la différence se voit surtout à gauche de la traverse. Déplacer la fenêtre de trois pixels à droite suffit à inverser la petite différence de cette page. L’inversion entre f2v.3 et f47v.10 résiste aux deux déplacements. Les deux nouveaux feuillets ont la même attribution de main et de variété linguistique, dans deux cahiers différents. La répétition est aussi lisible dans [IT, f47v.10](../../voynich_20261028/data/IT2a-n.txt#L1256) et [f49r.15](../../voynich_20261028/data/IT2a-n.txt#L1298), malgré des séparations différentes ailleurs dans la ligne. [Données de placement](resultats/01-signes/sites.csv) · [Valeurs individuelles](resultats/03-pages/pixels.csv) · [Comparaisons 8, 89 et 91](resultats/03-pages/pairs.csv).

## Ce qui était prédit

[Rainer Hannig, pp. 17–18](https://sf8d8ce4c78159e23.jimcontent.com/download/version/1702590245/module/15835537224/name/Voynich_Hebr%C3%A4isch_von_Rainer%20Hannig_7_6_20.pdf#page=19) envisage prudemment une barre plus forte pour n. Il présente quatre exemples. Je n’ai pas identifié de façon certaine l’origine physique de chacun de ses recadrages. J’ai relevé les [valeurs écrites dans son texte](attestations.csv) et confronté les barres dans les lignes qui comportent les deux valeurs. J’ai ensuite testé une proposition **plus forte que celle de l’auteur**, où sept formes récurrentes gardent leur lecture dans d’autres herbiers. Hannig envisage lui-même deux lectures de `1oe` à la [p. 55](https://sf8d8ce4c78159e23.jimcontent.com/download/version/1702590245/module/15835537224/name/Voynich_Hebr%C3%A4isch_von_Rainer%20Hannig_7_6_20.pdf#page=56). La troisième fonction qu’il propose pour le signe, le redoublement, ne donne aucune prédiction sur la force.

## Résultat du test prévu

Sur les contrôles, la mesure a correctement ordonné **200 séries sur 200** de quatre épaisseurs connues, y compris une absence. Trois instances d’IA ont jugé des paires anonymes de signes réels sans voir les mots. Le calcul suit leur majorité sur 39 des 49 décisions, en contredit 5 et donne 5 égalités. Avec un demi-point par égalité, l’accord atteint **84,7 %**. Ces jugements peuvent partager un biais. Ils aident à contrôler la visibilité d’une différence et ne certifient aucune lettre.

| Ensemble | Plus forte côté n | Égales | Plus forte côté m | Score n | Majorité visuelle n / m / indécise |
|---|---:|---:|---:|---:|---:|
| Six lignes des exemples publiés | 9 | 0 | 4 | 69,2 % | 7 / 2 / 4 |
| Même série sans les cadres ajoutés | 7 | 0 | 4 | 63,6 % | 5 / 2 / 4 |
| Autres herbiers, 22 faces | 7 | 2 | 17 | 30,8 % | 5 / 17 / 4 |
| Dont les paires d’une même ligne | 3 | 1 | 4 | 43,8 % | 3 / 3 / 2 |

Dans les exemples d’origine, 28 sites sont retenus et 18 participent aux 13 comparaisons, sur f1r et f2v. Aucun couple sur f3v. **Les comparaisons partagent des lettres.** Un seul `chy` sur [f2v.6](https://collections.library.yale.edu/iiif/2/1006079/697,2263,928,154/full/0/default.jpg) intervient dans trois des quatre inversions du calcul. La seule comparaison décidée à l’œil sur cette ligne donne l’autre sens. Sur f1r.17 et f1r.22, la majorité visuelle donne m et le calcul donne n. À poids égal par ligne, le calcul atteint 79,2 %. J’en conclus qu’une différence locale dans les exemples choisis est plausible. On ne dispose pas d’une inversion incontestable dans les seuls exemples de l’auteur.

Dans les autres herbiers, le calcul **et** les jugements visuels vont globalement en sens opposé à l’attente. Seulement 2 des 12 bifeuillets dépassent la moitié des points pour n. Avec la fenêtre déplacée à gauche ou à droite, le score d’ensemble reste entre 28,8 et 32,7 %. Il reste inférieur à la moitié pour chacune des trois formes proposées pour n, avec deux paires seulement pour `chom`. Le contrôle entre deux formes supposées m donne 29 victoires de `chor`, 3 égalités et 26 de `chol`, soit 52,6 % dans le sens le plus favorable. L'écart du transfert à ce contrôle est de −21,8 points, loin des +15 exigés. Les parties latérales du signe donnent 46,2 % pour n dans le transfert.

[Tableau complet](resultats/03-pages/summary.csv) · [Lignes, formes, bifeuillets et pages](resultats/03-pages/strata.csv) · [Décision](resultats/03-pages/gate.json)

## Ce que cela élimine

Les deux séries devaient dépasser ou atteindre 75 % pour autoriser cette lecture régulière. Les effectifs minimaux étaient disponibles. **La combinaison d’une lecture fixe par groupe et d’une traverse régulièrement plus forte pour n ne permet pas de choisir ces lettres sur d’autres pages.** Le sens inverse n’a pas été prédit et échoue dans les exemples d’origine. Les huit paires de transfert sur la même ligne sont trop peu nombreuses pour décider d’un effet plus fin.

Les différences de tracé peuvent dépendre de la plume, du mot, du parchemin ou de la photographie. Il reste possible qu’un groupe ait plusieurs lectures, que le trait soit parfois pertinent, ou que les lettres proposées soient erronées. Rien ici ne départage ces possibilités. On ne peut déduire ni la langue du manuscrit ni la traduction de `chom` par « fleur » du contraste mesuré.
