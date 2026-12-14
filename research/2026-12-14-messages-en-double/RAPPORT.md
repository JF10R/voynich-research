# 107 · Retrouver le même message écrit deux fois

**Quatre paires de lettres milanaises sur quatre retrouvées, aucune des 43 propositions confirmée sur les extraits du Voynich.** Le critère demandait de retrouver le même partenaire sur la suite du passage, après avoir comparé le premier extrait à tous les autres. Le test a une limite nette. Avec beaucoup de possibilités différentes pour écrire chaque lettre et davantage de bruit, il perd presque tous les messages connus.

## Le rapprochement concret

Dans les deux transcriptions, l’une des meilleures rencontres de groupes entiers est la même petite suite aux [lignes f78r.7](../../voynich_20261028/data/ZL3b-n.txt#L4388) et [f108r.31](../../voynich_20261028/data/ZL3b-n.txt#L7510). Elle ressort aussi dans [IT](../../voynich_20261028/data/IT2a-n.txt#L2853) et sur sa [seconde page](../../voynich_20261028/data/IT2a-n.txt#L4837). Le triplet est déjà consigné dans [le registre de l’étude 85](../2026-12-12-unites-de-lecture/resultats/23-suites/windows.csv#L159). La nouvelle expérience en évalue la suite.

| Page | Avant | Trois groupes communs | Après |
|---|---|---|---|
| [f78r, bains](https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg), main 2 | `qokal` | `otedy qokedy qokedy` | `dal` |
| [f108r, étoiles en marge](https://collections.library.yale.edu/iiif/2/1006264/full/full/0/default.jpg), main 3 | `qoiiedy` en ZL ou `qotedy` en IT | `otedy qokedy qokedy` | `qokal` |

[![Trois groupes sur la ligne du haut du folio 78 recto, puis dal](https://collections.library.yale.edu/iiif/2/1006214/460,695,790,106/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg)

[![Trois groupes sur le folio 108 recto, puis qokal](https://collections.library.yale.edu/iiif/2/1006264/1370,1995,838,107/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006264/full/full/0/default.jpg)

J’ai examiné les deux vues Yale et les recadrages, dans cet ordre. À chaque endroit on voit, après une forme à grande hampe, deux groupes proches avec leur longue amorce descendante. La lecture en lettres latines vient des éditions. Les photos ne constituent pas un nouveau relevé en aveugle. Les deux pages sont classées B. Le groupe `qokal` se trouve avant le triplet à un endroit et après à l’autre. Cela ne suffit pas à supposer un déplacement régulier. Ni la présence de baigneuses ni celle d’étoiles en marge ne donne le sens du triplet.

Dans l’essai par groupes entiers, le meilleur alignement de ces deux extraits porte sur **trois groupes seulement**. Pour les deux extraits suivants, l’alignement retenu n’en couvre que **deux**. En ZL, les deux blocs ont 16 et 18 autres partenaires au moins aussi bons. En IT ils en ont 12 et 17. [Tableau de lecture](resultats/05-images/three.csv) · [Vues et régions vérifiées](resultats/05-images/sources.csv)

## Le témoin historique

Les fac-similés de clés des [archives florentines conservés à Yale](https://doi.org/10.60600/YU/XKVOWE) m'ont conduit à chercher des envois qui ont réellement été chiffrés plus d'une fois. Les pièces 58-1 à 58-6 montrent notamment un répertoire combinant lettres et unités plus longues, sur la feuille numérotée 3. La page de titre du recueil (58-2) porte la date de 1864. Il s’agit de clés reconstituées par Pietro Domenico Gabbrielli à partir de correspondances plus anciennes. [Judit W. Somogyi, p. 229, note 43](https://real.mtak.hu/119767/9/Vestigia3.pdf#page=229) documente ces reconstitutions florentines. La date de 1424 en tête d’une table ne date pas la main qui l’a tracée.

Une autre source fournit les doubles recherchés. [Daniel Bourdeau](https://cyphersolver.com/visconti1446.html) a rapproché quatre paires de lettres chiffrées adressées par Filippo Maria Visconti à Francesco Sforza en 1447. Les relevés sont utilisés selon les réserves ci-dessous. Pour chacune des quatorze lettres continues, douze du ms. italien 1584 et deux du ms. italien 1583, le moteur reçoit 96 noms de signes à partir de la position 25, puis 96 autres à partir de la position 153. Ni les lectures ni les dates ne lui sont communiquées. Chacune doit classer sa partenaire seule en tête sur les deux parties, avec un alignement étendu et un contrôle de l'ordre sur la deuxième. Les scores sont spécifiques aux coûts fixés [avant le calcul](PROTOCOLE.md).

| BnF italien 1584 | Premier score | Score sur la suite | Meilleur des 9 999 brassages de la suite |
|---|---:|---:|---:|
| ff. 23 et 24 | 149 | 129 | 106 |
| ff. 30 et 31 | 303 | 274 | 189 |
| ff. 36 et 37 | 219 | 264 | 175 |
| ff. 64 et 65 | 408 | 378 | 276 |

La proposition supplémentaire, ff. 5 et 72, ne tient pas sur la suite. Le diagnostic plus court à seize lettres retrouve les quatre paires. Deux des lettres ne sont transcrites que partiellement et les plages courtes chevauchent les longues. Le classement est fait à l’aveugle. Les [huit relevés modernes des paires](SOURCES.csv) ont bénéficié de la clé. Les ff. [23](https://github.com/dbourdeau/cyphersolver/blob/5175e69292b3c1a71674773411e48da8ddaaf9b0/targets/visconti1446/texts/f23.md) et [24](https://github.com/dbourdeau/cyphersolver/blob/5175e69292b3c1a71674773411e48da8ddaaf9b0/targets/visconti1446/texts/f24.md) ont été lus côte à côte. Pour les trois autres paires, les textes clairs des ff. 29, 35 et 63 étaient déjà connus. Certains noms de signes comme `ut-sign` reflètent aussi une interprétation. Le programme n'a reçu que les identifiants tirés des relevés. Il s’agit d’une vérification sur les transcriptions de Bourdeau, sans validation paléographique indépendante. [Scores complets](resultats/02-milan/scores.csv) · [Partenaires et contrôles](resultats/02-milan/ranked.csv)

## Le domaine de sensibilité

Sur des [messages latins et italiens nouveaux](resultats/01-nouveaux/summary.json), le système reconnaît les **96 doubles sur 96** avec deux graphies possibles par lettre, 1 % d’ajouts et 1 % de bruit. Aucune fausse paire finale dans ces séries ni dans les 24 séries sans double. Avec six graphies possibles, 4 % d'ajouts et 3 % de bruit, la reconnaissance tombe à **1 sur 96**. Le programme sait reconnaître certains réemplois en présence de variations. Il ne reconnaît pas tous les chiffres homophoniques.

## Couverture de l'essai sur le manuscrit

On compare des blocs entiers de 224 positions fixés depuis le début des suites de lignes numérotées sans trou. Les deux extraits de 96 positions sont séparés par 32 positions laissées de côté. On ne compare jamais deux blocs du même numéro de feuillet. Les nombres de paires sont ceux du premier examen exhaustif de cette grille. Le plan ne qualifie pour la suite que les quinze premiers rapprochements réciproques au maximum par série.

| Édition et unité | Blocs | Panneaux | Paires admissibles | Premiers réciproques | Retenues pour le second extrait | Confirmées |
|---|---:|---:|---:|---:|---:|---:|
| ZL, groupes | 57 | 42 | 1 544 | 6 | 6 | 0 |
| IT, groupes | 55 | 41 | 1 436 | 7 | 7 | 0 |
| ZL, signes composés | 483 | 169 | 113 902 | 38 | 15 | 0 |
| IT, signes composés | 498 | 173 | 121 145 | 38 | 15 | 0 |

L’essai par signes composés traite notamment `ch` et `sh` comme une unité chacun, et `iin` comme `ii` puis `n`, selon le découpage de l’étude 102. Les unités ne sont pas indépendantes d'une écriture ou d'une transcription à l'autre. Aucun des 43 candidats ne conserve le premier rang réciproque sur la suite. Les tests de permutation prévus pour ce stade n'avaient donc aucun candidat à examiner. Sur le [témoin artificiel de Timm](resultats/03-timm/overview.csv), aucune des 21 sélections n’a conservé son rang non plus.

**Portée de l'échec.** La grille ne couvre pas tous les décalages possibles entre deux versions. De courts fragments, des débuts déplacés dans deux blocs et des variations plus libres ont pu lui échapper. Ces résultats ne prouvent ni absence de citations, ni génération sans contenu. Aucun nouveau sens n’a été obtenu.

[Résultats](resultats/04-voynich/overview.csv) · [Choix fixés](AVANT.md) · [Méthode et reproduction](METHODS.md)
