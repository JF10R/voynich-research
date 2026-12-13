# Étude 88 · Ce que les espaces imposent à une clé

**On peut imposer des coupures sans connaître une seule lettre. On ne retrouve pas pour autant les mots.** Deux tables compatibles avec les mêmes 43 groupes stellaires donnent déjà deux longueurs différentes pour une seule inscription. L’expérience sur des livres connus a surtout montré à quel point une segmentation réussie peut être trompeuse.

[Quatre recadrages de Yale et démonstrations](EXEMPLES.md) · [Plan](PROTOCOLE.md) · [Étalonnage](ETALONNAGE.md) · [Corrections](CORRECTIONS.md) · [Methods](METHODS.md) · [Reproduction](REPRODUCTION.md) · [Bilan final](BILAN_FINAL.md)

## Le point de départ

Supposons qu’une lettre du message soit écrite avec un ou plusieurs caractères et que chaque espace tombe entre deux lettres. Exigeons qu’une suite de ces codes puisse toujours se découper d’une seule manière, même sans dictionnaire. Sous ces hypothèses, si les groupes `sh`, `sho`, `or` et `r` sont complets, les deux assemblages `sh·or` et `sho·r` donnent la même chaîne. Les deux frontières s’imposent. Le caractère `o` qui les sépare forme une unité. Comme `r` existe aussi tout seul, `or` est exclu comme code indivisible.

Les [exemples de A et B](EXEMPLES.md) restent valables en supprimant toutes les formes observées sur moins de trois bifeuillets. Ce résultat précis ne suppose aucune traduction. Si l’espace se trouve parfois à l’intérieur d’un code, s’il existe des signes muets libres ou si la grammaire seule assure une lecture unique, la preuve perd sa portée. L’hypothèse va au-delà de ce que les transcriptions établissent.

## Contrôles sur des textes connus

Le [plan des témoins](ETALONNAGE.md) a été conservé avant la fabrication des messages. On part de quatre [passages et décalages publiés](controles/sources.csv), en latin et en italien, sous quatre codes chacun. Il y a quatre paires d’extraits, réemployées sous plusieurs clés. Le premier passage fournit 1 600 groupes et le second 600, avec un intervalle de 300. On cherche les coupures obligatoires dans le premier. On essaie de lire le second avec les pièces obtenues, sans les modifier. Les mêmes essais sont conduits en mélangeant les lettres à longueurs de mots inchangées.

| Cas, lecture à décodage unique général | Frontières retrouvées sur 42 684 | Fausses frontières | Mots exactement découpés sur 9 600 | Mots sans découpage |
|---|---:|---:|---:|---:|
| Messages de livres connus | 26 420 | 0 | 5 828 | 1 364 |
| Lettres mélangées | 42 480 | 0 | 9 569 | 31 |

Dans [les 16 essais positifs](controles/cuts.csv), chaque clé laisse au moins 60 mots du deuxième lot sans découpage. [Le critère de couverture](controles/reading.csv) interdit donc de tenter la lecture linguistique de ces 16 essais. Onze essais mélangés permettent une tentative, aucun n’est admis. [Les deux langues](controles/decisions.csv) restent exclues du transfert sur le manuscrit. **Cela ne réfute ni l’italien ni le latin.** Le lecteur complet échoue déjà sur de vrais livres chiffrés. En revanche, la propriété logique de chaque frontière annoncée reste vérifiable. La meilleure couverture du mélange montre que le taux de réussite à cette tâche n’est pas une mesure de sens.

L’[énumération sur de petites chaînes](controles/mechanical.json) compare 469 échantillons sous trois hypothèses, soit 1 407 vérifications, aux tables pertinentes parmi 1 033 tables à décodage unique, dont 675 instantanées à gauche et 675 à droite. Les sous-familles se recouvrent. Sur 7 035 demandes d’extension, 2 047 sont possibles. Aucune divergence avec l’énumération. Les huit tests comprennent une fausse preuve et des chevauchements.

## Deux éditions d’un seul manuscrit

[ZL et IT](../../docs/SOURCES.md) s’accordent ici sur des **lignes entières** de prose, avec main et catégorie de Currier connues. Les deux lots de bifeuillets sont ceux [déjà utilisés](../2026-12-12-initiales-masquees/resultats/01-inventaire/split.json). Aucun nouveau feuillet indépendant. Le tableau porte sur les caractères EVA littéraux et sur le mode général. Chaque occurrence compte. Un site est un intervalle entre deux caractères du même groupe.

| Lignes concordantes | Occurrences | Formes | Coupures obligatoires | Sites encore libres |
|---|---:|---:|---:|---:|
| A, toutes | 1 879 | 851 | 4 405 / 7 544 | 3 139 |
| B, toutes | 4 863 | 1 492 | 14 674 / 21 268 | 6 594 |
| A, formes sur au moins trois bifeuillets | 1 021 | 127 | 296 / 3 482 | 3 186 |
| B, même filtre | 3 397 | 283 | 2 094 / 13 703 | 11 609 |

Les populations changent avec le filtre. **Les formes rares portent une grande partie des contraintes.** Le code `ee` est impossible en A et en B sur l’accord total. Il redevient possible dans les deux sous-ensembles filtrés. À l’inverse, l’interdiction de `or` résiste. Voir les [inventaires](manuscrit/inventories.csv), [coupures](manuscrit/cuts.csv), [unités examinées séparément](manuscrit/units.csv) et [preuves](manuscrit/proofs).

La base du premier lot donne un découpage pour 976 des 1 095 occurrences du second en A et 1 722 des 1 763 en B, en mode général sur les lignes concordantes. Les bases comptent déjà 101 et 105 pièces. Le [transfert](manuscrit/transfer.csv) n’établit aucune valeur phonétique. Deux positions possibles séparément ne sont pas toujours réalisables par une même table.

### Un piège des suites de `i`

Dans [IT-A](manuscrit/proofs/literal-IT-A-all.json), aucune des 958 positions `ii` ne traverse de coupure imposée dans la base générale. Pourtant aucune table de cette famille ne peut contenir le code `ii`. Les égalités `s·aim = sai·m` et `a·iiincheom = aiiin·cheom` imposent les chaînes entières `ai` et `iiin`. Si `ii` était entière, `ai·ii·n = a·iiin` imposerait `i` entier, ce qui interdirait à `ii` d’être indivisible. Cette conclusion disparaît après filtrage. Les [corrections](CORRECTIONS.md) décrivent une autre difficulté avec les chevauchements.

### Nombre minimal d’entrées

Les effectifs de signes d’un groupe sont la somme de ceux des codes employés. Le rang des vecteurs d’effectifs donne un minimum. Sur les 48 populations publiées, il atteint chaque fois la taille de l’alphabet écrit. Le découpage en signes isolés réalise cette borne.

- En EVA littéral, il faut et il suffit de 19 entrées en A et 20 en B pour découper les lignes concordantes complètes.
- Avec les unités composées de [l’analyseur](../2026-12-12-initiales-masquees/src/corpus.py), il en faut 27 en A et 29 en B. Une clé de 26 lettres avec une seule entrée écrite par lettre ne peut couvrir ces populations. Le filtre des trois bifeuillets ramène le minimum à 22 et 24.

L’exclusion dépend donc à la fois de l’unité choisie et des formes conservées. La taille de la base des coupures obligatoires et le minimum d’entrées d’un dictionnaire répondent à des questions différentes.

## Les étoiles mettent-elles à l’épreuve les neuf entrées de la phase 40 ?

La [phase 40](../../voynich_phase40/RAPPORT.md) avait trouvé une table partielle compatible avec cinq lectures conjecturales sous **une seule** des huit configurations examinées. Elle exigeait notamment la variante `doary` pour la lecture proposée `TOARE`. Ici, nous conservons les neuf codes hypothétiques et les graphies observées, dont `doaro`. Nous n’imposons pas à `doaro` de produire `TOARE`. La contradiction originale subsiste.

La question est plus faible. Peut-on ajouter des codes de un à trois caractères, jusqu’à 26 entrées, et lire tous les groupes de gauche à droite sans ambiguïté de préfixe ni caractère muet ? Un oui ne requiert ni mot latin ni nom d’astre. Il s’agit d’une sous-famille précise, qui ne recouvre pas l’ensemble des règles proposées par Caspari et Faccini.

| 64 loci Ls par édition | Loci conservés | Groupes | Hors des quatre loci d’ajustement présents | Taille d’une table témoin hors ajustement |
|---|---:|---:|---:|---:|
| ZL | 60 | 64 | 56 loci, 60 groupes | 21 |
| IT | 64 | 69 | 60 loci, 65 groupes | 21 |
| Accord exact | 45 | 47 | 41 loci, 43 groupes | 19 |

Le [registre](manuscrit/labels.csv) indique les quatre exclusions pour annotations de ZL et les 19 divergences. Le [relevé antérieur](../2026-12-12-unites-de-lecture/images/inventaire/lines.csv) comptait 48 étiquettes simples concordantes sur quatre panneaux. Les 64 loci Ls de phase 40 se limitent aux trois panneaux de f68r. Ils ne comprennent pas les cinq étiquettes simples concordantes de f67r2. Restent 43 loci simples, dont 39 sur [f68r1 et f68r2](../2026-12-12-unites-de-lecture/images/ETOILES_RESULTAT.md). Le présent calcul accepte aussi deux loci de deux groupes, `f68r2.25` et `f68r3.18`, d’où 45 loci et 47 groupes. Le retrait des quatre loci d’ajustement laisse 41 loci et 43 groupes. Tous sont sur le même feuillet déjà examiné. Leur retrait de l’ajustement n’en fait pas une réserve aveugle.

**Les six prolongements de base sont possibles.** Les [deux tables à 19 unités](EXEMPLES.md) donnent `o·ct·h·e·y` ou `o·cth·e·y` sur f68r1.13. Avant toute contrainte de langue, une seule de ces segmentations laisse déjà 70 572 902 400 sorties à l’échelle des 43 groupes. Une belle correspondance choisie après coup n’identifierait pas la clé.

Sur les 156 demandes au total, [129 tables](manuscrit/extensions.csv) et [27 contradictions](contradictions/trees.json) sont vérifiables. Aucun plafond de recherche atteint. Certaines impossibilités sont immédiates, par exemple interdire `ch` alors qu’il est imposé. Le nombre de refus n’est pas celui de découvertes indépendantes. Dans les légendes concordantes `s` est imposé par `otys`, ce qui exclut `sh`. La [planche](EXEMPLES.md) expose également le désaccord sur `ee`.

En prose, les tables témoins ZL-B, accord A et accord B couvrent aussi les 47 groupes stellaires concordants. ZL-A et les deux lots IT n’admettent aucune extension de ce type. Dans IT, [`oc` sur f53v.9](../../voynich_20261028/data/IT2a-n.txt#L1454) et [`c` sur f75r.42](../../voynich_20261028/data/IT2a-n.txt#L2567) imposeraient `c` en conflit avec `ch`. ZL donne [`octheody`](../../voynich_20261028/data/ZL3b-n.txt#L2338) et [`qokeedy` pour le troisième groupe](../../voynich_20261028/data/ZL3b-n.txt#L4025). Une seule séparation peut donc décider d’un rejet. Aucune de ces divergences n’a été arbitrée à l’aide du résultat souhaité.

**Décision.** Conserver les coupures et exclusions conditionnelles, écarter le transfert du lecteur, n’annoncer aucune lettre déchiffrée. L’[audit hors ligne](audit.py) vérifie les preuves et les exemples, et la [reproduction](REPLAY.json) retrouve les 63 fichiers à l’identique. Il s’agit d’une vérification interne avec les mêmes sources.
