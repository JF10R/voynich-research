# 116 · Quatre personnages, quatre couples de qualités ?

**14 décembre 2026.** Le dessin aux quatre personnages de f85r2 n’admet aucune des deux constructions testées sur ses groupes lisibles. Le panneau de f86v3 admet un cycle dans deux relevés. On trouve ce genre de résultat dans presque la moitié des mélanges de contrôle. **Aucune traduction des quatre termes n’est établie.**

[Protocole](PROTOCOLE.md) · [Témoins](ETALON.md) · [Décision avant le manuscrit](CALIBRATION.md) · [Complément décidé après le résultat](AUDIT.md) · [Méthode et reproduction](METHODS.md)

## Une question de copiste

[Le Walters W.73, f. 8r](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000017_sap.jpg) montre deux diagrammes sur un même feuillet, en Angleterre à la fin du XIIe siècle. Sur la roue du bas, le feu est chaud et sec, l’air chaud et humide, l’eau humide et froide, la terre froide et sèche. En masquant la quatrième paire et en connaissant les trois premières, il reste à associer le froid et le sec. **L’ordre de ces rapports est testable même sans savoir quel mot signifie « chaud ».**

Sur cette [image de Yale](https://collections.library.yale.edu/iiif/2/1006229/715,555,2260,2240/1220,/0/default.jpg), quatre figures entourent un visage rayonnant. La personne du haut tend la main. Celle de droite tient un objet à panse arrondie. Les quatre paragraphes s’orientent chacun de façon à se lire depuis un bord. On peut chercher le même procédé sur [le panneau de droite du second scan](https://collections.library.yale.edu/iiif/2/1006230/full/1150,/0/default.jpg), où les formes dessinées occupent les angles. Les noms de saison, d’élément et d’humeur n’ont pas servi à choisir les mots.

La règle demande deux termes voisins ou séparés d’un seul groupe, où qu’ils apparaissent dans chaque paragraphe extérieur. Les termes des paragraphes adjacents doivent former un cycle de quatre propriétés différentes. La première convention suppose une graphie stable. La seconde permet deux terminaisons communes à deux secteurs chacune, avec des radicaux stables. Elle permet, par exemple, de passer du masculin `humidus` au féminin `humida` du [texte latin](https://thedigitalwalters.org/Data/WaltersManuscripts/html/W73/description.html).

## Un contrôle positif particulièrement trompeur

Dans les [quatre extraits d’un texte castillan sur les saisons](https://filosofia.org/aut/001/secreto3.htm#kn69), les termes authentiques forment bien le cycle attendu. Mais **981 autres solutions** fonctionnent sur ces mêmes paragraphes. Même en ne présentant que les quatre groupes de trois mots où se trouvent les adjectifs, il reste cinq solutions. Le programme peut faire passer la conjonction `e` pour une propriété. L’accord de genre retrouve une seule solution pour chacun des deux ensembles latins connus, éléments et saisons.

La recherche retrouve également les **200 cycles introduits** dans des textes de contrôle aux mêmes longueurs que les secteurs du manuscrit. Quand elle doit annoncer une réponse unique en se limitant à trois secteurs, elle n’obtient que 0/400 pour les identités et 170/400 pour les accords. Un retrait ciblé laisse un faux cycle dans 89 des 100 essais par identité et 0 des 100 essais par accord. Les seuils de prédiction échouent. [Résultats historiques](resultats/01-controles/historical.csv) · [Simulations](resultats/01-controles/summary.csv)

## Les quatre personnages de f85r2

Les choix d’espaces incertains donnent 1 024 découpages en ZL, un seul en IT et huit en GC. Ils décrivent un seul dessin. **Aucun ne permet de fermer le cycle par les mots voisins**, avec ou sans accord. Dans IT, 106 des 107 groupes sont utilisables. Même si le groupe douteux de [f85r2.14](../../voynich_20261028/data/ZL3b-n.txt#L5238) peut prendre n’importe quelle valeur, les deux résultats restent impossibles dans IT.

La proximité fait une vraie différence. Dès qu’on autorise deux mots pris n’importe où dans chaque secteur, IT fournit 34 cycles d’identités et ZL autant en séparant tous les espaces douteux. Ce résultat libre ne passe pas l’épreuve prévue. [Inventaire des trois ordres possibles](resultats/02-secteurs/unrestricted.csv) · [Essai de toutes les virgules](resultats/02-secteurs/summary.csv) · [Vérification par un autre algorithme](resultats/04-verification/crosscheck.csv)

## Les quatre paires vérifiables de f86v3

Il existe un cycle de groupes proches dans IT et dans 256 des 512 découpages ZL. Dans ZL il faut séparer `daiinls,aiin` au nord. Tous les autres choix de blancs sont libres. **C’est toujours le même cycle.** Les rangs du tableau suivent ZL avec les virgules séparées. Les quatre détails de Yale ont été ouverts. Ils gardent l’orientation du scan.

| Secteur et photo | Ligne et rangs | Paire en EVA avec le mot intermédiaire | Notation GC des deux extrémités |
|---|---|---|---|
| [Nord](https://collections.library.yale.edu/iiif/2/1006230/2930,495,1040,274/full/0/default.jpg) | .6, 2 et 4 | **aiin** chcthy **ykaiin** | `am` et `9ham` |
| [Est](https://collections.library.yale.edu/iiif/2/1006230/4305,860,396,920/full/0/default.jpg) | .27, 2 et 3 | **aiin yteey** | `am` et `9kC9` |
| [Sud](https://collections.library.yale.edu/iiif/2/1006230/2915,3025,1164,568/full/0/default.jpg) | .34, 5 et 7 | **yteey** qokar **am** | `9kcc9` et `ap` |
| [Ouest](https://collections.library.yale.edu/iiif/2/1006230/2370,882,407,960/full/0/default.jpg) | .10, 9 et 11 | **ykaiin** qotaiior **am** | `9ham` et `ap` |

Au nord, on voit un faible espace avant `aiin` puis deux occurrences voisines de `ykaiin`. La paire utilise la première. À l’est et au sud, les [deux graphies distinguées par GC](resultats/04-verification/alignment.csv) divergent sur les petits traits centraux. Les scans permettent de localiser les formes sans trancher si l’écart affecte leur valeur. Au sud, IT lit `qotar` dans l’intervalle. À l’ouest, IT sépare plus tôt `ol` et `keeey` et déplace les rangs de un. Dans GC, `am` est ici la notation du groupe EVA `aiin`. Il ne faut pas mélanger les alphabets.

Aucun des 1 024 découpages GC ne donne de cycle. Même en acceptant l’égalité des deux formes de `yteey`, on ne pourrait pas conclure. En cachant un des secteurs, il reste suivant le cas de 48 à 257 réponses en ZL séparé, de 72 à 292 en IT. Le mélange au sein de chaque secteur retrouve au moins un cycle dans **557/999** essais ZL et **424/999** essais IT. Avec une permutation séparée des débuts, milieux et fins de ligne, ce sont 523 et 449. Les accords ne ferment le cycle dans aucun des découpages des deux panneaux. [Prévisions possibles](resultats/02-secteurs/panels.csv) · [Contrôle par permutation](resultats/03-ordre/summary.csv) · [Contrôle des positions de ligne](resultats/04-verification/line_ends.csv)

## Ce que la roue ne tranche pas

La règle écartée sur f85r2 exige de **répéter deux propriétés à courte distance dans chaque secteur**, sous deux conventions graphiques précises. Sur la roue supérieure du Walters, la qualité paraît une seule fois à la jonction des secteurs. Cette solution du dessinateur, le remplacement d’un terme par un synonyme, des abréviations non prévues, une autre segmentation et un autre sujet restent possibles. Même une roue parfaite laisserait les quatre noms interchangeables par rotation ou reflet. Le rapprochement de f86v3 n’autorise à écrire ni « chaud » ni « humide » au-dessus d’un groupe du manuscrit.
