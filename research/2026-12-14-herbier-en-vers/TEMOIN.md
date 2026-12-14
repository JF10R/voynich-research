# Lignes de six vues du Macer, manuscrit Wellcome MS.458

[Notice de la collection](https://wellcomecollection.org/works/cfqd658f) · [Images et empreintes](images.tsv) · [Relevés bruts](copies.tsv) · [Édition par vers](../2026-11-18-opcheor-paralleles/latin/vers.tsv) · [Protocole](PROTOCOLE.md)

## Ce que voient les lecteurs

Les six vues vont de f. 3r à f. 5v. Les relevés sont des lectures provisoires de groupes de graphies, avec les titres écartés. Chaque lecteur IA en charge d'une transcription n’a reçu que les images concernées et l'instruction de compter les groupes et de ne pas développer les abréviations. Sur les vues 9 et 12 les planches numérotées constituées dans une étude antérieure étaient aussi accessibles. Un autre lecteur n’ayant que les images entières relève les mêmes nombres de mots sur 52 des 53 lignes de ces deux premières vues. La différence porte sur `exmore` au lieu de deux groupes dans la troisième ligne de f. 3r. Le relevé principal garde un groupe. Les nouveaux lecteurs travaillent chacun sur deux des quatre autres vues. Leur mission commence avant le premier calcul et les relevés sont conservés dans un fichier séparé de l’édition. Aucun n'est un avis humain expert.

| Vue | Lignes de corps | Groupes | Correspondance de travail avec les rangs de l’édition |
|---|---:|---:|---|
| [9](../2026-11-18-finale-au-dessin/temoin/f3r.jpg) | 27 | 167 | 107, 109, 108, 110–114 puis 115–132, 134 |
| [10](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0010.JP2/full/2300,/0/default.jpg) | 27 | 170 | 133 puis 135–160 |
| [11](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0011.JP2/full/2300,/0/default.jpg) | 28 | 178 | 161–188 |
| [12](../2026-11-18-finale-au-dessin/temoin/f4v.jpg) | 26 | 167 | 189–195 puis 196–214 |
| [13](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0013.JP2/full/2300,/0/default.jpg) | 28 | 182 | 215 puis 217–243 |
| [14](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0014.JP2/full/2300,/0/default.jpg) | 26 | 158 | 244–266 puis 267, 269–270 |

Le rattachement physique aux rubriques et la vérification des premiers et derniers mots servent à construire un corrigé séparé de la sélection. La recherche n'utilise aucun de ces rangs. La première ligne d'une fenêtre définit son vrai départ, même en cas d'omission ou d'inversion juste après. Les mots que le modèle propose sont évalués aux positions de l’édition qu’il prévoit. Il faut contrôler séparément que le mot proposé se retrouve bien dans la copie. Une même lecture de travail peut confondre deux graphies. Un point d'interrogation n'autorise aucune égalité. Le signe de coupure invisible U+00AD introduit au milieu d’un groupe à la transcription de la vue 12 a été enlevé.

## Correction vérifiable en tournant une page

Le [rapport sur l’abréviation de -m](../2026-11-18-finale-au-dessin/temoin/RAPPORT.md) donne pour la fin de la vue 9 les rangs 131, 132 et 134. Le vers 133 paraît sauté. Il se trouve en fait en tête de la vue 10. Sur cette photo, on lit dans le texte principal `Om̄ibus et morbis sic subuēt articuloꝝ`. L’édition donne [les vers 132 à 135](../2026-11-18-opcheor-paralleles/latin/vers.tsv#L133-L136). La fin en `articuloꝝ` distingue le vers 133 de l’autre ligne qui débute par `Om̄ibus`. L'ordre de la copie est donc 132, **134, 133**, 135. Le décompte ancien des 53 lignes reste celui des deux seules vues qu'il avait retenues.

Au f. 5r la petite addition du haut est exclue du corps. La comparaison des débuts de lignes signale un saut de 215 à 217. Aucun passage complet n’est inféré pour la ligne exclue. L'explication de ces variantes n'entre pas dans le calcul.

## Exigence de contrôle

Un positif exact doit retrouver la position, la lecture aux rangs prédits et la suite. Pour les leurres déplacés, prendre la première position de la suite à lecture déjà imposée, puis le premier autre mot différent sur la même ligne. Échanger les deux identifiants chiffrés en gardant les rangs de l’édition. Si la ligne ne le permet pas, passer à la position prédite suivante. Conserver la clé issue du préfixe. Le leurre mélangé permute quant à lui les identifiants dans chaque vers de l’extrait. Aucun seuil supplémentaire n’est ajusté au manuscrit.

Pour la recherche tolérante, les 18 lignes sont d'une même notice dans le témoin. La qualité de la localisation est comptée avant le jugement des répétitions. En cas de bonne localisation et de suite compatible, contrôler les lignes réellement copiées et les mots correspondants. Même si quelques essais réussissent sur un même passage, ils ne compteront que pour une vue dans la décision d'ouverture du test.
