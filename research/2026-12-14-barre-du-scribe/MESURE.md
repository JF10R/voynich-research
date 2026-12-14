# Contraste apparent et jugement sur deux signes

## Inventaire arrêté avant l’évaluation

[La carte](resultats/01-signes/sites.csv) donne le bord gauche du `c` et le bord droit du `h`, avec le haut et le bas extrêmes des deux boîtes. Conserver une largeur de 36 à 85 pixels, une hauteur de 15 à 41. L’épaisseur recherchée est une largeur de trace effective sur la photographie. On ne dispose ni d’une calibration physique du dépôt d’encre, ni d’un étalon de la plume. La première page de la série C a servi à vérifier le placement des signes, et les trois détails mentionnés dans le protocole sont déjà connus.

- [60 paires de contrôle sur 10 faces](resultats/01-signes/pairs.csv), toutes sur une même ligne. La réserve visuelle de contrôle réunit des `ch` initiaux sans exigence sur le signe suivant. Les décisions de la carte et des transcriptions sont celles du [registre](resultats/01-signes/alignment.csv), avec le statut de chaque site.
- 13 comparaisons sur 6 lignes citées de deux faces, 18 sites distincts. Pour le résumé par ligne, moyenne des victoires de cette ligne, puis moyenne non pondérée de ces moyennes. Le calcul sans cadre manuel écarte deux comparaisons de f2v.3.
- 26 paires de transfert sur 22 faces, 12 bifeuillets. Huit seulement de même ligne. 58 paires de contrôle lexical sur 40 faces et 17 bifeuillets. La comparaison à ce contrôle utilise les deux proportions brutes. Chaque paire est distincte dans son propre ensemble, certains m peuvent se retrouver dans les deux séries. Conserver cette dépendance dans l'interprétation.

## Formule

Prendre l’image de Yale vérifiée sur son empreinte, en niveaux de gris à la définition du fichier. Lisser légèrement, sigma 0,65 pixel. Pour une largeur W, une hauteur H, estimer le papier P au 65e centile du cadre avec une marge de 4 pixels. Le 5e centile des gris du cadre est la référence d’encre E. Employer comme échelle S le plus grand de 20 et P−E. Pour un pixel de gris G, retenir la noirceur relative (P−G)/S, tronquée entre 0 et 1, puis retrancher 0,15, ramener les valeurs négatives à zéro et diviser par 0,85. Ainsi un trait dense d’un pixel peut compter pour un pixel entier. Pas de remise à l’échelle du dessin.

Sommer les noirceurs de 4 pixels au-dessus du cadre à 52 % de la hauteur, sur chaque colonne comprise entre 32 et 58 % de la largeur. Prendre la médiane des sommes. Les centres de pixels définissent les inclusions, bornes inférieures comprises et supérieures exclues. Conserver aussi la moyenne sur les parties latérales de 0 à 27 % et de 72 à 100 % de la largeur sur toute la hauteur comme témoin. Une différence de mesure inférieure à 0,10 pixel effectif, en valeur absolue, est une égalité. Rendre compte de l’incertitude de centrage en décalant les bornes horizontales ensemble de ±3 pixels. Ces décalages sont des vérifications de sensibilité, le verdict principal repose sur le centre prévu.

## Contrôles préalables

Sur 200 fonds synthétiques texturés avec deux arcs latéraux, contraste, position et pente variables, mesurer dans un ordre mélangé une absence de barre et des traits de 2, 4 et 6 pixels de largeur verticale effective. Exiger au moins 95 % des séries dans l’ordre strict et 95 % des cas sans barre sous un pixel. Ce contrôle teste le calcul, sa géométrie ne reproduit pas toute l’écriture.

Sur les images réelles, chaque lecteur automatique voit une fiche avec uniquement les deux arcs de chaque signe et une petite marge, au même agrandissement pour tous, en ignorant la page et la valeur supposée. Il choisit la barre apparente la plus forte au milieu ou s'abstient. La comparaison aux décisions des lecteurs est soumise aux [seuils initiaux](PROTOCOLE.md). Une égalité de la mesure sur une paire décidée vaut un demi-point. Les lecteurs R n’ont accès ni à la classe ciblée ni au partage entre les citations, le transfert et les témoins. Ne jamais s’appuyer sur le contrôle lexical pour ajuster la formule.
