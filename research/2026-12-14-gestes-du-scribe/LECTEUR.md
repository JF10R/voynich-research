# Essai d'ordre, choix figés après les pilotes

Suite du [plan A](ORDRE.md). Le but est de vérifier une proposition de dépliement quand on lui oppose son ordre inverse ou une explication étrangère. Une réussite indiquerait un pouvoir discriminant entre deux candidats, sans fournir à elle seule de clé.

## Pilotage et sélection

Les tailles des sources, de quelques inventaires de paires et des quatre séries de signes historiques ont été consultées pour dimensionner l'expérience. Les fichiers historiques sont déjà utilisés dans la phase 39. L'essai n'est aveugle que dans le sens où le calcul de similitude n'a pas accès aux solutions. Le concepteur connaît les expansions qu'il propose.

Sur Falcandus et Graf, le [premier lecteur](resultats/18-ordre-pilote/scores.csv) compte toutes les occurrences. Sur les 32 ordres les plus fréquents et les 32 moins fréquents, il en retrouve 18 et 11. Son test de compatibilité rejette souvent aussi le bon candidat. Le [deuxième](resultats/19-ordre-types/scores.csv) réduit l'effet des répétitions propres à chaque passage en ne comptant qu'une fois chaque contexte complet dans chaque bras. Il atteint 30 et 30, et 24 et 27 si l'on change la préférence de position. Il refuse les 32 leurres. La barre de 80 % a été manquée sur un type de pilote. Ce dernier programme est conservé sans autre modification pour l'évaluation.

## Cas construits

- Première et seconde moitié des mots de chacun des six livres de l'essai, sans réemploi des deux livres pilotes. 16 couples par livre tirés par empreinte, en exigeant les deux ordres au moins 80 fois dans chaque partie, un seul ordre et une seule occurrence cible par mot, et un rapport des fréquences de 1,4 à 4 en première partie. Les couples sont choisis pour être évaluables à partir des effectifs, sans consulter le taux de réussite. Des mots et des paires peuvent revenir dans plusieurs essais. Les éditions sont des contrôles de langue, sans valeur d'identification de la langue du Voynich.
- Les deux écritures visibles viennent de la première moitié. La requête masquée vient de la seconde. Essayer les deux sens, puis recommencer chaque sens en gardant tous les cas à un bout du mot, choisi en alternance, et un quart environ des autres. Le leurre est une autre suite réelle de longueur deux dont un bord correspond à une des propositions, de fréquence dans un facteur deux de la moyenne géométrique. Le cas limite donne les mêmes contextes aux deux références.
- Appliquer la variante à contextes distincts. Taille des deux références ramenée au plus petit effectif, avec un plafond de 160 également appliqué à la requête. Position initiale, finale, intérieure traitées séparément. Quatre cas de chaque côté au moins par position, douze cas au total par bras au moins. Les six descriptions sont les un et deux signes à gauche et à droite, le couple des deux voisins directs et le reste du mot entier, côtés conservés.
- [Calcul](contexts.py) de la somme pondérée des écarts quadratiques de distribution, comparée à 399 redistributions de même taille à position fixe. Rang au moins 0,10 pour une référence compatible sur au moins 70 % des requêtes. Pour écarter la rivale, rang au plus 0,01 sur au moins 50 % des requêtes. Ces rangs servent à décider, sans prétendre valoir comme probabilités d'erreur. Refus dans les autres cas. Refaire chaque décision après échange des deux listes.
- Sur les six livres réunis, conserver les seuils annoncés pour chacune des quatre familles positives, 80 % de bonnes réponses en comptant les refus comme échecs. Au plus 5 % de fausses annonces pour les leurres et refus de toutes les collisions.

## Manuscrits latins PEN

Code [history89.py](history89.py). Partage documentaire en deux parties par empreinte. Lire seulement les sources pour écrire les décisions. Un seul développement proposé par signe pour l'ensemble des occurrences, éventuellement aucun. Évaluer ensuite seulement contre les cibles en utilisant un alignement conservateur des mots. Accepter les séquences égales et les blocs de remplacement de même longueur de un à trois mots encadrés par deux accords ou des limites communes. Laisser les autres sans arbitrage.

Pour valider la référence sur un signe, exiger douze cas alignés au minimum, au moins la moitié des occurrences éligibles alignées et au moins 75 % de ces alignements portant exactement le même développement proposé. Les mots inchangés et les autres modifications alignées restent dans le dénominateur. Les formes isolées et les mots contenant d'autres caractères spéciaux sont hors essai. Les alignements sont automatiques. Les quatre familles sont petites et inégales. Ni ce partage ni les transcriptions ne sont des validations paléographiques nouvelles.

Les deux contrôles doivent passer, dont au moins trois succès historiques comprenant `&`. Si un contrôle échoue, **aucune décision d'ordre sur le manuscrit**. Le calcul indépendant de [politique d'écriture](policy.py) n'emploie aucun résultat de ce lecteur.
