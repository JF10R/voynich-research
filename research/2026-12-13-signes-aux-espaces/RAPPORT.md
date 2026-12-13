# Étude 86 · Une lettre entre deux groupes ou cinq choix de signes ?

**Deux hypothèses de lecture, aucune traduction.** Si chaque choix entre variantes donne un bit, les codes observés débordent un alphabet simple de 26 lettres. Si chaque jonction donne une lettre, on peut borner le nombre d’alternances du message quelle que soit la clé. Le cas le plus contraignant contredit tous les extraits comparés. L’essai n’exclut pas un texte inconnu.

[Plan](PROTOCOLE.md) · [Lecteur](LECTURE.md) · [Fréquences](FREQUENCES.md) · [Vérifications ajoutées](SUITES.md) · [Corrections](CORRECTIONS.md) · [Methods](METHODS.md) · [Reproduction](../2026-12-13-coupures-obligatoires/REPRODUCTION.md) · [Bilan final](../2026-12-13-coupures-obligatoires/BILAN_FINAL.md)

## Un exemple vérifiable

![Lignes de f75r dont celle qui répète cinq groupes, Yale MS 408](https://collections.library.yale.edu/iiif/2/1006208/368,2620,1392,209/full/0/default.jpg)

Sur la ligne du milieu de ce [détail de Yale, vue 1006208](https://collections.library.yale.edu/iiif/2/1006208/368,2620,1392,209/full/0/default.jpg), les deux éditions donnent la même suite de six groupes pour [ZL, f75r.38](../../voynich_20261028/data/ZL3b-n.txt#L4021) et [IT, même ligne](../../voynich_20261028/data/IT2a-n.txt#L2563).

`qokeedy.qokeedy.qokedy.qokedy.qokeedy.ldy`

En prenant la dernière unité du groupe gauche et la première du suivant, il reste `y|q  y|q  y|q  y|q  y|l`. Sous une clé fixe qui donne exactement une lettre à chaque paire, les quatre premières lettres sont obligatoirement identiques. La cinquième peut les rejoindre. Le scan montre la répétition. La lecture des détails intérieurs est plus incertaine. Les lettres EVA servent d’identifiants.

Dans 190 documents normalisés, un tel fragment de cinq lettres est compatible avec [876 départs en lecture directe et 876 dans le sens inverse](extraits/matches.csv), soit [1 521 positions distinctes](orientations/mixed.csv) sur 20 061 130. La répétition seule ne choisit ni le livre, ni la position, ni le mot. Une suite plus longue avec une clé commune expose davantage de contraintes.

## Les hypothèses définies avant la mesure

1. **Jonctions, J.** Une lettre claire par espace transcrit, toujours la même pour une paire donnée dans une catégorie de Currier. Plusieurs paires peuvent donner une même lettre. Le milieu des groupes n’est pas lu. La dépendance entre voisins a été décrite notamment par [Currier](https://www.voynich.nu/extra/curr_main.html) et [Emma May Smith et Marco Ponzi](https://agnosticvoynich.wordpress.com/wp-content/uploads/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf). Nous testons une conséquence plus exigeante. Cette lecture n’est pas attribuée à ces auteurs.
2. **Variantes, V.** Les alternances `k/t`, `d/s` et `ch/sh` fournissent des choix binaires, lus seuls par blocs de cinq dans chaque ligne. Les signes composés restent entiers. On examine 40 conventions de polarité, sens et décalage. Une variante secondaire, R, laisse les blocs continuer entre lignes successives sur la même page, sous la même main, sans traverser de lacune.

On utilise les lignes P0 complètes sans interruption par une image, avec catégorie A ou B et main connues. Les [26 bifeuillets d’ajustement et 22 d’évaluation](../2026-12-12-initiales-masquees/resultats/01-inventaire/split.json) ont déjà servi dans le projet. Les transcriptions ZL et IT décrivent le même manuscrit. Les résultats principaux portent sur les unités composées. Les erreurs sur les signes, les espaces et les attributions de main peuvent se propager.

## Les essais sur des textes connus

Des passages de [quatre livres](LECTURE.md) ont été chiffrés en préservant le nombre de jonctions par ligne ou les positions des familles de variantes. On a réextrait les symboles et vérifié le texte avec la vraie clé. Les témoins ne reproduisent pas la main d’un scribe. Le lecteur qui ignore la clé apprend sur la première tranche du livre, puis applique sa table à la seconde. Il faut au moins 90 % des lettres correctes, au plus 3,60 bits par cinquième lettre et un gain d’au moins 2 bits sur cinq mélanges. Une erreur ou une position inconnue compte. Le protocole exige que les livres d’une même condition passent ensemble, sans alerte sur les leurres.

| Épreuve | Réussites individuelles | Passages intégralement retrouvés |
|---|---:|---:|
| J, 22, 48 ou 96 paires | 45 / 48 | 18 / 48 |
| R, 22 ou 32 codes | 32 / 32 | 18 / 32 |
| Contrôle supplémentaire aux fréquences proches du manuscrit | 15 / 32 | 1 / 32 |

Les [80 premières clés](etalonnage/positives.csv) réutilisent [24 paires d’extraits](etalonnage/materials.csv). Les trois échecs concernent J sur les petites séquences ZL-A à 96 paires. [30 conditions sur 32](etalonnage/decisions.csv) passent le critère collectif. Aucun franchissement des seuils pour les [80 permutations des messages chiffrés](etalonnage/scrambles.csv) et les [28 autres essais négatifs](etalonnage/negatives.csv), incluant des imitations par copie et le texte de Timm et Schinner. Ces essais ne sont pas indépendants entre eux.

Le profil des leurres montrait davantage de paires différentes et plus de concentration que le premier étalonnage. Le [contrôle supplémentaire](FREQUENCES.md), décidé après ce constat et avant le transfert, réemploie les mêmes livres et tente d’approcher les fréquences observées. [Aucun des 32 leurres associés ne passe](frequences/profiles.csv). Seules les conditions J sur IT-B dans les deux langues et IT-A en italien passent tous leurs positifs de ce contrôle. Le retrait des fins de fichiers fait ensuite tomber IT-A en italien à un livre sur deux. **La réussite sur le banc initial surestime ici la capacité du lecteur.**

Sur [les 12 essais de lecture du manuscrit](manuscrit/transfer.csv), le meilleur coût est de 6,216 bits et le meilleur gain de 0,621 bit, arrondis et pris séparément. Aucun ne satisfait un seul des deux seuils. Les conditions fragiles ne valent que comme diagnostics. Même en IT-B, l’échec d’un solveur approché ne prouve pas l’absence d’une clé. La lecture V ligne par ligne ne fournit au plus qu’une cinquième position par lot pour le modèle. Seules IT-A et IT-B ont assez de positions en R pour le transfert.

## Ce que l’on peut démontrer pour J

Séparons les lettres normalisées en deux classes, `aeiou` et les autres. Une fonction fixe des paires vers les lettres attribue nécessairement une couleur fixe à chacune des paires. Deux paires voisines changent de couleur seulement si leurs sommets sont de part et d’autre d’une coupe du graphe. Le nombre total de changements ne peut dépasser la plus grande coupe possible. On ne compte rien entre deux lignes. Retourner une ligne déjà extraite conserve ses changements.

Voici les [bornes vérifiées en nombres entiers](manuscrit/proofs) et les [comparaisons](comparaison/bounds.csv) sur le corpus initial. Le témoin est un nombre réalisable. Le plafond est un majorant démontré. L’écart interdit d’appeler le plafond un optimum exact. Les blocs fixes sont disjoints dans chaque document. Les fenêtres glissantes couvrent tous les départs possibles et se recouvrent. Une fenêtre retenue satisfait une condition nécessaire qui peut être très faible.

| Version | Lettres produites | Témoin à plafond | Blocs fixes retenus | Fenêtres retenues | Minimum observé sur les fenêtres |
|---|---:|---:|---:|---:|---:|
| ZL-A | 2 512 | 1 213 à 1 242 | 33 / 7 891 | 84 659 / 19 591 944 | 1 103 |
| ZL-B | 7 180 | 3 631 à 3 648 | 0 / 2 697 | 0 / 18 783 191 | 3 715 |
| IT-A | 5 921 | 2 830 à 2 871 | 0 / 3 289 | 0 / 18 991 221 | 2 872 |
| IT-B | 18 192 | 9 247 à 9 259 | 0 / 1 019 | 0 / 17 243 092 | 10 020 |

Pour [IT-B](manuscrit/proofs/J-IT-B-all-J.json) l’écart est d’au moins 761 changements. Remplacer une lettre de sortie peut en corriger au plus deux. Il faudrait donc au moins 381 substitutions ponctuelles à positions fixes pour lever cette seule contradiction. Ce calcul ne compte ni les erreurs de transcription ni les décalages dus à une insertion. Même en déplaçant les 2 137 frontières entre lignes, le minimum continu de 11 423 changements en laisse au moins 9 286, encore 27 au-dessus du plafond commun.

**Fragilité.** En IT-A l’écart initial est de un. En donnant à chaque main une clé distincte, les plafonds de ZL-B et IT-A remontent à 3 771 et 2 929, laissant 6 439 et 11 226 fenêtres. IT-B monte à 9 425, toujours insuffisant à positions fixes. Sur le seul lot d’évaluation IT-B, 31 fenêtres sur 18 964 341 passent la borne initiale. Il serait donc faux de parler d’une exclusion uniforme sur les deux lots. En caractères EVA littéraux les plafonds deviennent 1 195, 3 618, 2 769 et 9 193, dans l’ordre du tableau.

### Une correction des textes de comparaison

Après examen des minima, les [diagnostics](SUITES.md) ont retiré [151 633 lettres de fins de douze fichiers Gutenberg](notices/prefixes.csv). Sur les 84 659 fenêtres de ZL-A, 80 055 empiétaient sur ces fins. Les 4 604 restantes se trouvent toutes dans le premier livre de Pline, qui comporte des listes. Les [nouveaux minima](notices/bounds.csv) sont 1 103, 3 842, 2 902 et 10 246. En IT-B, aucune des 17 091 459 fenêtres ne survit, et le lot d’évaluation n’a plus de survivant. Même en déplaçant les coupures, il reste au moins 11 667 − 2 137 = 9 530 changements contre 9 425 avec une clé par main. Les [quatre références techniques et culinaires](notices/margins.csv) ne passent aucune des quatre comparaisons J globales.

Ce diagnostic ne purge pas les préfaces, listes ou citations. La [duplication du fichier de Dante](../../voynich_phase2/SOURCES_AND_LIMITS.json#L13), déjà connue ailleurs dans le projet, demeure dans le panel hérité avant le retrait standard des 400 premiers mots normalisés. Les [six contrôles de transfert en italien refaits](notices/transfer.csv) ne donnent aucune lecture. Ces comparaisons ne constituent ni une estimation de probabilité ni un échantillonnage représentatif de deux langues.

## Ce que l’on peut démontrer pour les cinq bits

Une table ayant un code de cinq bits par lettre de l’alphabet clair ne peut employer davantage de codes distincts que de lettres. La somme des effectifs des codes les plus rares en excès borne les blocs qu’il faudrait changer. Les minima [sur les 40 conventions](manuscrit/histograms.csv) sont pris séparément pour chaque colonne sur les deux lots réunis.

| Version | Codes V au minimum | Blocs V à changer pour 22 / 26 lettres | Codes R au minimum | Blocs R à changer pour 22 / 26 lettres |
|---|---:|---:|---:|---:|
| ZL-A | 29 | 11 / 4 | 30 | 24 / 10 |
| ZL-B | 32 | 45 / 17 | 32 | 66 / 30 |
| IT-A | 32 | 31 / 14 | 32 | 107 / 46 |
| IT-B | 32 | 113 / 43 | 32 | 289 / 120 |

Ce rejet vise l’alphabet simple, une polarité et une synchronisation fixes. Sur l’évaluation ZL-A seule, une convention V redescend à 22 codes. Une insertion peut déplacer tout le reste. Si plusieurs codes donnent la même lettre, l’argument de capacité tombe. En autorisant ces homophones en IT-B, les 40 lectures R dépassent encore le plafond des changements pour tous les extraits du panel, avec un écart minimal de 174. En V, 36 des 40 conventions laissent au moins une fenêtre. Les lignes courtes enlèvent beaucoup de force à ce test.

## Une même table pour un passage suivi

Les comparaisons globales rangent le lot d’apprentissage puis le lot d’évaluation à la suite. Elles ne reconstituent pas un passage continu du manuscrit. D’où un [contrôle local ajouté après les premiers résultats](SUITES.md). Chercher un extrait littéral dans les 190 références en imposant seulement que les mêmes codes donnent les mêmes lettres. Chaque ligne peut se retourner séparément, avec une seule table commune. Les comptages de [répétitions de longueur deux à quatre](extraits/repeats.csv) seuls ne suffisaient à éliminer aucun cas.

| Plus longue suite J retenue | Jonctions | Positions compatibles avec une clé par ligne | Avec une clé commune |
|---|---:|---:|---:|
| ZL-A, f3r.1–11 | 41 | 117 505 | 0 |
| ZL-B, f76v.9–18 | 81 | 0 | 0 |
| IT-A, f58r.1–41 | 326 | 0 | 0 |
| IT-B, f111r.1–50 | 523 | 0 | 0 |
| Jonctions identiques A, f99r.42–44 | 28 | 655 | 0 |
| Jonctions identiques B, f107v.14–20 | 59 | 0 | 0 |

[Suites](extraits/runs.csv) · [Recherche exacte](extraits/matches.csv) · [Orientations par ligne](orientations/mixed.csv). Les 324 configurations globales J, V et R n’ont pas non plus de correspondance exacte avec une table commune. Le contrôle des sens a retrouvé les [84 positions connues de Celse et d’Artusi](localisation/plants.csv) dans une recherche limitée à ces deux livres. 72 étaient uniques. 12 redistributions ont encore des correspondances, dont une à son emplacement de départ. Une compatibilité courte ne vaut donc pas identification.

**Décision.** Rejeter les mécanismes simples dans le périmètre ci-dessus. Aucun résultat ne démontre une langue, un texte sans sens ou une traduction. Les [421 fichiers de résultats](REPLAY.json) ont été reproduits à l’identique. Les contrôles des [certificats](verify.py) et des [résultats annoncés](audit.py) sont distincts de la recherche numérique.
