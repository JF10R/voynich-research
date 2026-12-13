# Ce que l’on peut vérifier à l’œil et sur les transcriptions

[Résultats](RAPPORT.md) · [Méthode](METHODS.md) · [Bilan des trois études](BILAN_FINAL.md)

## Quatre inscriptions et deux découpages

Images de la [Beinecke Library, Yale, MS 408](https://collections.library.yale.edu/catalog/2002046), vue 1006196, f68r. Les quatre régions ont été ouvertes et examinées. Les deux éditions s’accordent ici. Les identifiants, la géométrie et les réserves sur le rattachement viennent de [l’inventaire des dessins](../2026-12-12-unites-de-lecture/images/etoiles/drawings.csv). Cette vérification a été faite en connaissant les hypothèses. Elle ne constitue ni une deuxième expertise paléographique ni l’identification d’un astre. Les images sont servies par Yale. Si une vignette n’apparaît pas, ouvrir le lien de la région.

### f68r1.13 · S30 · `octhey`

[![Détail de f68r1.13 avec inscription et étoile, Yale](https://collections.library.yale.edu/iiif/2/1006196/1440,880,496,304/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006196/1440,880,496,304/full/0/default.jpg)

Une étoile se trouve à gauche du groupe. Le rapprochement est net. [ZL, ligne 3075](../../voynich_20261028/data/ZL3b-n.txt#L3075) · [IT, ligne 1926](../../voynich_20261028/data/IT2a-n.txt#L1926) · [Région 1440,880,496,304](https://collections.library.yale.edu/iiif/2/1006196/1440,880,496,304/full/0/default.jpg)

### f68r1.19 · S81 · `otys`

[![Détail de f68r1.19 avec inscription et étoile, Yale](https://collections.library.yale.edu/iiif/2/1006196/288,1488,448,352/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006196/288,1488,448,352/full/0/default.jpg)

L’inscription se trouve entre deux étoiles. Le lien avec celle de gauche est probable, avec S23 à proximité. [ZL, ligne 3081](../../voynich_20261028/data/ZL3b-n.txt#L3081) · [IT, ligne 1932](../../voynich_20261028/data/IT2a-n.txt#L1932) · [Région 288,1488,448,352](https://collections.library.yale.edu/iiif/2/1006196/288,1488,448,352/full/0/default.jpg)

### f68r2.11 · S43 · `shdar`

[![Détail de f68r2.11 avec inscription et étoile, Yale](https://collections.library.yale.edu/iiif/2/1006196/2656,1328,416,320/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006196/2656,1328,416,320/full/0/default.jpg)

Le début du groupe est immédiatement à droite de la pointe d’une étoile. Le rapprochement est net. [ZL, ligne 3130](../../voynich_20261028/data/ZL3b-n.txt#L3130) · [IT, ligne 1962](../../voynich_20261028/data/IT2a-n.txt#L1962) · [Région 2656,1328,416,320](https://collections.library.yale.edu/iiif/2/1006196/2656,1328,416,320/full/0/default.jpg)

### f68r2.14 · S18 · `olcheesey`

[![Détail de f68r2.14 avec inscription et étoile, Yale](https://collections.library.yale.edu/iiif/2/1006196/3616,1232,608,368/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006196/3616,1232,608,368/full/0/default.jpg)

Le tracé oblique monte vers la droite, près de la pointe d’une étoile à centre annulaire. Le lien est probable, avec S77 à proximité. [ZL, ligne 3133](../../voynich_20261028/data/ZL3b-n.txt#L3133) · [IT, ligne 1965](../../voynich_20261028/data/IT2a-n.txt#L1965) · [Région 3616,1232,608,368](https://collections.library.yale.edu/iiif/2/1006196/3616,1232,608,368/full/0/default.jpg)

### Refuser un découpage, en conserver deux autres

Supposons les [neuf entrées de la clé proposée](../../voynich_phase40/RAPPORT.md) et une lecture de gauche à droite dans laquelle aucune entrée ne commence par une autre. Exiger aussi que chaque groupe graphique contienne exclusivement des entrées entières.

1. Dans `otys`, les trois premières unités sont déjà imposées. Seul `s` reste disponible pour terminer le groupe. Une entrée `sh` est donc exclue. Dans `shdar` la première unité doit être `s`. Cela ne donne pas le son ou le sens de `s`.
2. Voici deux tables partielles. Chacune découpe sans reste les 43 groupes concordants des 41 loci extérieurs aux exemples de départ. Elles conservent toutes les valeurs hypothétiques et emploient chacune 19 unités. Rechercher `stars-both-other` puis les lignes `plain` et `include,cth` dans le [tableau des extensions](manuscrit/extensions.csv).

| Table | Unités utilisées | Découpage de `octhey` |
|---|---|---|
| I | `a ch ck cp ct d e f h i k l n o p r s t y` | `o·ct·h·e·y` |
| II | `a ch ck cp cth d e f h i k l n o p r s t y` | `o·cth·e·y` |

Même le nombre de lettres de la sortie, cinq ou quatre, demeure indéterminé. Avec la seule table I, les dix unités nouvelles peuvent recevoir dix valeurs distinctes parmi les dix-sept lettres encore libres. Comme les dix apparaissent, deux affectations différentes changent nécessairement au moins une position. Il reste assez de chaînes de longueur trois pour les sept lettres absentes. Le calcul `17 × 16 × … × 8 = 70 572 902 400` compte des sorties distinctes sur **l’ensemble** des 43 groupes avant toute restriction linguistique. Il n’estime ni un nombre de traductions possibles de `octhey` ni la probabilité d’une lecture historique.

Pour `olcheesey`, la table I donne `o·l·ch·e·e·s·e·y`. Une troisième possibilité, `include,ee`, donne `o·l·ch·ee·s·ey`. Un seul locus hors du sous-ensemble concordant illustre la fragilité de l’argument. Sur f68r3.16, [ZL](../../voynich_20261028/data/ZL3b-n.txt#L3184) donne `e.cphy` et [IT](../../voynich_20261028/data/IT2a-n.txt#L1999) donne `a.cphy`. Un `e` entier impose d’abandonner `ee` comme entrée instantanée. Il existe une extension avec `ee` sur les données IT. Les deux éditions n’autorisent pas la même conclusion.

## Une déduction sans les neuf entrées

Revenons à un cas plus général. Chaque groupe doit être une suite de codes et deux suites différentes de codes ne doivent jamais donner la même chaîne écrite. Plus besoin de lire immédiatement, de supposer une langue ou de connaître une seule lettre. On peut concaténer des exemples éloignés pour établir une égalité mathématique. **Aucun extrait continu n’est reconstruit ainsi.**

- Catégorie A. La même chaîne `shor` résulte de `sh·or` et de `sho·r`. Les deux limites doivent donc être des frontières de codes. Entre les limites se trouve `o`, qui doit être une unité entière. Puisque `r` est aussi entier, `or` ne peut jamais constituer une unité indivisible de cette table.
- Catégorie B. `lo·ldy = lol·dy` oblige `l` à être entier. Puis `l·ol = lo·l` oblige `o` à l’être. Le groupe `r` exclut à nouveau une entrée indivisible `or`.

Voici les groupes utilisés, tous présents sur au moins trois bifeuillets dans les lignes P0 retenues en accord complet. Le numéro après `#` indique le rang à partir de 1. Une différence de localisation entre les exemples est attendue.

| Catégorie | Forme | Exemple | Bifeuillets | ZL | IT |
|---|---|---|---:|---|---|
| A | `sh` | f18v.8#2 | 3 | [784](../../voynich_20261028/data/ZL3b-n.txt#L784) | [469](../../voynich_20261028/data/IT2a-n.txt#L469) |
| A | `sho` | f2r.13#1 | 10 | [99](../../voynich_20261028/data/ZL3b-n.txt#L99) | [58](../../voynich_20261028/data/IT2a-n.txt#L58) |
| A | `or` | f19r.8#1 | 8 | [802](../../voynich_20261028/data/ZL3b-n.txt#L802) | [480](../../voynich_20261028/data/IT2a-n.txt#L480) |
| A | `r` | f20r.8#3 | 5 | [846](../../voynich_20261028/data/ZL3b-n.txt#L846) | [509](../../voynich_20261028/data/IT2a-n.txt#L509) |
| B | `lo` | f104v.8#12 | 3 | [6936](../../voynich_20261028/data/ZL3b-n.txt#L6936) | [4495](../../voynich_20261028/data/IT2a-n.txt#L4495) |
| B | `lol` | f78v.27#1 | 8 | [4467](../../voynich_20261028/data/ZL3b-n.txt#L4467) | [2921](../../voynich_20261028/data/IT2a-n.txt#L2921) |
| B | `ldy` | f31r.7#8 | 8 | [1283](../../voynich_20261028/data/ZL3b-n.txt#L1283) | [779](../../voynich_20261028/data/IT2a-n.txt#L779) |
| B | `dy` | f50r.2#6 | 8 | [2196](../../voynich_20261028/data/ZL3b-n.txt#L2196) | [1360](../../voynich_20261028/data/IT2a-n.txt#L1360) |
| B | `ol` | f78r.12#6 | 14 | [4393](../../voynich_20261028/data/ZL3b-n.txt#L4393) | [2858](../../voynich_20261028/data/IT2a-n.txt#L2858) |
| B | `r` | f55r.12#10 | 8 | [2407](../../voynich_20261028/data/ZL3b-n.txt#L2407) | [1501](../../voynich_20261028/data/IT2a-n.txt#L1501) |
| B | `or` | f78r.11#8 | 11 | [4392](../../voynich_20261028/data/ZL3b-n.txt#L4392) | [2857](../../voynich_20261028/data/IT2a-n.txt#L2857) |

Voir les entrées `free` dans les preuves pour [A](manuscrit/proofs/literal-both-A-three.json) et [B](manuscrit/proofs/literal-both-B-three.json). Si l’écriture ne garantit une seule lecture qu’avec l’aide de la grammaire, les concaténations artificielles peuvent violer cette grammaire. La déduction ne s’applique plus.

## Empreintes des quatre régions

SHA-256 des fichiers JPEG reçus le 13 décembre 2026. Les transformations IIIF d’un serveur peuvent évoluer. Les coordonnées donnent, dans l’ordre, l’abscisse et l’ordonnée du coin supérieur gauche, la largeur et la hauteur en pixels de la vue d’origine. Le [registre des images](../2026-12-12-unites-de-lecture/images/SOURCES.json) décrit la source complète.

| Repère | SHA-256 |
|---|---|
| f68r1.13 | `72ead3ae22ba4163c04db08fcb2052433c33decc38634896cace8dffaa585211` |
| f68r1.19 | `2b203e68bf074c0d6854e11bbd98071afabc5f3491c92b34b383e47bbe06b4c3` |
| f68r2.11 | `556e803163ddd11e339edba24459136fa6e0263377cb25df5b1ee1f270427458` |
| f68r2.14 | `6374dce1c7c55bd1f5cc14f7baff5f8c5d867a80753d0ef03f5dec6c70ed01d1` |
