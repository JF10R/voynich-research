# 113 · Ce que les cinq étoiles manquantes prédisent vraiment

**14 décembre 2026.** Deux positions du zodiaque concordent remarquablement avec la Lune en 1408. Elles donnent aussi des prédictions vérifiables ailleurs dans le manuscrit. Sur les deux détails où il faudrait chercher les nouvelles lunes suivantes, **on voit une étoile**. Les cinq absences ne fournissent ni une même phase lunaire ni une date de rédaction.

[Protocole](PROTOCOLE.md) · [Règles de calcul](CALCUL.md) · [Photographies](PHOTOS.md) · [Témoins](TEMOINS.md) · [Contre-épreuves et `okeos`](CONTRECHAMP.md) · [Méthode et reproduction](METHODS.md)

## Refaire le calcul avant de le critiquer

Le [site END](https://end.rito.one/solved/sky.html) associe chaque personnage à un degré du parcours apparent du Soleil. L'ordre et les cinq absences sont repris de [son inventaire](https://end.rito.one/solved/figures.html), même dans les cas visuellement ambigus. La source signale déjà que trois cas sur cinq se laissent mal expliquer par la nouvelle lune. Notre question est de savoir si une règle simple peut survivre aux autres années, à l’incertitude des positions et au choix des deux meilleurs exemples.

La phase est l’angle entre la Lune et le Soleil en longitude, dans le sens de progression de la Lune. À 0° ou 360°, c’est la nouvelle lune. À 180°, la pleine lune. Le milieu du degré reproduit **les dix dates juliennes publiées et neuf des dix angles arrondis**. L’écart maximal est de 0,516° pour le Sagittaire en 1408, juste au-delà d’un demi-degré. [Chiffres détaillés](resultats/03-cinq/comparison.csv) · [Comparaison des trois conventions](resultats/03-cinq/conventions.csv)

| Position sans étoile selon la source | 1408 | 1427 | Écart entre les deux années |
|---|---:|---:|---:|
| Gémeaux 13 | 359,75° | 358,07° | 1,69° |
| Cancer 10 | 345,73° | 343,78° | 1,95° |
| Cancer 18 | 99,59° | 92,92° | 6,67° |
| Vierge 22 | 180,87° | 184,20° | 3,34° |
| Sagittaire 18 | 142,52° | 145,92° | 3,40° |

Le retour au bout de 19 ans est approximatif. Dans trois lignes sur cinq la différence dépasse les 2° annoncés. Le décalage ne suffit pas à lui seul à rejeter une table médiévale de précision limitée.

## L’obstacle du Cancer

Les deux figures du Cancer occupent les rangs 10 et 18. De 1301 à 1500, même si on choisit la fin du premier degré et le début du second pour les rapprocher, il reste **au minimum 80,25°** d’écart, à l’arrondi près. Pour qu’elles marquent toutes deux la même phase à 20° près, cet écart ne pourrait pas dépasser 40°. L’argument vaut aussi pour une phase commune inconnue.

Sur ces deux siècles, au milieu des degrés, **aucune année ne rapproche plus de deux des cinq figures de la nouvelle lune à 20° près**. Le même maximum tient au début et à la fin des degrés, ou en déplaçant une seule position d’un rang dans un sens ou dans l’autre. [Angles des 200 années](resultats/03-cinq/angles.csv) · [Maximum et bornes](resultats/03-cinq/five.json) · [Dix déplacements](resultats/03-cinq/shift.csv)

## Pourquoi les deux meilleures figures impressionnent

En fixant les Gémeaux à la nouvelle lune et la Vierge à la pleine lune, **1408 est la meilleure année des deux siècles**. La plus mauvaise des deux erreurs est de 0,8653°. Seules six années passent à 8° près, en 1389, 1408, 1427, 1446, 1465 et 1484. Elles sont espacées exactement de 19 ans.

Si cette correspondance déterminait une table, on devrait pouvoir retrouver les autres positions. Sur des [témoins tirés de phases connues](TEMOINS.md), la même procédure retrouve **568 des 591 rangs cachés à une place près**, tout en échouant souvent sur l’année exacte. Ici, elle vise le Cancer 11 et le Sagittaire 5 pour 1408 comme pour 1427. Aucun des deux n'est dépourvu d'étoile. Cancer 10 reste proche. Cancer 18 et Sagittaire 18 s’écartent respectivement de sept et treize places. Les deux absences dans un même signe ne sont pas deux essais indépendants. [Détails de Yale et variantes de lecture](CONTRECHAMP.md) · [Toutes les prédictions](resultats/03-cinq/predictions.csv)

## Combien d'autres placements feraient aussi bien ?

Chaque comparaison recommence toute la recherche de dates. La première colonne de résultats demande une année aussi précise que 1408. La seconde exige deux années distantes de 19 ans aussi précises que 1408 et 1427 prises ensemble. Les seuils sont donc différents, 0,8653° et 4,2014°.

| Choix autorisé avant de chercher les années | Une année | Deux années |
|---|---:|---:|
| Gémeaux puis Vierge, tous les degrés dans les deux signes | 3/900 | 27/900 |
| Gémeaux puis Vierge, mêmes couronnes que les figures choisies | 2/192 | 5/192 |
| N’importe quelle paire ordonnée de figures parmi les cinq, mêmes cinq couronnes | 22 033/405 504 (5,43 %) | 132 793/405 504 (32,75 %) |

Les dénominateurs comptent des placements distincts. Le troisième cas autorise la sélection du couple après avoir examiné les cinq figures et conserve ce couple d’une année à l’autre. Il inclut le choix inverse de phases sur la Vierge et les Gémeaux, qui fait mieux en 1336 et 1355 avec une erreur maximale de 2,882°. Le résultat dépend du choix autorisé. Ces fractions exactes sont conditionnelles au modèle de placements et ne donnent aucune probabilité que le manuscrit soit authentique ou qu’une intention soit réelle.

[Années et couples](resultats/03-cinq/pair_scan.csv) · [Dénombrements](resultats/03-cinq/selection.csv) · [Seconde implémentation en nombres entiers](resultats/04-controle/crosscheck.csv) · [Rangs concurrents dans les deux signes](resultats/04-controle/witnesses.csv)

**Ce qui reste.** Il pourrait s’agir d’autres conventions, de figures inachevées ou de marques dont l'usage dépend du contexte. Les données étudiées ne permettent pas de choisir. L’absence d’une stèle bilingue n'empêche pas de vérifier des prédictions intrinsèques. Ici, celles qui devaient fournir une contrainte de lecture échouent. Le rapprochement `okeos` sur les deux faces de f73 montre aussi la limite d'une légende isolée pour annoncer un détail visuel.

Moon Phases Table courtesy of Fred Espenak, www.Astropixels.com. [1301–1400](https://astropixels.com/ephemeris/phasescat/phases1301.html) · [1401–1500](https://astropixels.com/ephemeris/phasescat/phases1401.html) · [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) · [Yale, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046)
