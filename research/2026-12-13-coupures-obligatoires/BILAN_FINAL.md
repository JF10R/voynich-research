# Voynich · Les quatre essais de la reprise du 13 décembre 2026

**Je déclare forfait pour le déchiffrement avec les preuves dont je dispose.** Je ne sais traduire ni un passage continu du manuscrit, ni un mot isolé avec assez de certitude pour lui donner un sens. J’ai pu établir des contraintes sur plusieurs types de clés. Aucune n’a produit une lecture qui permette de prédire la suite et de la vérifier indépendamment.

[Voir quatre images de Yale](EXEMPLES.md) · [Reproduire les calculs](REPRODUCTION.md) · [Bilan de la campagne précédente](../2026-12-12-unites-de-lecture/BILAN_FINAL.md) · [Index des 51 phases et 88 études](../../DECOUVERTES.md)

## Une inscription près d’une étoile suffit-elle ?

[![Une étoile et le groupe transcrit octhey à sa droite, Yale, MS 408](https://collections.library.yale.edu/iiif/2/1006196/1440,880,496,304/full/0/default.jpg)](https://collections.library.yale.edu/catalog/2002046?child_oid=1006196)

Sur f68r1.13, l’inscription à droite d’une étoile est transcrite `octhey` par [ZL](../../voynich_20261028/data/ZL3b-n.txt#L3075) et [IT](../../voynich_20261028/data/IT2a-n.txt#L1926). On peut localiser le groupe et le comparer aux autres. Le dessin ne dit pas si l’auteur a écrit la catégorie « étoile », un nom, une propriété, une indication de place ou autre chose.

J’ai accordé à titre d’essai les neuf correspondances issues de [cinq lectures astronomiques conjecturales](../../voynich_phase40/RAPPORT.md). Même avec cette avance, une table lit `o·ct·h·e·y` et une autre `o·cth·e·y`. Toutes deux découpent les mêmes 43 groupes concordants de 41 emplacements extérieurs aux exemples initiaux. **Elles ne s’accordent même pas sur le nombre de lettres de l’inscription.**

La [démonstration complète](EXEMPLES.md) indique pourquoi une seule des tables laisse au moins 70 572 902 400 affectations donnant des suites différentes sur l’ensemble des 43 groupes, avant tout critère de langue. Il ne s’agit pas de traductions plausibles. Il s’agit d’une mesure de ce que la seule compatibilité graphique laisse libre.

## Les quatre idées que j’ai réellement testées

| Question | Contrôle positif et résultat | Portée |
|---|---|---|
| [Une lettre se cache-t-elle à la jonction de deux groupes ?](../2026-12-13-signes-aux-espaces/RAPPORT.md) | Sur 48 messages à clé cachée, 45 franchissent les seuils et 18 sont entièrement retrouvés. Les témoins aux fréquences proches du manuscrit sont plus difficiles. En IT-B, toute clé fixe impose au plus 9 259 alternances entre deux classes de lettres. Le minimum parmi 17 243 092 extraits normalisés est de 10 020. | Exclusion exacte de ces extraits, avec cette unité et cette organisation des lignes. Aucun verdict sur tous les textes d’une langue. Les six plus longues suites continues testées n’ont aucune correspondance exacte avec une même clé dans les 190 documents. |
| [Le choix entre signes proches porte-t-il un message binaire ?](../2026-12-13-signes-aux-espaces/RAPPORT.md) | Sur les suites continues simulées, 32 essais sur 32 passent les seuils et 18 sont exacts. Les blocs de cinq choix parmi `k/t`, `d/s`, `ch/sh` emploient au moins 29 codes sur les données réunies, même après les 40 conventions testées. | Une table fixe à un code par lettre sur 22 ou 26 lettres ne convient pas. Des homophones ou une autre synchronisation restent possibles. Les lignes isolées sont trop courtes pour le lecteur de langue. |
| [Les signes font-ils revenir le lecteur au même repère ?](../2026-12-13-retour-au-repere/RAPPORT.md) | Le lecteur prévoit les fins sur 24 messages connus, satisfait tous les critères dans 16 cas et rend 9 passages entiers. Les équations du manuscrit forcent un déplacement additif nul. Sur les lignes d’accord complet, le même résultat tient pour les rotations et réflexions, dont toutes les permutations de trois états. | Cela exclut un mouvement effectif dans ces familles avec début et fin communs. De grandes machines réversibles restent compatibles avec les lignes. Aucun lecteur de langue n’a été appliqué après l’échec de la condition de mouvement. |
| [Quelles coupures une clé de longueur variable doit-elle respecter ?](RAPPORT.md) | Sur des messages chiffrés connus, 26 420 frontières sur 42 684 sont retrouvées sans fausse frontière. Le découpage est exact pour 5 828 mots sur 9 600, contre 9 569 après mélange des lettres. | Le test logique fonctionne dans le modèle. Le transfert du lecteur de langue échoue déjà sur les positifs. La facilité à découper ne permet pas d’identifier du sens. |

Les réussites sous plusieurs clés réemploient souvent les mêmes livres. Ces effectifs ne sont ni un nombre d’expériences indépendantes, ni une probabilité de réussir à lire le Voynich.

## Ce que je considère solidement éliminé

La distinction essentielle est entre une contradiction **pour toutes les clés d’une famille définie** et l’échec d’un programme à trouver une bonne clé. Les plafonds de changements, les effectifs des codes, les preuves de retour et les coupures obligatoires sont des résultats du premier type. La faiblesse des scores de langue ne suffit jamais à faire cette démonstration.

Un exemple permet de vérifier le raisonnement sans logiciel. Sur des lignes concordantes de la catégorie A, les quatre groupes `sh`, `sho`, `or` et `r` figurent chacun sur au moins trois bifeuillets. Si les espaces séparent des codes entiers et que toute suite de codes est déchiffrable d’une seule manière, `sh·or = sho·r` impose les deux frontières. Le `o` entre elles constitue une unité. Comme `r` existe aussi, `or` ne peut pas être une unité indivisible. [Les quatre cotes et la preuve différente de B](EXEMPLES.md) sont vérifiables. Une grammaire qui seule permet de lever les ambiguïtés échapperait à cette preuve.

Ces distinctions valent aussi pour les dessins. Dans le [travail antérieur](../2026-12-12-unites-de-lecture/images/RAPPORT.md), `okchdy` se trouve au-dessus d’une personne à f83v.34 et près de conduits à f78r.2. `opcheor` est proche d’un végétal puis réapparaît plus loin. Le fragment `dam` est même moins fréquent dans les pages à pied renflé du relevé cité. Aucun de ces rapprochements ne valide les sens « femme », « plante » ou « racine ». Ils ne prouvent pas non plus l’absence de ces concepts.

## Mon verdict sur la nature du manuscrit

Je privilégie l’idée d’un **système de formation des groupes où le voisinage influence le choix de certains signes**. C’est une hypothèse sur la façon d’écrire. Le contenu éventuel reste inconnu. Un exemple déjà documenté est le [`q` devant `o`](../2026-12-12-initiales-masquees/RAPPORT.md). À reste du groupe et contexte comparables, il apparaît dans la mesure pondérée de ZL à 63,5 % après `y` contre 31,8 % après une autre finale. Sur [f76r](../2026-12-12-initiales-masquees/resultats/11-contradictions/ZL+IT-test.csv), les mêmes voisins permettent pourtant les deux écritures. Il serait injustifié d’effacer automatiquement ce signe.

Une notation linguistique avec des marques dépendant du contexte, un chiffrement plus complexe ou une production graphique par règles pourraient partager ces propriétés. Les [imitations étudiées auparavant](../2027-01-02-signes-interchangeables/RAPPORT.md) reproduisent certains effets sans message source. Les résultats ne déterminent ni une langue, ni une clé, ni la présence ou l’absence de sens. Ils ne donnent pas de motif suffisant pour diagnostiquer un canular.

## Pourquoi j’arrête ici

J’ai épuisé les essais nouveaux, réfutables et suffisamment contrôlables que je peux justifier sur ces données. Les pages ont déjà été examinées, les repères historiques restent conjecturaux et plusieurs résultats changent avec une séparation ou une graphie. Les méthodes qui tolèrent beaucoup de liberté donnent des solutions incompatibles entre elles. D’autres méthodes échouent sur les messages dont nous connaissons la réponse. Continuer à modifier les règles selon les sorties observées rendrait les lectures séduisantes plus faciles à fabriquer et plus difficiles à réfuter.

Une preuve extérieure pourrait changer cette décision. Par exemple, une [lecture indépendante des fragments litigieux](../2026-12-12-unites-de-lecture/lectures/ESSAI.md) pourrait écarter une segmentation. Un texte parallèle établi ou un groupe de noms identifié sur des critères extérieurs au texte permettrait des prédictions plus fortes. Il faudrait encore figer la règle, réussir sur de nouveaux messages de contrôle et prédire un passage que l’on n’a pas utilisé pour choisir les correspondances, avec des critères d’erreur annoncés et une vérification extérieure.

**Vérification informatique.** Les trois études ont produit [421, 36 et 63 fichiers de résultats](REPRODUCTION.md), reproduits deux fois à l’identique. Les preuves ont aussi été vérifiées par d’autres procédures dans ce projet. Cette reproductibilité ne remplace ni une expertise paléographique indépendante ni une confirmation historique.
