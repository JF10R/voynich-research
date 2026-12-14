# 94 · Deux signes dans un trou, une seule occurrence d'encre

**Sur la photo de f107v, le centre du trou laisse voir un fragment du premier groupe de f106v.28.** À gauche, cherchez le petit rond et le trait à boucle dans le disque entre les mots. À droite, retrouvez-les à l'intérieur de la suite transcrite `psheody`.

| [Ouverture sur f107v.32](../../voynich_20261028/data/ZL3b-n.txt#L7428) | [Emplacement sur f106v.28](../../voynich_20261028/data/ZL3b-n.txt#L7255) |
|---|---|
| [![Trou avec deux traits visibles au fond, Yale](https://collections.library.yale.edu/iiif/2/1006263/574,1938,221,221/400,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006263/574,1938,221,221/full/0/default.jpg) | [![Groupe sur le verso précédent, Yale](https://collections.library.yale.edu/iiif/2/1006261/572,1929,221,221/400,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006261/572,1929,221,221/full/0/default.jpg) |

La transcription ZL de la ligne du trou comporte déjà `tay<!gap>.oaiin`. Le fragment apparemment `od` n'y est pas ajouté. La prudence concerne notamment les jeux d'images pour la reconnaissance de signes. Un programme qui découperait chaque fragment visible pourrait créer une occurrence à tort.

## Quel degré de confiance ?

L'ouverture et ses pages voisines avaient été aperçues avant de [fixer le test](PROTOCOLE.md). En insérant des ouvertures simulées dont on connaît l'origine, on retrouve 100/100 localisations de chaque côté. En retirant la bonne page, le critère accepte à tort un recto et aucun verso sur les mêmes 200 essais. Les images simulées simplifient l'ombre et le relief. [Témoins](resultats/01-controle/gates.json).

- **Verso.** Dans la fenêtre de comparaison de chaque page du cahier, le score de ressemblance des tracés atteint 0,92675 aux coordonnées (682, 2039) sur f106v. L'écart au meilleur concurrent éloigné de la recherche locale est de 0,29561. Sur toute la même page hors de la fenêtre, le meilleur score est 0,69584. Deux changements de masque et de fond placent le maximum au même pixel. [Scores](resultats/02-observe/scores.csv).
- **Recto.** [Le trou de f107r](https://collections.library.yale.edu/iiif/2/1006262/2008,1973,221,221/full/0/default.jpg) donne en tête [f108r](https://collections.library.yale.edu/iiif/2/1006264/2001,1981,221,221/full/0/default.jpg), mais 0,78234 est inférieur au minimum 0,80. Le disque plus étroit monte à 0,95079. Le verdict principal reste l'abstention. [Décisions](resultats/02-observe/decision.json).
- **Autre séance.** La [prédiction d'un changement](SECONDE-VUE.md) échoue. Les corrélations du centre d'une même face entre les images de Yale et le [Voyager de Jason Davies](https://www.jasondavies.com/voynich/f107v/#0.38221/0.55348/0.05199/0.02987) atteignent 0,948 au verso et 0,877 au recto après recalage sur l'extérieur. Cette stabilité n'est pas une localisation indépendante du texte inférieur. [Détail](resultats/03-voyager/checks.json).

### Autres défauts revus sur les photos

[À f89r2](https://collections.library.yale.edu/iiif/2/1006233/6020,1540,960,550/full/0/default.jpg), une fente horizontale bordée de petits trous alignés se trouve devant une reprise du texte. [La ligne 13](../../voynich_20261028/data/ZL3b-n.txt#L5839) porte une indication de déchirure entre `okey` et `okeeol`. [À f99r](https://collections.library.yale.edu/iiif/2/1006246/340,550,1380,650/full/0/default.jpg), une ouverture sombre effilée et une série de petits trous séparent les groupes près de deux racines. [La ligne 15](../../voynich_20261028/data/ZL3b-n.txt#L6254) signale le blanc. On ne date ni ces dommages ni d'éventuelles réparations.

Photos de la Beinecke Rare Book and Manuscript Library, Yale University. Cette observation concerne la superposition physique à la prise de vue. Elle ne détermine ni l'ordre ancien des feuillets ni la langue.

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
