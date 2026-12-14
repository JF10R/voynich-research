# 115 · Dix lignes consécutives et une lecture impossible

**14 décembre 2026.** Le manuscrit ne contient aucun passage de 18 lignes de texte principal qui conserve le nombre de mots de 18 vers consécutifs de la même notice du *Macer Floridus*, avec les conventions retenues. Même en acceptant des décalages de longueur, **aucune table de lecture ne passe le test**. La seconde conclusion a une portée bien plus faible. Le test manque lui-même de vraies copies.

[Protocole](PROTOCOLE.md) · [Six images et leurs relevés](TEMOIN.md) · [Relecture des prédictions](RELECTURE.md) · [Méthode et reproduction](METHODS.md)

## Un exemple à vérifier sur le parchemin

Les [lignes 23 à 32 de f84v](../../voynich_20261028/data/ZL3b-n.txt#L5127-L5136) comptent 7, 6, 6, 6, 6, 6, 6, 6, 7 et 7 groupes si l’on sépare deux blancs douteux et en réunit un troisième dans ZL. Les [vers 441 à 450 sur la bétoine](../2026-11-18-opcheor-paralleles/latin/vers.tsv#L442-L451) ont exactement ces longueurs. Sur 2 371 208 comparaisons de départs en incluant les deux transcriptions, c’est le seul couple qui atteigne dix lignes dans chacune. La onzième donne huit groupes pour six mots. [Alignements complets](resultats/05-espaces/ten.csv)

**La difficulté apparaît dès la sixième ligne.** Sur la [troisième ligne visible de cet agrandissement de Yale](https://collections.library.yale.edu/iiif/2/1006227/450,2000,1150,565/full/0/default.jpg), comparer le deuxième groupe et celui qui suit la haute hampe au milieu. Leurs rangs sont ceux de deux mots différents du vers 446.

| Origine | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| f84v.28 en EVA | dal | **shedy** | qokedy | **shedy** | dain | daiin |
| Vers 446 | utile | **non** | modicum | **variis** | vitiis | oculorum |
| Vers 446 inversé | oculorum | **vitiis** | variis | **modicum** | non | utile |

Les cinq transcriptions vérifiées s’accordent sur l’égalité des deux groupes dans leur propre alphabet. Aux lignes 30 et 31, `qokey` puis `otal` reviennent eux aussi deux fois, là où l’édition exige deux mots distincts. C’est le risque des rapprochements par mise en page. On peut trouver une suite remarquable puis se tromper sur le premier mot répété que l’on tente de lire.

## Ce que l'on sait retrouver quand le texte est connu

Le chercheur reçoit douze lignes de groupes anonymes. Il choisit un seul départ parmi les **1 052** débuts possibles de 18 vers, à l’intérieur de 77 notices. Les correspondances des douze lignes doivent servir à annoncer des mots exacts sur six lignes gardées à part. Il faut au moins trois positions sur deux mots distincts, sans erreur. Les fenêtres se recouvrent.

| Contrôle | Ce que la règle retrouve |
|---|---|
| [Édition recodée avec clé cachée](resultats/01-chiffres/summary.csv) | 1 052 départs exacts, 941 lectures réussies, 111 suites trop pauvres pour conclure |
| Mêmes longueurs, groupes mélangés dans chaque vers | 0 lecture acceptée sur 1 052 |
| Un échange détruit une prévision dans la suite | 0 sur 1 045 extraits modifiables |
| [Copie de 1478, six vues du MS.458](resultats/02-copie/summary.csv) | 0 sur 42 avec longueurs exactes. En tolérant des écarts, 21 départs justes sur 42 et 9 succès au critère prévu, sur deux vues |
| [Relecture sur les photos](RELECTURE.md) | 6 succès restent après vérification des prévisions que le score ignorait. Une seule erreur matérielle, répétée dans trois fenêtres, faisait lire `gradu` à la place de `uel` |
| [Groupes de la copie mélangés à longueurs fixes](resultats/03-relecture/scrambled.csv) | 0 succès sur 4 800 répétitions des 24 débuts choisis |

Les 6 succès restants ne prouvent pas que la table établie au début du passage est entièrement correcte. Les lectures contrôlées concernent surtout des mots courants. On a d’ailleurs retrouvé sur la vue suivante le vers 133 que le bilan de deux vues signalait sauté. **La copie porte 132, 134, 133, 135.** [Photos et justification de la correction](TEMOIN.md#correction-vérifiable-en-tournant-une-page)

## Des blancs douteux peuvent-ils sauver un autre passage ?

Sur 58 faces admissibles par transcription, [1 136 fenêtres de ZL et 1 118 d’IT](resultats/04-manuscrit/limits.csv) ont 18 lignes P0 numérotées consécutivement. Même en choisissant chaque blanc incertain séparément et en oubliant tous les mots, aucune suite ne tient 12 lignes exactes. Dans la recherche tolérante, la sélection sur les douze premières lignes permet quatre écarts cumulés, puis deux sur les six autres. [Aucun des essais prévus](resultats/04-manuscrit/summary.csv) n’arrive à une table cohérente.

[Complément décidé après ce résultat](BLANCS.md). En laissant chaque virgule libre, même sans exiger le meilleur départ, IT ne garde aucun couple et ZL en garde trois. Leurs huit blancs incertains donnent 256 possibilités chacun. **Cinq des 768 découpages** passent les limites de longueur, répartis entre trois débuts qui recouvrent largement les mêmes lignes. Aucun ne permet une lecture cohérente dans l'un ou l'autre sens. [Certificats ligne par ligne](resultats/05-espaces/witness.csv) · [Toutes les décisions](resultats/05-espaces/versions.csv)

| Début et notice | Contradiction sur une ligne sans virgule | Lectures imposées dans le sens direct, puis inverse |
|---|---|---|
| f81r.1 et .2, jusquiame, vers 1934 et 1935 | [f81r.7](https://collections.library.yale.edu/iiif/2/1006220/525,690,1460,570/full/0/default.jpg), `okain` aux rangs 2 et 5 | `foliis` et `polentam`, puis `adde` et `jusquiami` |
| f81r.12, rue, vers 290 | [f81r.18](https://collections.library.yale.edu/iiif/2/1006220/510,1450,1460,500/full/0/default.jpg), `shedy` aux rangs 2 et 4 en ZL | `roseoque` et `miscens`, puis `et` et `oleo` |

Les détails de Yale permettent de revoir les paires, avec le début des lignes de f81r partiellement coupé dans les cadrages. [La collation](resultats/06-collation/pairs.csv) signale un désaccord important. Sur f81r.18, GC distingue `2c79` de `2c89`, là où quatre autres transcriptions voient le même groupe. On peut donc retirer cette paire. Dans les cinq relevés, le deuxième groupe de f81r.15 revient au troisième rang de f81r.18, `ol` en EVA. Le passage exigerait `manantem` puis `oleo`, ou `desiccando` puis `miscens`. La contradiction subsiste.

## Portée

Il s’agit de la version [transcrite dans cette édition du Macer](../2026-11-18-opcheor-paralleles/latin/SOURCE.md), d’un mot par groupe et d’un vers par ligne, sur une même face. Faute de douze longueurs compatibles, même une clé qui change à chaque mot ne sauve pas la version stricte de cette mise en page. La partie tolérante suppose en plus une lecture stable à certaines positions. Sa sensibilité limitée sur MS.458 interdit d’en déduire l’absence d’une parenté plus lointaine. Une autre recension, une prose, des vers répartis différemment ou une séparation différente des unités restent ouverts. Aucune des lectures latines mises en regard ici ne constitue une proposition de traduction.
