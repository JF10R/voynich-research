# Étude 87 · Les signes ramènent-ils le lecteur à une même position ?

**Un cadran qui doit finir toutes les lignes au même repère ne peut pas bouger dans les familles testées.** La preuve couvre tout nombre de cases pour les pas additifs. Sur les lignes où les deux transcriptions s’accordent, elle couvre aussi les rotations et réflexions, donc toutes les permutations de trois états. Les permutations générales sur de plus grands ensembles conservent des solutions. Aucune lettre du manuscrit n’a été lue.

[Protocole](PROTOCOLE.md) · [Lecteur](LECTEUR.md) · [Complément sur les orientations](SENS.md) · [Correction d’export](CORRECTIONS.md) · [Methods](METHODS.md) · [Reproduction](../2026-12-13-coupures-obligatoires/REPRODUCTION.md) · [Bilan final](../2026-12-13-coupures-obligatoires/BILAN_FINAL.md)

## Pourquoi demander un repère commun ?

La [prépublication de Per E. Kummervold, figure 6](https://arxiv.org/pdf/2612.17262#page=11) discute le recul d’une dépendance entre groupes au changement de ligne. Cela motive une question plus précise. Si un même signe donne une lettre différente selon la position d’un lecteur, les signes pourraient-ils eux-mêmes conduire le lecteur à une position commune à la fin de chaque ligne ? La position de fin est inconnue et peut différer du départ.

Le test est original dans ce projet. Il ne reproduit pas l’article et ne lui attribue pas ce mécanisme. Un copiste qui remettrait simplement un pointeur à zéro avant chaque ligne sans contrainte d’arrivée échapperait à l’essai.

## Une preuve avec trois mots, pour le cas d’un repère par groupe

Sur les lignes de catégorie A retenues de la même façon par ZL et IT, on rencontre les groupes entiers suivants.

| Groupe | Cote et rang dans la ligne | ZL | IT |
|---|---|---|---|
| `o` | f28v.4, 4e | [1181](../../voynich_20261028/data/ZL3b-n.txt#L1181) | [717](../../voynich_20261028/data/IT2a-n.txt#L717) |
| `r` | f20r.8, 3e | [846](../../voynich_20261028/data/ZL3b-n.txt#L846) | [509](../../voynich_20261028/data/IT2a-n.txt#L509) |
| `or` | f19r.8, 1er | [802](../../voynich_20261028/data/ZL3b-n.txt#L802) | [480](../../voynich_20261028/data/IT2a-n.txt#L480) |

Appelons D le départ et F l’arrivée. Le mot `o` amène D en F. Le mot `r` aussi. Dans `or`, après `o` le lecteur est déjà en F et `r` doit encore l’amener en F. Donc `r` envoie D et F au même endroit. Si le mouvement est réversible, D et F doivent être identiques. On sait alors que `o` et `r` fixent cette position. Chaque mot qui contient un seul signe encore inexpliqué, une seule fois, impose que celui-ci la fixe aussi.

La chaîne est vérifiable à la main sur [28 groupes en A](exemple/A.csv) et [30 en B](exemple/B.csv), avec les numéros des deux transcriptions. Elle couvre les 27 et 29 signes présents dans les lignes concordantes. Ce raisonnement suppose une arrivée commune **à chaque groupe**. Pour la fin de **ligne**, l’étape suivante est indispensable.

## Le contrôle sur les lignes

On conserve les lignes P0 complètes sans interruption par une image, de catégorie et de main connues. Les signes composés suivent [la convention de l’étude 86](../2026-12-13-signes-aux-espaces/METHODS.md). Les espaces sont ignorés pour ce premier test. Un même mouvement par signe est exigé dans chaque corpus. Les deux éditions ne constituent pas deux manuscrits indépendants.

Chaque ligne doit donner la même somme de déplacements. En soustrayant les effectifs de signes d’une ligne à ceux des autres, on obtient des équations dont le second membre est zéro. Les preuves entières imposent **zéro pour chaque déplacement**, quel que soit le nombre de cases. Elles valent même pour les déplacements dans un groupe commutatif quelconque. Le tableau distingue cette conclusion d’une expérience plus générale où tout signe peut permuter les cases de façon réversible.

| Corpus complet | Lignes | Unités graphiques distinctes | Déplacement additif non nul | États d’une construction réversible compatible |
|---|---:|---:|---|---:|
| ZL-A | 517 | 31 | Aucun | 8 651 |
| ZL-B | 922 | 31 | Aucun | 28 905 |
| IT-A | 1 049 | 30 | Aucun | 19 847 |
| IT-B | 2 139 | 30 | Aucun | 69 083 |
| Accord des lignes A | 347 | 27 | Aucun | 5 142 |
| Accord des lignes B | 571 | 29 | Aucun | 17 399 |

La dernière colonne fournit une solution possible, sans prétendre qu’il faille autant d’états. La construction peut simplement mémoriser une partie des lignes. Elle ne fournit ni une clé historique ni une valeur aux signes.

- Sur les [78 systèmes](manuscrit/systems.csv), les pas additifs sont tous nuls. Le tableau inclut les lots séparés, les lignes avec les espaces comme signes, les caractères EVA littéraux, les unités composées et un filtre sur les signes vus sur trois bifeuillets. Pour les permutations arbitraires, les 18 systèmes à arrivée commune par groupe se réduisent à un seul état accessible. Les 60 systèmes sur les lignes admettent du mouvement.
- Les [288 retraits d’un bifeuillet](manuscrit/leave_one_out.csv) laissent le même résultat additif pour les signes restants. Cinq retraits font disparaître un signe. Aucune conclusion sur le signe absent lors de cette vérification.
- Dans [IT-B](manuscrit/proofs/IT-B-full.json), dix ensembles de lignes sans aucune cote partagée fournissent chacun une preuve complète. Au total 615 lignes sur 2 139. Dans les cinq autres corpus principaux sans filtre, la recherche n’en fournit qu’un par corpus. Elle n’optimise pas ce nombre. Les erreurs systématiques répétées ne sont pas neutralisées par cette disjonction.

### Orientations, essai ajouté après le premier résultat

Le pliage laisse subsister de grandes machines. Nous avons donc [fixé un test complémentaire](SENS.md) sur les lignes en accord complet, les deux lots réunis. Une transformation peut tourner un cadran ou le retourner puis le tourner. Sur trois cases cela donne toutes les permutations possibles. À partir de quatre cases la famille ne recouvre plus toutes les permutations.

| Catégorie | Lignes de base | Signes de base | Choix par sens | Mouvements possibles | Signes finalement immobilisés au départ |
|---|---:|---:|---:|---:|---:|
| A | 31 | 12 | 4 096 | 0 | 27 |
| B | 97 | 15 | 32 768 | 0 | 29 |

Le sens de lecture est commun aux lignes. Les 73 728 choix, deux sens compris, sont couverts par [151 932 déterminants vérifiés](sens/summary.csv). Une fois les signes de base contraints à fixer le départ, la preuve se prolonge aux autres par les [chaînes A](sens/A.json) et [B](sens/B.json). La sélection des sous-ensembles dépend d’informations connues avant cette extension. Aucune validation sur un feuillet inédit.

## Le lecteur a-t-il su récupérer un vrai message ?

Les [quatre livres déjà employés](../2026-12-13-signes-aux-espaces/LECTURE.md) fournissent ici de [nouveaux passages](controles/texts.csv), sans suite commune de 80 lettres avec les tranches précédentes ou les modèles. On essaie deux, trois et cinq états. Une méthode emploie un dernier signe de contrôle. L’autre termine la ligne quand l’état visé est atteint. Les 24 messages chiffrés partagent quatre paires de passages.

| Résultat sur les positifs | Nombre sur 24 |
|---|---:|
| Fins de toutes les lignes d’évaluation correctement prédites | 24 |
| Vecteur complet de mouvements retrouvé à changement de coordonnées près | 23 |
| Au moins 95 % des lettres justes | 21 |
| Deux seuils de langue franchis | 17 |
| Tous les critères simultanément | 16 |
| Passage intégralement retrouvé | 9 |

Le lecteur restitue 85 925 lettres sur 95 868. Dans `dante-stop-2-positive` un des 22 symboles ne se présente jamais. Son mouvement reste inconnu, malgré les 3 999 lettres correctes sur 3 999. Voir les [résultats individuels](controles/calibration.csv). Des 72 leurres, aucun ne passe. Un seul signe altéré dans l’apprentissage empêche la récupération dans les 24 essais correspondants. Lorsqu’il est altéré dans le second lot, une ligne échoue dans chacun des 24 cas. Cette fragilité limite toute extrapolation à des transcriptions imparfaites.

Seule la [fin naturelle à trois états](controles/decisions.csv) réussit les quatre passages avec tous les critères. Sur le manuscrit, [aucun des six lots d’apprentissage](manuscrit/reader.csv) n’autorise le moindre pas additif à deux, trois ou cinq états. Le lecteur de langue n’a donc jamais été appliqué au manuscrit dans cette étude. Les [quatre messages à mouvement non commutatif](mecanismes/noncommuting.json) sont lus avec la clé connue. Ils vérifient la mécanique sans démontrer que nous saurions retrouver cette clé.

**Décision.** Les signes retenus ne peuvent pas à eux seuls assurer le déplacement non trivial demandé dans les familles exclues. Un système sans destination commune ou utilisant d’autres unités reste envisageable. Le [contrôle hors ligne](audit.py) vérifie les preuves et la [reproduction](REPLAY.json) retrouve les 36 fichiers d’origine.
