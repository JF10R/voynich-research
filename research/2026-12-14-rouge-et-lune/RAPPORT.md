# 111 · Les sept étoiles rouges de f103r

**Les couleurs sont bien là. La lecture lunaire reste indécidable sur cette page.** Deux recettes donnent exactement les mêmes motifs. L’une suit les années de treize mois d’un cycle de dix-neuf ans. L’autre répartit sept marques régulièrement sur dix-neuf places. L’ordre des couleurs échoue à se prolonger sur les vingt-deux autres pages.

[Observations et écarts entre les sources](INVENTAIRE.md) · [Étude proposée](PROTOCOLE.md) · [Mesure](MESURES.md) · [Contrôle ajusté](CONTROLE.md) · [Méthode et reproduction](METHODS.md)

## Un test à faire soi-même

Sur le [recto du feuillet 103 à Yale](https://collections.library.yale.edu/iiif/2/1006254/full/full/0/default.jpg), lire les centres des étoiles de haut en bas. Les pastilles ci-dessous indiquent les centres rouges et les autres. Les positions 3 et 4 suffisent à vérifier la différence avec le cycle qui commence en bas de la page.

| Série | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f103r | 🔴 | ○ | ○ | 🔴 | ○ | 🔴 | ○ | ○ | 🔴 | ○ | ○ | 🔴 | ○ | 🔴 | ○ | ○ | 🔴 | ○ | ○ |
| Année 1 en bas | 🔴 | ○ | 🔴 | ○ | ○ | 🔴 | ○ | ○ | 🔴 | ○ | ○ | 🔴 | ○ | 🔴 | ○ | ○ | 🔴 | ○ | ○ |
| Répartition régulière | 🔴 | ○ | ○ | 🔴 | ○ | 🔴 | ○ | ○ | 🔴 | ○ | ○ | 🔴 | ○ | 🔴 | ○ | ○ | 🔴 | ○ | ○ |
| [f111v](https://collections.library.yale.edu/iiif/2/1006267/full/full/0/default.jpg) | 🔴 | ○ | 🔴 | ○ | 🔴 | ○ | 🔴 | ○ | 🔴 | ○ | 🔴 | ○ | 🔴 | ○ | 🔴 | ○ | 🔴 | ○ | 🔴 |

Le [site END, deuxième test](https://end.rito.one/solved/sky.html), a signalé le rapprochement. Je confirme ses sept positions et les cinq centres rouges de f108r. Je confirme aussi ses comptes. Avec l’année 1 en haut, trois rouges coïncident. Avec l’année 1 en bas, six. En décalant librement le départ, on obtient sept sur sept **dans les deux sens**. Pour descendre, attribuer l’année 14 au sommet. Pour monter, attribuer l’année 12 à l’étoile du bas. Les marques seules ne fixent ni l’origine, ni le sens, ni une année civile.

## Pourquoi l’accord peut être parfait

Une manière de dessiner la rangée tient en trois instructions. Partir de 16. Ajouter 7 à chaque étoile. Quand le compte atteint ou dépasse 19, mettre du rouge et retrancher 19. Cela redonne les rangs **1, 4, 6, 9, 12, 14, 17**. Le 16 est choisi après avoir vu la page. Pour comparer les deux solutions à liberté égale, on a essayé les dix-neuf départs de chaque méthode. Les [ensembles obtenus](resultats/04-temoins/orientations.csv) sont identiques. On obtient encore le même ensemble en imposant simplement que, dans toute portion du cercle, le nombre de rouges s'écarte de moins d'une unité de sa part proportionnelle.

Les [50 388 choix possibles](resultats/04-temoins/nulls.csv) de sept rouges n'ont pas tous la même vraisemblance si la personne qui peint veut les espacer. Voici le nombre de choix qui coïncident avec le cycle à origine libre, selon la règle du jeu.

| Conditions de comparaison | Correspondances exactes |
|---|---:|
| Aucune contrainte supplémentaire | 19 sur 50 388 |
| Deux rouges ne se touchent jamais sur la ligne | 19 sur 1 716 |
| La même chose sur un cercle | 19 sur 1 254 |
| Sur le cercle, un ou deux centres clairs entre chaque paire de rouges successifs | 19 sur 57 |
| Tout segment du cercle respecte la répartition proportionnelle à moins d’une unité près | 19 sur 19 |

Ces calculs conditionnels ne donnent pas la probabilité que l’auteur ait voulu dessiner un calendrier. Les contraintes d’espacement sont des explications concurrentes construites pour le test. Ni l’intention d’espacer ni le choix d’un cercle ne sont établis. Le fait de pouvoir [retrouver cinq couleurs cachées ensemble dans 10 283 cas sur 11 628](resultats/04-temoins/masking.csv) vaut exactement autant pour les deux explications.

## Le contrôle sur un véritable calendrier

La liste 3, 6, 8, 11, 14, 17, 19 est celle que donne [l’Observatoire naval des États-Unis pour le calendrier hébraïque actuel](https://aa.usno.navy.mil/faq/jewish). Un témoin chrétien montre pourquoi il faut préciser la convention. Dans la [table pascale de Denys le Petit](https://www.ccel.org/ccel/pearse/morefathers/files/dionysius_exiguus_easter_01.htm), on peut suivre les intervalles entre deux quatorzièmes jours de la lune pascale. Le 25 mars 533 et le 13 avril 534 sont séparés de 384 jours. C’est un long intervalle. Il part du deuxième rang et arrive au troisième, selon la numérotation expliquée par [Bède](https://www.uecf.net/books/bede-on-the-nature-of-things/chapter4.html).

Pour les [deux cycles de 532 à 570](resultats/04-temoins/denys.csv), les longs intervalles arrivent bien aux sept rangs annoncés. Les dates de départ et les baisses de l’épacte, le nombre utilisé dans le calcul de l’âge lunaire, donnent d’autres listes. Toutes admettent la même construction régulière à une rotation près. On ne peut donc déduire de la seule disposition ni une tradition particulière ni une langue.

## Que se passe-t-il après f103r ?

Les [23 photographies](resultats/01-sources/images.csv) donnent 324 étoiles, dont une petite compagne. Pour les 304 principales qui restent après les 19 de f103r, voici le nombre de centres dont il faudrait changer la couleur.

| Règle | Changements nécessaires |
|---|---:|
| Poursuivre le cycle dans l’ordre actuel, sans tenir compte du feuilletage manquant | 160 |
| Reprendre à la meilleure position possible après la lacune | 149 |
| Recommencer exactement comme f103r sur chaque page | 166 |
| Choisir librement l’origine et le sens sur chaque page | 98 |
| Alterner rouge et clair, avec première couleur libre par page | 24 |

**Aucune des 22 autres pages** ne correspond exactement au cycle, même à départ libre. L’alternance en retrouve 17 entières. Aucune des 268 fenêtres de 19 marques qui évitent f103r et la lacune ne reproduit le cycle. Trois fenêtres supplémentaires qui chevauchent f103r passent, toutes réutilisent au moins 15 de ses 19 centres. Le résultat reste négatif [avec la petite compagne, en s’en tenant aux commentaires de ZL ou en classant les pixels](resultats/05-report/summary.csv). Les mêmes tests retrouvent [les cycles effectivement injectés](resultats/05-report/controls.csv).

Ce résultat écarte la reprise exacte de ce code de couleurs d’une page à l’autre. Il laisse ouverte la possibilité d'un emploi isolé sur f103r. Pour aller plus loin, il faudrait annoncer une correspondance avec un autre élément dont la valeur est connue indépendamment, par exemple les dates dans une table lisible. Ces décomptes ne livrent aucune lecture du texte.
