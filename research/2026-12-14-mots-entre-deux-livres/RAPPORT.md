# 96 · Deux passages qui se ressemblent, que prédisent-ils ?

[Au f18r.9](https://collections.library.yale.edu/iiif/2/1006108/200,880,1040,432/full/0/default.jpg) on lit `chcthal.okshal`. [Au f113r.32](https://collections.library.yale.edu/iiif/2/1006270/145,1810,2180,464/full/0/default.jpg) apparaît `chcthal.okshedy` et, plus loin, `cphoal`, également visible [au f1v.5](https://collections.library.yale.edu/iiif/2/1006077/445,2154,2050,546/full/0/default.jpg). Le premier rapprochement conserve trois unités après le groupe rare, `o·k·sh`. Il a donné l'idée du test. Les trois bifeuillets A1, C2 et T4 sont donc hors de l'épreuve principale. Leurs pages avaient déjà été étudiées.

## La prévision échoue ailleurs

Prendre tous les groupes qui ne sont lisibles que deux fois dans le livre selon la transcription et la convention fixées, une fois dans l'herbier H, l'autre dans la section S. Vérifier les trois premières unités du groupe suivant sur la même ligne continue. [Critères](PROTOCOLE.md) · [Tous les cas, refus compris](resultats/02-resultats/anchors.csv).

| Épreuve | Débuts identiques | Lecture |
|---|---:|---|
| Deux rédactions du *Viandier* | 14/28 | Le détail de la suite passe d'un témoin connu à l'autre, p = 1/71 850 240. |
| Le même contrôle après la première ponctuation forte | 7/16 | Le signal reste visible, p = 1/1 440. |
| Voynich ZL strict | 0/29 | Les suites observées autorisent au mieux un succès en les redistribuant dans leurs classes. |
| Voynich IT strict | 1/45 | `ear.aiin` contre `ear.aiir`, p = 0,405. Le signe initial de `ear` à f55v.3 reste incertain en ZL. |
| Même position et même prédiction dans les deux éditions | 0/15 | Les marges ne permettent aucune rencontre dans les classes retenues. |

[Contrôles](resultats/01-controle/summary.json) · [Résultats](resultats/02-resultats/summary.csv) · [Autres lectures des lignes](resultats/03-traces/other.csv) · [Photos](resultats/03-traces/scans.csv).

Les 1 000 simulations à 14 recopies donnent toutes une détection, mais **elles changent les suites disponibles**. Avec celles de ZL, le meilleur résultat possible a une probabilité de 1/7 sous le modèle conditionnel. Le seuil de 0,01 était donc inaccessible. Nous observons une absence littérale de cette reprise dans l'échantillon principal. Aucun rejet statistique d'une parenté générale n'en découle. La section S comprend notamment f58v. En [limitant S au cahier 20](resultats/03-traces/q20.csv), ZL reste à 0/27, IT à 1/42.

## Pourquoi le rapprochement de f46r et f104r reste ouvert

Deux lignes voisines de f46r, 4 et 5, partagent `tshedar` et `qotsheod` avec les débuts de paragraphes marqués de f104r.22 et .36. Les suites sont différentes, `chol` face à `chllo` et `yte` face à `qot` pour leurs trois premières unités. L'édition GC différencie même les formes, par exemple `k2c7ay` et `k2c8ay`. Les transcriptions sont des lectures d'un même objet.

Un [inventaire après observation](PAGES.json) regroupe par paire de panneaux les repères de l'épreuve stricte. On trouve 28 paires différentes pour 29 repères ZL et 43 pour 45 en IT. Une seule paire réunit deux repères dans les deux éditions, f46r et f104r. Un paragraphe français et un panneau du Voynich ont des tailles différentes. Aucun test de probabilité entre ces unités n'est proposé.

Le [diagnostic de rencontres sur une même ligne de S](resultats/02-resultats/collisions.json), qui réintègre les exemples de départ, donne 7 couples contre 5,08 attendus en ZL et 8 contre 6,76 en IT à main et finale conservées. En conservant page et finale, p = 0,0979 et 0,258. Les couples et les feuillets ont été vus. Aucune preuve de recette, d'ingrédient commun ou de copie de passage ne s'en déduit.

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
