# Quatre détails à examiner sur les photos de Yale

[Résultats des douze études](BILAN_FINAL.md) · [Instructions pour la planche interactive](REPRODUCTION.md) · [Générateur](planche.py)

Les images ci-dessous s’ouvrent sur les serveurs de la bibliothèque. La version interactive se construit localement avec cinq fichiers JPEG de Yale et deux relevés de Bystroushaak et RemoteFox. Ses curseurs permettent de parcourir les 17 rangs, les 17 paires et les deux vues du trou. Les caractères latins servent à noter des signes. On ne connaît pas leur prononciation.

## 1. Une fleur au milieu d’une roue

[![Roue centrale, f57v](https://collections.library.yale.edu/iiif/2/1006187/652,383,2152,2152/720,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006187/full/full/0/default.jpg)

Au [centre de f57v](https://collections.library.yale.edu/iiif/2/1006187/1500,1220,480,480/600,/0/default.jpg), un point est dessiné dans la fleur. Le deuxième anneau du relevé comporte quatre séries de 17 positions. Au rang 7, si l’on fait tourner les quatre secteurs jusqu’à les ramener au même quart, il reste **8,32° de séparation** au pivot marqué. En déplaçant le pivot de 29 pixels vers la gauche et 93 vers le bas, on peut les faire coïncider sur **0,0416°**. Pour les 17 rangs, on choisit séparément l’angle de départ et on garde le même pivot.

Cet ajustement dépend des limites attribuées aux secteurs. Une fois le quart à trouver caché, on retrouve 7, 10, 7 et 2 rangs sur 17. [Étude 100](../2026-12-14-quart-de-tour/RAPPORT.md) · [Intersections par position](../2026-12-14-quart-de-tour/resultats/02-yale/degrees-00/intersections.csv) · [Bords des quarts masqués](../2026-12-14-quart-de-tour/BORDS.md)

## 2. Deux repères à essayer sur une colonne

| [Cinquième paire, f66r](https://collections.library.yale.edu/iiif/2/1006192/134,790,348,208/full/0/default.jpg) | [Douzième paire, f66r](https://collections.library.yale.edu/iiif/2/1006192/172,1808,348,208/full/0/default.jpg) | [Note sous la colonne](https://collections.library.yale.edu/iiif/2/1006192/36,3260,270,205/full/0/default.jpg) |
|---|---|---|
| ![Paire 5](https://collections.library.yale.edu/iiif/2/1006192/134,790,348,208/356,/0/default.jpg) | ![Paire 12](https://collections.library.yale.edu/iiif/2/1006192/172,1808,348,208/356,/0/default.jpg) | ![Note de trois groupes](https://collections.library.yale.edu/iiif/2/1006192/36,3260,270,205/356,/0/default.jpg) |

La [colonne entière](https://collections.library.yale.edu/iiif/2/1006192/60,286,410,2390/full/0/default.jpg) comporte 34 signes. Pour essayer le rapprochement, admettons les deux repères de ZL et isolons la partie gauche d’un composé sur la roue. Les paires 5 et 12 doivent alors renvoyer aux rangs 10 et 17. Avec un mouvement régulier sur 17 places, on démarre au rang 6, puis on avance d’un cran. On attend donc `x` pour la première paire, qui donne `y` et `o`. On attend `k` pour la suivante, qui donne `s` et `sh`. La première entrée échoue aux quinze prédictions hors repères. En permettant le choix entre les deux signes, on sauve quatre réponses.

La lecture du dernier groupe en marge reste incertaine. Deux lecteurs IA ont proposé `deſ` et `del` en ordre inverse. Leurs erreurs sur les témoins comprennent des confusions entre `cl` et `d`. [Les 17 prédictions](../2026-12-14-roue-et-colonne/resultats/positions.csv) · [Crédits et tests](../2026-12-14-roue-et-colonne/RAPPORT.md) · [La note](../2026-12-14-petite-note-f66r/RAPPORT.md)

## 3. Ce qu’on voit au fond du trou

| [f107v, ligne 32](https://collections.library.yale.edu/iiif/2/1006263/574,1938,221,221/full/0/default.jpg) | [f106v, ligne 28](https://collections.library.yale.edu/iiif/2/1006261/572,1929,221,221/full/0/default.jpg) |
|---|---|
| ![Le trou et le tracé visible au centre](https://collections.library.yale.edu/iiif/2/1006263/574,1938,221,221/440,/0/default.jpg) | ![Le même tracé dans un groupe de la page précédente](https://collections.library.yale.edu/iiif/2/1006261/572,1929,221,221/440,/0/default.jpg) |

Comparez le petit rond et la boucle au centre des deux carrés. Le fragment apparent `od` du premier appartient très probablement à `psheody` sur le deuxième. La ligne de gauche comporte déjà une indication de lacune dans ZL. La photo du recto reste sous le seuil de contrôle. [Étude 94 et scores](../2026-12-14-trous-du-parchemin/RAPPORT.md)

## 4. Reprendre après une tige

[![f53r, deux interruptions aux lignes 6 et 7](https://collections.library.yale.edu/iiif/2/1006178/778,2465,1320,468/940,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006178/778,2465,1320,468/full/0/default.jpg)

Cherchez les deux lignes qui se terminent en `d` juste à gauche de la tige. En notant l’obstacle par une barre, la ligne 6 donne `qokod | ykchdy` et la ligne 7 donne `okod | ykchody`. On retrouve le même raccord `d+y`. Il est habituel dans les groupes et rare entre eux. Peut-on donc réunir les deux côtés ? Aucun des deux groupes complets n’est attesté dans l’apprentissage. Les autres interruptions ne montrent pas d’excès général de raccords de ce genre. [Étalonnage sur des herbiers lisibles](../2026-12-14-autour-des-tiges/ETALONNAGE.md) · [Étude 92](../2026-12-14-autour-des-tiges/RAPPORT.md)

Photographies de la Beinecke Rare Book and Manuscript Library, Yale University, MS 408. Relevés de [f57v](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f57v_prstence.tsv) et de [f66r](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f66r_sloupce.tsv) par Bystroushaak et RemoteFox. Le [manifeste](SOURCES.csv) identifie les fichiers originaux utilisés pour les calculs. Les vues à la demande peuvent être recompressées par le serveur IIIF.
