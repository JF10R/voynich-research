# Une liste de planches, puis une liste de notices ?

**Si chaque légende végétale devait être recopiée au début d’une notice distincte, une grande majorité manquerait à l’appel.** Les deux transcriptions autorisent au maximum **46 renvois sur 194** et **25 sur 195**. On a laissé la liberté de mélanger tous les feuillets et même de résoudre les espaces faibles différemment à chaque occurrence. Ce sont des plafonds délibérément généreux. Aucun de ces nombres ne compte des traductions établies.

[Comparer trois photos de `otaly`](OTALY.md) · [Protocole](INDEX-AVANT.md) · [Décision après le témoin](INDEX-DECISION.md) · [Détails des rapprochements](resultats-complets/voynich-index/matches.csv) · [Certificats des maxima](resultats-complets/voynich-index/assignment.json)

## Le geste qu'on a pu vérifier à Florence

Dans l'[herbier 106 de Florence](https://improntedigitali.unifi.it/handle/20.500.14381/8790), un premier ensemble montre les plantes avec leurs légendes. Les rubriques réapparaissent dans une autre partie, accompagnées de notices. La première page de cette partie place dans l'ordre **Antolla minor, Bortines, Torogas, Nigras**, avec des graphies restituées de façon approximative. Le numéro 4 apparaît au pied de cette page. Nous avons aussi vu à la suite des rubriques un saut du 13 au 15 et le 20 signalé à la fois au pied d'une page et en haut de l'autre. Ce dernier cas rappelle qu'une rubrique répétée à la tourne ne compte pas nécessairement pour deux chapitres. Les répétitions restent dans le test, sans correction.

Deux lectures IA séparées des [planches A](lectures/fi-a.csv) et [B](lectures/fi-b.csv) et des [textes A](lectures/text-a.csv) et [B](lectures/text-b.csv) fournissent un essai de lecture. En ignorant les numéros dans le classement, la plus longue suite de premiers noms identiques dans le même ordre compte 49 des 96 planches dans un sens de croisement et 42 dans l'autre. Inverser le texte n'en laisse que quatre dans les deux cas. Aucun des 999 brassages de pages des notices n'atteint les scores observés. La relation entre listes est véritablement visible par les noms seuls malgré des fautes de lecture possibles. [Résultats](resultats-complets/florence-index/summary.csv)

**L'étape plus exigeante échoue au seuil fixé.** En cachant un nom sur deux, six prédictions sont possibles dans chaque lecture, aux mêmes emplacements. Cinq sont contrôlables par les numéros et les cinq sont justes. Le minimum fixé était dix. La lecture croisée B vers A reste également sous le seuil de 48 concordances dans l'ordre. Aucune validation d'un déchiffreur général ne s'ensuit. [Prédictions individuelles](resultats-complets/florence-index/forecasts.csv)

## Ce que disent les écritures du Voynich

Pour chaque inscription Lf des cahiers 15 et 19, il suffit que son premier groupe réapparaisse à l'une des trois premières positions d'un des 285 débuts de paragraphes P0 marqués dans le cahier étoilé. Cela admet deux groupes de formule et même des inscriptions plus longues dont seul le début serait repris. Les chaînes en caractères latins du Voynich sont des identifiants graphiques EVA.

- [f88v.4](../../voynich_20261028/data/ZL3b-n.txt#L5744) comporte `otar arody`. Le premier groupe est en troisième position de [f103v.20](../../voynich_20261028/data/ZL3b-n.txt#L6800), puis en deuxième position de [f113v.13](../../voynich_20261028/data/ZL3b-n.txt#L8064), [f113v.21](../../voynich_20261028/data/ZL3b-n.txt#L8076) et [f113v.38](../../voynich_20261028/data/ZL3b-n.txt#L8103). Il ne donne pas de destination unique.
- [f88r.6](../../voynich_20261028/data/IT2a-n.txt#L3696) et [f99v.6](../../voynich_20261028/data/IT2a-n.txt#L4106) donnent tous deux `otaly`. Dans IT, l'unique candidat connu est [f112r.19](../../voynich_20261028/data/IT2a-n.txt#L5037), qui commence par `polchdy ol otaly`. [ZL](../../voynich_20261028/data/ZL3b-n.txt#L7825) donne `polchdy.o,l.otal,y,raiin`, avec trois espaces faibles. Pour obtenir `otaly` en troisième position, il faut joindre les deux premiers et couper au troisième. Les deux conventions globales ratent cet exemple.
- Aucune égalité certaine en **première position** des ouvertures, même en résolvant les virgules localement, dans chacune des deux éditions. Les débuts de paragraphes ont déjà une [structure particulière](../2026-12-12-initiales-masquees/RAPPORT.md). Les rapprochements en positions 2 et 3 ne restaurent pas un ordre décisif.

| Lecture | Légendes avec au moins une cible connue | Chaîne la plus longue | Pages mélangées aussi bonnes sur 999 | Maximum de paires distinctes, inconnus admis |
|---|---:|---:|---:|---:|
| ZL, espaces faibles joints | 15 | 7 | 739 | 41 |
| ZL, espaces faibles coupés | 20 | 8 | 898 | 45 |
| ZL, décisions locales | 22 | 8 | hors test initial | 46 |
| IT, deux conventions globales | 21 | 9 | 483 | 25 |
| IT, décisions locales | 21 | 9 | hors test initial | 25 |

Le prédicteur de la notice intercalaire s'abstient toujours sur le Voynich. Son échec préalable sur le témoin interdit d'en tirer une réfutation statistique. [Comptages du premier calcul](resultats-complets/voynich-index/summary.csv)

## Pourquoi le plafond reste vérifiable

Le premier calcul donne les bornes additives du protocole. Il admet tout groupe non alphabétique comme indéterminé une fois les accolades des ligatures retirées. Avec les deux conventions globales, le maximum de ces **majorants** est de 47 en ZL et 27 en IT. Une seconde implémentation indépendante, réalisée sans les premiers résultats ni le premier programme, a ensuite autorisé chaque espace faible à être résolu individuellement. Cette extension est un contrôle après observation.

Tracer un trait de chaque légende vers chaque notice compatible, et donner même à chaque groupe douteux toutes les destinations. Pour obtenir un système avec une notice distincte par légende, il faut choisir des traits sans extrémité commune. Le [second programme](verify_index.py) produit deux preuves. Pour ZL, il montre une sélection de 46 traits compatibles dans le modèle relâché et une liste de 30 légendes et 16 notices qui touchent **tous** les traits possibles. Tout ensemble de traits disjoints doit consommer au moins un de ces 46 sommets par trait. Une 47e paire est donc impossible. IT donne 22 légendes et trois notices, soit 25. Si on garde en plus l'ordre des éditions, les plafonds avec inconnus passent respectivement à 35 et 13. Le [calcul moins permissif](resultats-complets/voynich-index/strict.json) conserve les signes EVA spéciaux connus et resserre encore le plafond ZL.

**Portée.** On peut éliminer une copie graphique majoritaire dans les trois premières positions avec une destination distincte par entrée, parmi ces loci et selon ces conventions. Une permutation fixe et bijective du vocabulaire ne modifierait pas cette contrainte si elle était appliquée uniformément aux deux listes. Une notation différente pour les titres et les dessins, des flexions, une renumérotation, un mot plus loin, une association de plusieurs ingrédients, des omissions ou une autre destination restent possibles. Le résultat ne prouve ni l'absence de langue ni que le cahier T contienne des recettes. Les deux transcriptions proviennent du même manuscrit. Les deux codages IA ne remplacent pas une édition critique.
