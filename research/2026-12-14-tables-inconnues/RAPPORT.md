# 106 · Ce qu’il faut pour écrire 917 lignes avec trois tables

**Un seul jeu de trois tables exige exactement 600 entrées pour respecter tous les espaces des 917 lignes concordantes.** On peut les répartir en 200, 200 et 200. Si chaque table est limitée à 138 entrées, rétablir 266 séparations suffit et moins de 265 est impossible. C'est un résultat sur les chaînes écrites. Les tables construites n’attribuent de valeur à aucune lettre.

La question vient d’une hypothèse concrète de travail du scribe. Il pourrait écrire un groupe en prenant une graphie entière dans une table U, ou bien en accolant une entrée P et une entrée S. Les trois tables sont entièrement inconnues. On les autorise à contenir toutes les chaînes non vides, sans longueur maximale. On autorise même les coupures au milieu d'un signe composé en EVA. Chaque groupe peut avoir plusieurs réalisations. Ces libertés rendent le rejet plus difficile.

Les capacités s’inspirent de [Naibbe, une construction moderne de Michael Greshko](https://www.michaelgreshko.com/naibbe-cipher), avec six tables de 23 lettres par rôle. Sa [table publiée](../../voynich_20261028/controls/references/naibbe_tables.csv) comporte 137 graphies distinctes pour U, 138 pour P et 138 pour S. Il dispose aussi de mécanismes de tirage et de réutilisation. Une solution à notre question plus large ne valide pas sa proposition. La question diffère de celle de la [phase 47](../../voynich_phase47/RAPPORT.md), qui fixait le contenu des tables et laissait libres les espaces.

## L’importance des formes rares

Les deux transcriptions ZL et IT produisent la même suite de groupes sur ces 917 lignes simples P0, réparties sur 165 vues. Elles ne sont pas des témoins indépendants. Les textes ont déjà servi à d’autres études. Il n'y a aucun échantillonnage au hasard.

| Graphies prises en compte | Occurrences comptées | Formes | Minimum pour la taille de la plus grande table |
|---|---:|---:|---:|
| Lignes concordantes, toutes | 6 740 | 2 056 | **200** |
| Même ensemble en A | 1 877 | 850 | **104** |
| Même ensemble en B | 4 863 | 1 492 | **163** |
| Formes vues au moins deux fois parmi les 917 lignes | 5 359 | 675 | **64** |
| Vues sur au moins deux feuillets de ces seules lignes | 5 328 | 660 | **63** |
| Vues sur au moins deux feuillets de chaque édition, en gardant les effectifs des 917 lignes | 5 549 | 873 | **77 à 78** |
| Toutes les formes des lignes simples communes aux deux inventaires, sans exiger le même locus | 10 710 | 2 788 | **au moins 249** |
| Mêmes inventaires avec deux attestations de chaque côté | 8 889 | 967 | **82** |

Dans les deux dernières lignes, prendre le plus petit des deux comptes par graphie. Ce n'est pas un alignement de positions. Faire ce minimum avant ou après la séparation en A et B peut changer le total. « Feuillet » désigne ici le numéro sans recto, verso ni panneau, approximation pour les dépliants. Un mot rare peut être authentique. Ces différences ne démontrent pas une faute du transcripteur.

Séparées, les quatre mains où les deux étiquettes numériques concordent sur ces lignes tiennent chacune dans trois tables de 138. Les minima sont 98 pour la main 1, 90 pour la main 2, 136 à 137 pour la main 3 et 20 pour la main 5. Pour la main 3 seule, les inventaires communs élargis exigent **au moins 170**. Les deux conventions sur les 177 inscriptions zodiacales communes tiennent avec 40 et 41 entrées par rôle, respectivement en joignant ou en conservant les séparations fermes. Rien n'oblige à choisir une table par main plutôt que par autre sous-ensemble de taille analogue.

[Registre des lectures](resultats/02-lectures/summary.csv) · [Feuillets](resultats/03-feuillets/provenance.csv) · [38 solutions explicites, 33 minima atteints](resultats/04-constructions/summary.csv)

## La différence entre une exception et un espace

À taille fixée, combien de groupes faut-il abandonner ? Si l'on interdit les abandons et accepte uniquement que des blancs aient disparu **à l'intérieur de chaque ligne**, combien en faudrait-il ? Les deux questions peuvent recevoir des réponses différentes.

| Budget | Minimum de formes hors tables | Minimum d’occurrences hors tables | Minimum de blancs à rétablir pour tout écrire |
|---|---:|---:|---:|
| 138 entrées dans chacun des rôles | 265 à 266 | 265 à 266 | **265 à 266** |
| 414 entrées à répartir librement | 186 | 186 | **186 à 188** |

La [première solution partielle](resultats/04-constructions/solutions/all-lines-outside_tokens.json) laisse le groupe isolé `n` hors tables. Aucun blanc ne peut le couper. Il a donc fallu trouver d’autres entrées et publier le découpage complet. Avec [138 par rôle](resultats/05-espaces/fixed-table.json), on retrouve 6 474 groupes directement et 266 après une séparation chacun. Avec [47, 189 et 178](resultats/05-espaces/free-table.json), 6 553 groupes restent intacts, 186 demandent une séparation et un seul en demande deux. Ces constructions sont vérifiées mot par mot avec [deux algorithmes](thirdcheck.py).

Si D est le nombre de blancs manquants et que les 917 lignes restent intactes, le nombre d'emplacements originaux entre groupes dans ces lignes est 6 740 + D − 917. Avec le budget par rôle, il faut donc **au moins 4,353 % environ** de suppressions parmi les emplacements internes de cette sélection. Pour 414 entrées libres, le minimum correspondant est d'environ 3,095 %. La [probabilité de 3 % du programme](../../voynich_20261028/controls/naibbe_cv_vc_reuse.py#L455) n’est pas un plafond. On ne dispose pas d’un échantillon aléatoire de lignes. Ce calcul ne donne pas une probabilité de l'hypothèse. Si l'on accepte à la fois D suppressions et I insertions, on retient seulement D + 2I ≥ K pour K occurrences hors tables. Des erreurs de transcription de signes demanderaient un autre contrôle.

[Restitution par groupe à budget fixe](resultats/05-espaces/fixed-restored.csv) · [Restitution à budget libre](resultats/05-espaces/free-restored.csv) · [Preuves des bornes sur les blancs](resultats/05-espaces/bounds.csv)

## Une façon de vérifier les chiffres

Une entrée U couvre sa chaîne. Une coupe possible donne un préfixe et un suffixe. On répartit le poids de la forme entre ces deux entrées, en faisant une répartition pour **chaque** coupe possible. Une solution qui explique la forme paie son poids en entier au moins une fois. Dans le [certificat pour le total](resultats/02-lectures/certificates/all-lines-sum_min.csv), les poids totalisent 599 500 000 et aucune entrée ne paie plus de 1 000 000. Cela impose au moins 600 entrées. Les [trois listes de 200](resultats/04-constructions/solutions/all-lines-size.json) couvrent effectivement toute la sélection. La borne et la solution coïncident. Pour les blancs, une preuve analogue attribue un prix à chaque position où peut commencer un nouveau groupe et examine toutes les façons de parcourir la chaîne. [Formulation complète](FUSIONS.md)

## Ce que les témoins permettent de dire

- Les inégalités n'ont jamais dépassé les véritables minima dans 12 204 comparaisons sur 339 petits problèmes. Elles ont parfois donné des bornes trop faibles. Pour les blancs, 123 840 calculs de coût ont été confrontés à une autre énumération.
- Le programme source adapté uniquement pour le lecteur CSV a reproduit à l’octet près le [chiffré de Pline](../../voynich_20261028/controls/generated/naibbe_ciphertext.txt), 34 809 groupes. Six nouveaux chiffrés latin et italien avec les tables publiées et six versions à clés synthétiques indépendantes complètent le contrôle. Les treize témoins intacts ont une construction connue et aucun n'est rejeté. Les treize permutations de caractères à l’intérieur des groupes sont rejetées.
- Après suppressions aléatoires à 3 % sur les suites aplaties, le modèle strict détecte seulement **5 cas sur 13**. Pour Pline, les 1 018 suppressions imposent au moins 801 exceptions au budget par rôle. Les huit autres cas restent indécis. Un second contrôle a respecté strictement les limites de ligne. Sur deux petits messages avec 50 et 34 suppressions, les tables connues permettent la réparation à 49 et 33, alors que nos bornes sans clé sont nulles. L'absence de contradiction ne valide donc pas le modèle.

[Contrôles principaux](resultats/01-temoins/cases.csv) · [Contrôles de fusion](resultats/05-espaces/controls.json) · [Protocole initial](PROTOCOLE.md) · [Ajout après les bornes](SUPPLEMENT.md) · [Méthode et reproduction](METHODS.md)

## Pourquoi ce n’est pas une clé

Dans la solution à 266 blancs, `daiin` peut être `d + aiin` ou `da + iin`. Pour `chedy`, trois coupes sont possibles, `ch + edy`, `che + dy` et `ched + y`. Au total, **3 552 occurrences** ont plusieurs réalisations directes avec ces mêmes tables. Les entrées ne portent toujours aucune valeur claire. On a ajusté des listes sur les lignes que l’on voulait couvrir. La construction n’a prédit aucun passage et ne donne aucun mot traduit. Elle ne prouve pas que les scribes aient supprimé des blancs. [Décompte des ambiguïtés](resultats/05-espaces/crosscheck.json)
