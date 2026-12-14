# 104 · Pourquoi les derniers candidats disparaissent

Sur les **917 lignes P0 entièrement identiques** des deux transcriptions, aucun des **3 975 découpages de 2 691 documents** ne peut être la lecture de toute la classe A. Même résultat pour B. On peut autoriser toutes les variantes pour écrire un mot, tout l’espace du document et n'importe quel ordre de sélection des lignes. Les deux classes peuvent avoir des codes et des livres différents. Il faut qu’un groupe conserve son sens de mot à l'intérieur de la classe, que chaque ligne reproduise une suite de mots consécutifs dans l'ordre et qu’on ne réemploie aucune position du texte clair.

C'est une **preuve conditionnelle après examen des résultats**, pas un résultat de traduction. On a choisi des lignes qui suffisent une fois les cas observés. Une espace réelle omise, une ligne mal lue, une abréviation ou un sens contextuel peuvent changer la question. Le test ne concerne ni les documents hors de cette [bibliothèque](resultats/01-references/register.csv), ni un texte original ou un assemblage de plusieurs sources. Le résultat dépend des règles de normalisation et du découpage présents dans le projet. Les deux lectures peuvent reprendre une même erreur.

## La fausse lecture `ext`

La vérification des fréquences et des motifs de lignes avait laissé subsister en A le document 2157, `valmax9.txt` de la Latin Library, où l’index énumère les sections 9.1, 9.2 et suivantes de Valère Maxime malgré l’en-tête « Liber I ». [Les premières observations](resultats/10-accord/coverage.csv) · [Source en ligne](https://www.thelatinlibrary.com/valmax9.html)

| Forme | Occurrences sur les lignes retenues en A | Endroits où elle se suit elle-même |
|---|---:|---|
| `daiin` | 107 | f19v.4 et f25r.5 |
| `chol` | 54 | f17v.13, f45r.2 et f56v.15 |

Pour l’une comme pour l’autre, il faut donc un mot qui apparaît au moins 54 fois et se suit lui-même au moins deux fois. Un seul satisfait les deux conditions dans le fichier, le marqueur `ext`. Même en accordant que les deux graphies signifient la même chose, **il faudrait 161 places distinctes**. On n'en trouve que 112 ou 114 selon la segmentation. Les signes qu’un calcul proposait de lire se ramenaient à un renvoi répété dans l’édition. Ce cas illustre le risque de prendre un motif numérique pour une clé.

[Fréquences et positions](resultats/09-lignes/demands.csv) · [Tous les doublets par graphie](resultats/12-preuve/forms.csv) · [Contradictions plus larges](resultats/11-capacite/result.json)

## Une preuve reproductible en peu de conditions

1. En A, [f88r.27](../../voynich_20261028/data/ZL3b-n.txt#L5728) donne `qokol chol qokol qokol chol cheey or aiin oldal`. Il faut neuf mots avec le premier identique aux troisième et quatrième, et le deuxième égal au cinquième. Rien n'impose que les deux séries diffèrent. **3 946** découpages ne présentent même pas ce motif. Parmi les 29 restants, **25** échouent sur les exigences d'un des mots de la ligne. Il faut autant d'occurrences et de voisinages identiques qu’on en connaît pour sa graphie. Le groupe `or` doit aussi revenir au moins une fois à quatre places de distance, car c’est le cas en [f96r.7](../../voynich_20261028/data/ZL3b-n.txt#L6197).
2. Les **quatre** restants sont les deux découpages de Cicéron, `att13.txt`, et les deux de Valère Maxime. En A les graphies qui se suivent au moins une fois totalisent 298 positions. Elles ne peuvent désigner que des mots qui, eux aussi, se suivent au moins une fois. Ces mots totalisent 124 ou 204 positions chez Cicéron et 234 ou 240 chez Valère Maxime. Le compte de ces positions inclut tous les emplois du mot, même isolés.
3. En B, [f108v.52](../../voynich_20261028/data/ZL3b-n.txt#L7621) donne `saiin cheol qokeedy qokeedy chedy qokeey cheal llchey daiin okeey qokeey`. Sur onze positions les troisième et quatrième sont identiques, la sixième égale la onzième. **3 864** découpages n’ont pas le motif, **108** autres échouent sur les occurrences et les doublets nécessaires. Les **trois** restants, des documents 35 et 1091, n’ont aucun début correspondant à [f75r.38](../../voynich_20261028/data/ZL3b-n.txt#L4021), `qokeedy qokeedy qokedy qokedy qokeedy ldy`. Les premier, deuxième et cinquième mots doivent coïncider, tout comme les troisième et quatrième.

[Décision individuelle par classe et par flux](resultats/13-court/layout.csv) · [401 départs avec la première condition en défaut, sinon test global](resultats/13-court/hits.csv) · [Sommes](resultats/13-court/summary.json) · [Vérificateur indépendant des identifiants numériques](readback.py)

## Ce qui a été choisi après coup

L’analyse de départ laissait 12 et 4 documents sur les seuls accords de lignes. Les [motifs](LIGNES.md), la [cohérence de lecture](ACCORD.md) puis la [capacité](CAPACITE.md) ferment ces cas. La [version sur les doublets seuls](VERSION_COURTE.md) laisse 18 et 10 documents sur les textes entiers sans borne de longueur supérieure. Le certificat court ci-dessus a été choisi ensuite pour faciliter la vérification. Il réunit des contraintes déjà rencontrées. Elles sont logiquement nécessaires, sans estimation de probabilité. Une recherche de la preuve la plus courte n’est pas une validation sur de nouvelles pages. Aucun échec du test de prédiction de l’[étude principale](RAPPORT.md) n’est modifié. Les contrôles positifs et la procédure sont détaillés dans la [méthode](METHODS.md).
