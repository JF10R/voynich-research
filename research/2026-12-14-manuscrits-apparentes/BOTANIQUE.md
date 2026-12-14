# Deux dessins pour en prédire deux autres

**On retrouve souvent la bonne suite entre deux herbiers dont on connaît la parenté. Aucune des 64 propositions faites sur les rectos du Voynich n'a prédit les deux versos.** Cela élimine les propositions retenues au critère choisi. Ce constat ne permet pas d'exclure un herbier absent du corpus, un modèle réorganisé, des plantes transformées ni une copie où le texte aurait circulé sans les images.

[Plan initial](PROTOCOLE.md) · [Réglages sur les témoins](CHOIX.md) · [Liste avant les versos](VERROU.md) · [Toutes les prédictions et tous les rangs](resultats-complets/recherche/observed.csv) · [Brassages](resultats-complets/recherche/test.json)

## Deux réussites dont on peut vérifier les détails

1. À Naples, les positions gauche et droite du feuillet 44 et celles du feuillet 45 correspondent à quatre images du Morgan M.652, du bas de 70r à 72r. Les numéros 144–147 du [répertoire de Purdue](https://tulip.hort.purdue.edu/herbalimages/search.php) ont servi à évaluer la réponse. Seules les deux images de gauche servaient à choisir une série. Les deux images de droite arrivent en tête au contrôle. Comparer les bouquets rouges de [Naples 44, droite](https://tulip.hort.purdue.edu/herbalimages/data/images/nap_44r.jpg) et [New York 71r](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_71r.jpg), puis la tige verticale entourée de feuilles rondes sur [Naples 45, droite](https://tulip.hort.purdue.edu/herbalimages/data/images/nap_45r.jpg) et [New York 72r](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_72r.jpg).
2. Avec les plantes 9 et 11 de l'herbier de Florence, le calcul choisit à Oxford la suite 9–12. Les deux plantes cachées, 10 et 12, arrivent au premier rang. La n° 12 est particulièrement reconnaissable. Les branches dessinent un V et les deux racines une double torsade. [Florence, vue 22](https://improntedigitali.unifi.it/iiif-server/dd6f00bf-1a16-402d-ad14-51796fd6af7e/full/560,/0/default.jpg) · [Oxford, Canon. Misc. 408, 5v](https://iiif.bodleian.ox.ac.uk/iiif/image/d285ca4a-0085-4e8f-9482-e5e882b4d5be/full/512,/0/default.jpg)

| Requête vers un témoin connu | Suites sans recouvrement, choisies par concordance | Localisation exacte | Localisation exacte et quatre rangs dans le dixième de tête | Faux prolongements franchissant les quatre seuils |
|---|---:|---:|---:|---:|
| [Vienne vers New York, développement](resultats-complets/pilot-summary.csv) | 12 | 11 | 9 | 0 / 132 |
| [Naples vers New York ou Vienne](resultats-complets/reserved.csv) | 13 | 10 | 10 | 2 / 156 |
| [Florence vers Oxford](resultats-complets/transfer.csv) | 15 | 14 | 14 | 1 / 210 |

À Naples, 9 des 11 suites sans numéro commun avec le développement réussissent. Pour Florence et Oxford, deux lectures IA de chaque série s'accordent sur un numéro sans marque de doute dans respectivement 95 des 96 vues et 85 des 95 vues. Les premières planches et le voisinage 70–74 ont été retirés des requêtes. Dans chacune des deux évaluations après développement, aucun des 999 brassages de paires n'atteint le résultat observé.

Il s'agit de suites déjà présentes dans l'ordre dans au moins un témoin. La méthode n'identifie pas à quelle fréquence une copie conserve quatre sujets voisins. Une planche avec une seule plante, un fond uniforme et une composition très proche est favorable à l'essai. Les noms d'espèces, les numéros et les rubriques n'entrent pas comme champs dans le classement, mais des caractères et chiffres photographiés restent visibles par le modèle. L'historique d'entraînement du modèle ne permet pas d'exclure qu'il ait vu certains fac-similés.

**Unité non transférable.** Le [Bodl. 130, 2v](https://iiif.bodleian.ox.ac.uk/iiif/image/a9b40f49-3710-4a9b-8d8b-334970d10de7/full/512,/0/default.jpg) paraît vide avec une plante visible par transparence. Sur les six premières faces examinées du [Wellcome MS.573](https://wellcomecollection.org/works/dbdy7m9q), la [6v](https://iiif.wellcomecollection.org/image/b19646045_ms_573_0016.JP2/full/560,/0/default.jpg) ne porte qu'un texte et la [7v](https://iiif.wellcomecollection.org/image/b19646045_ms_573_0018.JP2/full/560,/0/default.jpg) contient deux cadres, l'un avec un serpent et l'autre avec une plante. Une face n'est pas automatiquement une illustration d'un même cycle botanique. Nous avons renoncé à ce contrôle par pages du Pseudo-Apulée. Les 144 faces Bodl. 130 restent dans la recherche par **faces** comme prévu.

## Les feuillets du Voynich

La reliure actuelle peut séparer les deux moitiés d'une même grande feuille. [Layfield et Davis, paragraphes 7–10](https://journals.openedition.org/digitalmedievalist/2331), reprenant Pelling, donnent le cas des pétales bleus. L'agrandissement permet de vérifier directement le bord intérieur droit de [f33v](https://collections.library.yale.edu/iiif/2/1006139/2221,0,650,1050/full/0/default.jpg) et le bord intérieur gauche de [f40r](https://collections.library.yale.edu/iiif/2/1006152/0,0,650,1050/full/0/default.jpg). Deux fragments de contours colorés se prolongent de l'autre côté du pli. Cet indice matériel justifie de tester l'unité physique sans imposer un ordre de lecture.

Le moteur a classé 2 052 images candidates de huit livres dans [1 952 fenêtres](resultats-complets/recherche/libraries.csv). À Yale, des 109 faces botaniques du début du volume, 104 appartiennent à 26 feuilles complètes. Le premier et le troisième dessin de chaque série sont les rectos. Un choix est fixé par paire. Les deux autres dessins représentent les deux versos à prédire. **Les photographies de Yale étaient connues du projet.** La séparation concerne les descripteurs utilisés pour choisir les prédictions. Les deux versos se contrôlent une fois le choix [enregistré](resultats-complets/recherche/locked.csv).

| Ordre | Paires | Deux rectos passent | Verso 1 passe | Verso 2 passe | Les quatre passent |
|---|---:|---:|---:|---:|---:|
| Deux feuillets d'une même feuille pliée | 26 | 26 | 4 | 0 | 0 |
| Deux feuillets consécutifs du même cahier | 44 | 43 | 11 | 1 | 0 |
| Sans compter deux fois les six paires communes | **64** | **63** | **13** | **1** | **0** |

Les colonnes des versos comptent séparément les résultats pour chaque position. Les 64 paires partagent des pages. Il serait erroné de les traiter comme 64 essais indépendants. La première exécution de vérification a été bloquée par l'assertion d'effectif pendant la fin du calcul des descripteurs. On a attendu les 52 versos et repris à code et choix inchangés.

**Exemple.** Avec [f33r](https://collections.library.yale.edu/iiif/2/1006138/full/880,/0/default.jpg) et [f40r](https://collections.library.yale.edu/iiif/2/1006152/full/880,/0/default.jpg), le moteur retient [5v](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_5v.jpg) et [6v](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_6v.jpg) du M.652, rangs 4 et 1 sur 450. À la vue des originaux, le deuxième montre deux formes en touffes alors que f40r porte une grande fleur bleue sur une seule tige principale. [f33v](https://collections.library.yale.edu/iiif/2/1006139/full/880,/0/default.jpg) et [f40v](https://collections.library.yale.edu/iiif/2/1006153/full/880,/0/default.jpg) classent les correspondants prévus [6r](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_6r.jpg) et [7r](https://tulip.hort.purdue.edu/herbalimages/data/images/m652_7r.jpg) aux rangs 82 et 89. La limite était 45.

À main attribuée et cahier fixés, quatre feuilles ne peuvent être échangées. Dans l'ordre physique, **aucun** des 19 999 brassages n'a trouvé une seule réussite. Ce contrôle n'a donc aucune capacité à distinguer le zéro observé d'un zéro banal. Dans l'ordre actuel, le nombre moyen de réussites après brassage est 0,755 et 7 576 tirages donnent zéro. Une probabilité unilatérale de 1 pour l'excès de réussites n'est pas une probabilité de 100 % que l'hypothèse soit fausse.

## Un autre choix aurait-il mieux marché ?

[Diagnostic rétrospectif](AUDIT-AVANT.md). En autorisant **après observation** les 124 928 rapprochements possibles, 1 210 passent les deux critères sur les rectos. [Huit](resultats-complets/audit/hits.csv) passent aussi sur les deux versos. Sur les 248 832 réaffectations autorisées, 198 860 font au moins aussi bien, soit 79,9 %. La moyenne est 8,92. Même le meilleur maximum de rang relatif, 21 sur 383, est égalé ou dépassé en qualité dans la moitié des réaffectations. [Distribution exacte](resultats-complets/audit/test.json)

| Cas | Feuillets Yale | Ce qu'on voit au contrôle des quatre paires de dessins |
|---|---|---|
| S01 | 39 et 40 | [39r](https://collections.library.yale.edu/iiif/2/1006150/full/900,/0/default.jpg) présente une rangée de tiges sur une longue base horizontale. [Vienne 136r](https://tulip.hort.purdue.edu/herbalimages/data/images/jac_136r.jpg) montre une touffe unique. Les feuilles étagées suivantes se ressemblent davantage mais les deux terminaisons bleues de 39v manquent à Vienne. |
| S02 | 41 et 42 | Les deux renflements rouges sous les feuilles dentelées de 41v et la grande feuille isolée en haut de 42r ne se retrouvent pas dans les silhouettes ramifiées de Vienne. |
| S03 | 42 et 43 | 42v porte une rosette compacte. La candidate a quelques traits longs et espacés. Sur 43r, plusieurs tiges se partagent un réseau rouge, face à un axe principal unique. |
| S04 | 14 et 15 | Comparables par la hauteur des plantes. La grande base rouge à pointes latérales de 14v et les grands lobes sur 15v divergent des dessins de Naples. |
| S05 | 6 et 7 | Des silhouettes étoilées existent dans la deuxième paire. Aux positions 3 et 4, les deux bulbes foncés et renflés de Naples manquent à Yale. |
| S06 | 10 et 11 | La dernière figure de Naples est une fourche terminée par deux masses pointues. Sur 11v, un seul ensemble ovoïde mêle éléments verts et orangés. |
| S07 | 3 et 4 | La longue base coudée et segmentée de 3v ne se retrouve pas dans les ramifications d'Oxford. Deux renflements superposés à la base de 4v manquent à Oxford. |
| S08 | 2 et 7 | Le grand disque vert échancré de 2v contraste avec le long axe recourbé et les feuilles séparées de Naples. |

Il s'agit de lectures visuelles après sélection. Elles motivent la prudence sur un rapprochement particulier. Elles ne remplacent pas le calcul sur tous les candidats.

## Deux rapprochements publiés, vérifiés séparément

- [Pelling, à propos du travail de Beasley](https://ciphermysteries.com/2025/02/02/bryce-beasley-alchemical-herbals-and-voynich-herbal-a), a discuté la base aux petites formes claires sinueuses de [f49r](https://collections.library.yale.edu/iiif/2/1006170/430,3120,2190,530/1100,/0/default.jpg) et le numéro 74 des herbiers alchimiques. À [Oxford 33v](https://iiif.bodleian.ox.ac.uk/iiif/image/9b8fbe71-1c21-4c7d-9208-7a8dea2e3d85/full/512,/0/default.jpg) et [Florence, vue 84](https://improntedigitali.unifi.it/iiif-server/560cc655-dab2-467e-bd65-c63bca89a87f/full/560,/0/default.jpg), les parties souterraines sont fines et ramifiées. La description IIIF d'Oxford mentionne des têtes d'oiseaux. La petite image ne permet pas de les attester indépendamment. À la page suivante, [Oxford 34r](https://iiif.bodleian.ox.ac.uk/iiif/image/8cf4cc27-3b74-491c-9cf1-3b4e98333c5e/full/512,/0/default.jpg) et [Florence, vue 85](https://improntedigitali.unifi.it/iiif-server/318ff031-b489-49bc-8299-5e864bf20d4e/full/560,/0/default.jpg) ont une corolle pendante et une racine en S. [f49v](https://collections.library.yale.edu/iiif/2/1006171/full/900,/0/default.jpg) a une fleur dressée, deux feuilles recourbées et une base arrondie. Aucun prolongement visuel spécifique n'est confirmé.
- Dans [la comparaison rapportée par Zandbergen à propos de Touwaide](https://stephenbax.net/?p=1814), la disposition des feuilles de [f2r](https://collections.library.yale.edu/iiif/2/1006078/full/900,/0/default.jpg) évoque la plante gauche de [Sloane 4016, 81r](https://bl.digirati.io/images/ark:/81055/vdc_100165751215.0x0000a3/full/769,1024/0/default.jpg). Londres possède aussi un autre dessin à droite. Ni celui-ci ni la plante à grande racine bifide de [81v](https://bl.digirati.io/images/ark:/81055/vdc_100165751215.0x0000a4/full/769,1024/0/default.jpg) ne reprennent le disque de [f2v](https://collections.library.yale.edu/iiif/2/1006079/full/900,/0/default.jpg). La comparaison avec le latin 6823 de Paris reste non vérifiée ici, l'accès au fac-similé ayant échoué.

Ces exemples n'établissent ni l'espèce botanique dessinée ni la lecture d'une légende.
