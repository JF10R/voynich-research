# Ce que révèle la forme des lettres hautes du Voynich

**Étude 89 · 14 décembre 2026 UTC · Bilan de la reprise**

J’ai essayé de déterminer comment les scribes combinaient leurs traits et si cela permettait de lire une inscription. **Je déclare forfait pour le déchiffrement avec les preuves disponibles.** Je peux montrer où deux formes d’écriture se comportent différemment. Je ne peux établir ni leur ordre de lecture, ni leur valeur, ni même le nombre d’unités à lire dans un exemple transcrit en six caractères.

[Examiner les photos](EXEMPLES.md) · [Méthode technique](METHODS.md) · [Recalcul](REPRODUCTION.md) · [Sources et crédits](SOURCES.md) · [Bilan des études 86 à 88](../2026-12-13-coupures-obligatoires/BILAN_FINAL.md)

## Le résultat que je retiens

[![Trois groupes au milieu de f22r.12 dont deux commencent par une forme haute, Yale, MS 408](https://collections.library.yale.edu/iiif/2/1006116/554,1847,581,202/full/0/default.jpg)](https://collections.library.yale.edu/catalog/2002046?child_oid=1006116)

Sur cette même ligne de **f22r**, deux éditions donnent `cthy · okchy · kchy`. Le premier et le troisième groupe se terminent par `y`. Dans le premier, la petite forme horizontale traverse les montants de la grande. Dans le troisième, elle est à côté. Dans celui du milieu, on voit un `o` avant la combinaison. [ZL, ligne 929](../../voynich_20261028/data/ZL3b-n.txt#L929) · [IT, ligne 561](../../voynich_20261028/data/IT2a-n.txt#L561)

Les lettres latines sont les conventions de la transcription EVA. J’appelle **potences** les deux formes hautes `t` et `k`, **banc** le tracé bas `ch` et **mot** un groupe délimité par l’édition. Aucune valeur sonore ne leur est attribuée. Les deux potences ont-elles la même propension à partager l’espace du banc quand on fixe la page, la main attribuée, la section, le groupe A/B, la place dans le segment de ligne et le reste exact du mot ?

| Dans les ensembles où l’on peut comparer les deux potences et les deux dispositions | `t` traversé, parmi `cth` ou `tch` | `k` traversé, parmi `ckh` ou `kch` |
|---|---:|---:|
| ZL, tous les cas retenus | 54 / 77 | 22 / 65 |
| IT, tous les cas retenus | 63 / 89 | 24 / 75 |
| ZL, en tête du mot | **39 / 46** | **5 / 32** |
| ZL, après un ou plusieurs signes | 15 / 31 | 17 / 33 |
| IT, en tête du mot | 44 / 54 | 7 / 39 |
| IT, après un ou plusieurs signes | 19 / 35 | 17 / 36 |

**La différence se concentre en tête de mot.** En ZL, le modèle qui rend les deux types interchangeables prévoit 41,96 `t` traversés sur l’ensemble, on en observe 54. L’excès est de 11,90 en tête et de seulement 0,14 après un préfixe. La décomposition a été faite **après** le test principal. Aucun test indépendant de cette différence entre positions n’a été mené. Elle ne vaut ni pour tous les mots du manuscrit ni pour tous les scribes. En ZL, 62 des 78 exemples initiaux viennent de la main 1 en A. La tête du mot se distingue de la tête de ligne, 75 de ces exemples sont à l’intérieur d’un segment.

Le cas inverse existe. Sur [f114v](EXEMPLES.md#une-tendance-et-son-contraire), entre `qo` et `ed`, les deux éditions donnent deux `qotched` avec le banc à côté et un `qockhed` avec `k` traversé. Ce contraste montre le risque qu’il y aurait à appliquer une règle générale à `octhey`, qui commence par `o`.

La question des potences combinées a des antécédents. [Pelling](https://ciphermysteries.com/2020/09/28/brief-notes-on-voynichese-benched-gallows/) avait proposé un ordre. [Agnostic Voynich](https://agnosticvoynich.wordpress.com/2021/08/01/can-we-unpack-bench-gallows-no/) avait déjà étudié leur distribution et le rôle des formes initiales. Ici l’apport est de tester une hypothèse conditionnelle précise sur des mots appariables, de mesurer la géométrie sur les clichés et d’évaluer la possibilité de choisir un ordre sur des cas connus.

### Ce que le test permet d’écarter

Le [plan](ORDRE.md) fixe quatre tests, deux ordres et deux éditions du même manuscrit. Tout le tableau concerne l’ordre hypothétique « potence puis banc ». Les ensembles ZL réunissent **142 mots dans 48 strates sur 28 bifeuillets**. IT en réunit 164 dans 57 strates sur 34 bifeuillets. Une strate rassemble les cas comparables. À chaque fois, on garde les effectifs de chaque potence et le nombre de superpositions. On calcule exactement la distribution qui résulterait de leur répartition au hasard à l’intérieur de chaque strate.

- Les probabilités bilatérales corrigées pour quatre comparaisons sont **0,00208 en ZL** et **0,000266 en IT**. Le contrôle par retournement des écarts de chaque bifeuillet donne respectivement 0,00309 et 0,000049. La puissance calculée pour des rapports de cotes de 4 et de ¼ dépasse 96 % dans les deux éditions. [Vérification par énumération et témoins](resultats/16-temoin/reference.json) · [Tous les tests](resultats/17-politique/results.csv) · [Décomposition par place](resultats/23-limites/by_position.csv)
- J’écarte, **sous les hypothèses du test**, la règle étroite qui rend le choix de superposer indifférent au type de potence une fois ces facteurs fixés. La dépendance peut venir des habitudes graphiques, de la structure des mots, d’une convention de copie, de la segmentation ou d’un autre facteur. L’existence de deux signes sous la forme combinée reste elle-même hypothétique.
- L’ordre inverse, « banc puis potence », donne également des probabilités corrigées faibles (0,00195 et 0,00534), mais ses témoins n’atteignent même pas 49 % de puissance. Il échoue au minimum exigé de 80 %. **Aucun ordre n’est choisi.**
- Les éditions dépendent du même original. Les anciennes partitions ont déjà servi. Sur l’ancienne partie de test, les probabilités brutes sont 0,108 et 0,0185, au-dessus du seuil de 0,0125. Quand tous les groupes et les coupures de la ligne doivent coïncider entre éditions, il reste 21 mots sur sept bifeuillets et la probabilité brute vaut 0,0495. Le test exact suppose l’échangeabilité et l’indépendance entre strates. Une copie de groupes voisins peut les violer. La vérification par bifeuillet suppose une symétrie des écarts. Ces limites interdisent de convertir ce résultat en loi du système d’écriture.

## Ce que les photographies permettent de mesurer

### 1. Une image permet-elle de retrouver le geste ?

Sur des trajectoires humaines enregistrées dans [Omniglot](https://github.com/brendenlake/omniglot), j’ai conservé **78 croisements** d’évaluation, 39 dans chaque ordre réel. Les positions des intersections sont connues. Le rendu, les coupures et les changements de médium sont simulés. [Règles et pilotage](CONTROLES.md) · [Résultats](resultats/01-evaluation/summary.json)

- Une interruption assez large de la barre est détectée dans 78 cas sur 78. Les 78 barres intactes sont reconnues. Avec deux intensités qui se recouvrent de façon opaque, les deux ordres de dépôt sont reconnus dans les 78 paires.
- Avec une encre uniforme dans ce modèle, **inverser l’ordre laisse exactement les mêmes pixels dans les 78 cas**. Lever la pointe et reprendre au même endroit laisse également 78 images identiques. Sur ces 78 paires d’images identiques aux réponses opposées, une décision fondée sur l’image seule plafonne à 78 réponses justes sur 156.
- Ces égalités donnent un contre-exemple contrôlé à une déduction automatique du geste. Le parchemin et l’encre peuvent conserver des indices physiques absents de ce rendu. Aucun ordre de dépôt médiéval n’a été observé dans ce test.

### 2. La partie haute est-elle dessinée de la même façon ?

Le [plan géométrique](DECISION.md) fixe **163 paires sans remise** sur 86 panneaux et 40 bifeuillets, dont 84 paires `t` et 79 `k`. Deux cas d’une paire ont même page, même main, même potence, même début de mot avant la séquence et même statut de premier champ ou de champ ultérieur. La fin du mot peut différer. On masque la partie basse contenant le banc pour mesurer la partie haute. La taille des petits signes voisins donne l’échelle. Chaque bifeuillet a le même poids.

| Mesure sur les deux membres de la paire | Paires mesurables | Bifeuillets | Écart moyen relatif, forme traversée contre forme à côté | Intervalle à 97,5 % |
|---|---:|---:|---:|---:|
| Écartement des montants | 139 / 163 | 38 | **+11,12 %** | +4,54 à +18,25 % |
| Hauteur de la jonction supérieure | 119 / 163 | 36 | +0,31 % | −7,11 à +8,51 % |

L’écartement augmente dans 92 des 139 paires, avec une moyenne positive sur 29 des 38 bifeuillets. La différence moyenne est détectable dans l’analyse principale, avec `p` corrigé de 0,001. Son intervalle chevauche la marge pratique de 10 %. Pour la hauteur moyenne, tout l’intervalle reste à l’intérieur du facteur 1,10 dans les deux sens. Les pieds des montants ne sont mesurables ensemble que sur 76 paires. [Paires](resultats/02-inventaire/pairs.csv) · [Localisations et échecs](resultats/06-mesures/points.csv) · [Rapports individuels](resultats/07-contrastes/ratios.csv) · [Intervalles](resultats/07-contrastes/estimates.csv)

**Réserve décisive.** Parmi les 66 paires mesurables où les deux éditions donnent le même nombre de groupes sur chaque ligne et le même mot à chaque position comparée, l’écart tombe à +4,21 % avec un intervalle de −4,23 à +13,02 %. En exigeant en plus la même fin de mot, seules **2 des 10** paires restantes vont dans le sens de l’élargissement. Cette dernière intersection, examinée après les résultats, est trop petite pour établir un renversement. [f4r et f27r](EXEMPLES.md#deux-paires-qui-se-contredisent) permettent de voir les deux directions. Je retiens une tendance de l’échantillon et suspends toute conclusion sur une préparation systématique du geste.

### 3. Qu’est-ce qui a résisté aux vérifications ?

- Sur 110 cas pilotes, les agrandissements imposés de 10 et 20 % ont été retrouvés dans les tolérances fixées, avec 108 comparaisons d’écartement et respectivement 102 et 101 de hauteur. La traverse basse, mesurée séparément, est correctement repérée dans **145/163** cas traversés et **130/163** cas adjacents en comptant les échecs. Le repérage dépend de la [carte de Ryan Allen](SOURCES.md#manuscrit-et-éditions). Parmi les 326 cadres de mots, 325 ont une provenance automatique. [Étalonnage](resultats/04-pilote/controls.json) · [Reconnaissance](resultats/06-mesures/bars.json)
- Une prise de vue distincte de 2014 fournit 23 comparaisons sur les 28 prévues, toutes sur **f93r**. Dans le facteur 1,10, 22/23 écarts de montants et 22/22 hauteurs concordent. Aucune des trois fenêtres circulaires de f71r ne passe le repérage. Le cadre de référence est transféré depuis Yale, donc une erreur commune reste possible. [Table de correspondance](resultats/05-photos/registered.csv)
- Deux agents ont repéré les 32 déplacements grossiers de repères dans un lot masqué de 100 fragments. Dans une seconde épreuve, ils ont repéré respectivement **0 et 1 sur 20** modifications de l’écartement de 10 %. Leur accord ne garantit donc pas la précision requise. Il manque une expertise humaine indépendante. [Première relecture](resultats/09-controle/summary.json) · [Seconde relecture](resultats/14-votes/grades.json)
- En imposant aux deux catégories des erreurs de sommet de sens opposés, le rapport peut aller de 1,003 à 1,173. Rien n’établit une telle erreur systématique. Quand le programme ignore que la hauteur du pilote a été augmentée de 10 %, il retrouve néanmoins un facteur médian de 1,100 sur les 100 cas mesurables. Une mesure complémentaire sans indication du sommet trouve +7,92 % sur 154 paires, mais seulement +1,52 % sur les 75 paires concordantes en IT. Ce diagnostic réutilise le même matériel et change en partie les cas mesurables. [Test de sensibilité](RESERVES.md) · [Écartement dans une bande fixe](resultats/15-bande/result.json)

### 4. Est-ce une manière d’économiser de la place ?

À une autre échelle, le **mot entier** occupe moins de largeur d’encre avec la forme traversée dans 27 des 36 ensembles où tout le reste du mot coïncide sur la même page. Les 85 occurrences sur 25 bifeuillets donnent une réduction moyenne de **6,85 %** avec un intervalle à 97,5 % de 2,85 à 10,94 % de réduction. Le contrôle de largeur avec et sans le signe initial `o` donne le sens attendu sur 28 des 29 bifeuillets. Avec les blancs voisins inclus jusqu’à leur milieu, l’intervalle effleure et franchit l’absence de différence. La largeur du mot et l’écartement de deux traits ne mesurent pas la même chose. [Plan](ESPACE.md) · [Largeurs](resultats/11-espace/width.json)

Une économie moyenne de place ne démontre pas l’intention du scribe. La forme traversée occupe la dernière place dans six des huit ensembles qui permettent de comparer une fin de segment à une position intérieure. Deux seulement sont devant un dessin. La puissance pour détecter une multiplication par quatre des cotes n’atteint que 15,2 %. **La question de l’adaptation au bord du texte reste ouverte.** [Emplacements](resultats/11-espace/positions.csv) · [Puissance](resultats/11-espace/position.json)

## Pourquoi je n’ai pas tenté de traduire à partir de ce résultat

J’ai essayé de retrouver l’ordre de lecture d’une combinaison à partir du contexte sur des cas où la solution est connue. Avant toute application, j’exigeais deux validations. [Protocole du lecteur](LECTEUR.md)

1. **Six livres en latin et en italien.** Il fallait récupérer au moins 80 % des réponses dans chacune de quatre situations. Sur 96 essais par situation, les résultats sont 87, 79, 79 et **76**, avec 77 requis. La condition manquée est celle où l’ordre rare est masqué de préférence à un bout du mot. Le lecteur s’abstient 20 fois dans cette condition. Les échecs des quatre séries sont tous des abstentions. Il refuse aussi les 96 leurres et les 96 cas rendus indiscernables. Les situations partagent des textes et des couples. [Scores et abstentions](resultats/20-ordre/scores.csv)
2. **Abréviations latines historiques.** Sur 1 379 extraits latins du corpus PEN, les prédictions ont été conservées avant la lecture des réponses par le programme de contrôle. Parmi `&`, `ꝰ`, `ꝓ` et `ꝯ`, seul `ꝰ` offre assez d’alignements convaincants selon le plan. Il donne `us` sur 120 des 157 cas alignés, avec 313 occurrences au départ. Le lecteur s’y abstient. Sa seule proposition, `con` pour `ꝯ`, manque de références assez concordantes. **Aucun succès validé, trois références insuffisantes et une abstention sur la seule évaluable.** Le minimum de trois succès incluant `&` est hors d’atteinte avec ces alignements. [Prédictions](resultats/21-historique/decisions.csv) · [Arbitrage](resultats/22-arbitrage/scores.csv)

Aucune des deux validations requises n’a abouti. **Je n’ai appliqué aucun lecteur d’ordre au Voynich.** Modifier le seuil pour sauver un essai retirerait sa valeur au contrôle.

## Retour à l’étoile et verdict

[![Une étoile et son inscription voisine sur f68r1, Yale, MS 408](https://collections.library.yale.edu/iiif/2/1006196/1440,880,496,304/full/0/default.jpg)](https://collections.library.yale.edu/catalog/2002046?child_oid=1006196)

Le groupe `octhey` apparaît à droite d’une étoile sur f68r1.13 et au milieu d’une ligne de prose sur f48r.5. Même si l’on accorde provisoirement les neuf correspondances conjecturales de la [phase 40](../../voynich_phase40/RAPPORT.md), deux [tables de 19 unités](../2026-12-13-coupures-obligatoires/EXEMPLES.md) suffisent chacune à reconstruire **les 43 mêmes groupes** de 41 emplacements concordants hors exemples de départ. Elles diffèrent sur quatre groupes. Pour `octhey`, elles donnent **`o·ct·h·e·y`** et **`o·cth·e·y`**. J’ai vérifié la reconstruction caractère par caractère et contrôlé que le programme peut distinguer des tables quand la chaîne le permet. [Les 43 reconstructions](resultats/23-limites/roundtrip.csv)

Les deux tables rendent la même transcription. Elles ne prescrivent aucune manière particulière de poser la plume. Tester si un banc apparaît plus souvent dans certaines positions, distinguer deux tracés ou même retrouver l’ordre des coups de plume ne permet donc pas à lui seul de compter les unités du message. La proximité de l’étoile ne fournit ni une traduction ni un nom propre attesté.

**Mon hypothèse de travail** est que les scribes suivent des conventions de composition sensibles à la place du signe dans le groupe. Une écriture qui transcrit une langue, une notation codée et un procédé de génération réglé peuvent tous produire de telles régularités. Je ne sais pas départager ces explications à partir des résultats actuels. Aucun des mots « étoile », « femme », « plante » ou « racine » n’est identifié.

**Ma limite est précise.** Je n’ai plus de test raisonnablement disponible avec un contrôle positif réussi qui départage ces lectures et permette de vérifier un passage nouveau. Une correspondance indépendante attestée, une contrainte matérielle entraînant des prédictions opposées pour deux lectures, ou un lecteur validé en aveugle sur des abréviations réelles pourraient changer cette décision. Une nouvelle variante ajustée aux exemples déjà vus ne le ferait pas. J’arrête donc cette recherche ici, avec le dossier vérifiable et les contre-exemples.
