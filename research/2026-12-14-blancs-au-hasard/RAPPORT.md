# 108 · Combien de blancs le scribe aurait-il dû perdre ?

**Le réglage à 3 % est incompatible avec les deux transcriptions sous les hypothèses testées.** En revanche, je retire la conclusion plus large qui semblait venir de la place des `q`. La sélection des lignes lisibles peut suffire à produire cet effet.

Le [programme moderne](../../voynich_20261028/controls/naibbe_cv_vc_reuse.py#L455) écrit un groupe par unité ou par paire, puis peut supprimer chaque espace entre groupes avec une probabilité de [3 % par défaut](../../voynich_20261028/controls/naibbe_cv_vc_reuse.py#L53). L’hypothèse porte sur ce réglage précis. Elle ne suppose pas que son auteur l’ait proposé comme lecture du manuscrit.

## Résultat le plus résistant, sans invoquer le signe `q`

Les [preuves de l’étude 106](../2026-12-14-tables-inconnues/RAPPORT.md) autorisent des tables **de contenu entièrement inconnu**. Un groupe original peut être une entrée seule ou l’association d’un début et d’une fin. Tous les découpages internes sont permis. Un groupe lisible qui ne rentre dans aucune case des tables choisies impose au moins un blanc perdu. On cherche un minimum valable pour tous les choix de tables, sans attribuer de son à aucune entrée.

Ici j'ai gardé tous les loci P0 classés A ou B par l’édition considérée, y compris les lectures difficiles. Un jeu de tables est partagé par les deux classes dans ce premier tableau. Les nombres d’emplacements visibles sont des **maximums**. Chaque virgule peut être un blanc, chaque lacune identifiée reçoit jusqu’à **101 blancs supplémentaires**, hypothèse volontairement très large. Les groupes incertains n’aident jamais à imposer une suppression. Les interruptions par un dessin et les extrémités de ligne restent fixes.

| Édition et budget | Lignes | Blancs conservés au plus | Pertes au moins | Fraction perdue au moins, arrondie |
|---|---:|---:|---:|---:|
| ZL, 138 entrées par rôle | 3 850 | 31 598 | 2 213 | 6,55 % |
| IT, 138 entrées par rôle | 3 849 | 30 361 | 2 882 | 8,67 % |
| ZL, 414 entrées réparties librement | 3 850 | 31 598 | 1 684 | 5,06 % |
| IT, 414 entrées réparties librement | 3 849 | 30 361 | 2 202 | 6,76 % |

Une probabilité de 3 % permet d’observer davantage de pertes. Dans le cas le plus favorable du tableau, ZL libre, la probabilité supérieure binomiale est pourtant majorée par **2 × 10⁻⁸⁸**. Il s’agit d’une borne sur la fluctuation aléatoire sous le modèle. Elle ne donne aucune probabilité sur la vérité historique du modèle ou sur la justesse du relevé. Le minimum est calculé sur les transcriptions. Il ne mesure pas une fréquence observée sur le parchemin.

- **Tables différentes pour A et B.** Avec 138 entrées par rôle, le taux de 3 % échoue encore dans chaque classe des deux éditions. Avec 414 librement distribuées, B conserve le rejet dans les deux éditions. Pour A seul, ZL devient indécis au budget de 101 blancs par lacune, IT conserve le rejet. Les deux éditions décrivent le même manuscrit.
- **Erreurs de blancs.** Dans le cas ZL libre du tableau, même un relâchement de deux exceptions retirées du minimum et un blanc ajouté au maximum par erreur conserve le rejet jusqu’à 267 erreurs. À 268, cette garantie s’arrête. En IT libre le premier échec de la borne se situe à 543. Aucune estimation du nombre réel d’erreurs n’en découle. Une erreur changeant aussi un signe n’est pas couverte par ce calcul.
- **Témoins.** Sur 100 messages nouveaux, 100 retraits à 15 % détectés. Aucune alerte sur 100 retraits à 3 % et 100 à taux alternant entre 1 et 3 %. Les tables artificielles y sont plus petites et plus lisibles. Le calcul des bornes a été vérifié sur les 8 190 configurations de 1 à 12 tirages. [Plan du complément décidé après observation](TAUX.md) · [Résultats des 24 cas](resultats/06-taux/rates.csv) · [300 essais](resultats/06-taux/trials.csv)

## Pourquoi je ne conclus pas que les scribes protégeaient les `q`

L’expérience initiale demandait si **n'importe quel taux uniforme** fonctionnerait. Sur [1 733 lignes dont tous les signes concordent](resultats/02-inventaires/summary.csv), 816 ont au moins un blanc incertain ou discordant. Parmi 2 283 positions internes suivies de `q`, **2 248** ont un blanc certain selon les deux éditions. Même en y plaçant le plus de séparations initiales possible, on peut difficilement conserver autant de blancs devant `q` si on doit en retirer beaucoup partout au hasard.

| Tables communes | Pertes nécessaires | Maximum non rejeté devant `q` sur ce jeu de lignes | Borne de probabilité avant correction |
|---|---:|---:|---:|
| 138 par rôle | 633 | 375 | 2,37 × 10⁻¹⁹ |
| 414 libres | 451 | 375 | 1,37 × 10⁻⁹ |

Pour chaque test le seuil est 1/262 080. La famille couvre 13 104 décisions, dont 80 rejets. En isolant A, aucune position ne conclut sur les lignes communes. En B, seules les tables limitées par rôle y échouent. [Positions choisies avant comptage](resultats/04-hypergeom/sentries.csv) · [Détail de toutes les décisions](resultats/04-hypergeom/all.csv)

Le contrôle positif retrouve 100 fois sur 100 les omissions qui évitent un signe choisi et ne donne aucune fausse alerte sur les 100 tirages uniformes. Mais si une fusion avant ce signe rend la ligne difficile à lire, on risque de la retirer de l’échantillon. J’ai reproduit exactement ce mécanisme en écartant de ces **mêmes** tirages uniformes les lignes présentant une telle fusion. Il reste 22 510 lignes sur 30 000 et le test donne **100 fausses alertes sur 100**, sans erreur dans les lignes conservées. Ce contre-exemple montre un risque de biais. Il ne prouve pas que tel est le comportement des transcripteurs. [Essai initial](resultats/01-temoins/positive.csv) · [Contre-exemple](resultats/05-lacunes/selected.csv)

Quand toutes les lignes réintègrent le calcul et qu'on autorise huit signes arbitraires par lacune, le résultat devant `q` persiste en IT et devient indécis en ZL. En ZL, même en imposant 138 entrées par rôle, un budget total de 30 signes indéterminés supplémentaires suffit à faire disparaître la garantie statistique. Cela explique pourquoi le résultat sur le **taux précis** et celui sur **la position des pertes** méritent deux conclusions différentes. [Inventaire](resultats/05-lacunes/data.csv) · [Sensibilité des deux éditions](resultats/05-lacunes/tested.csv) · [Erreurs sur les lignes concordantes](resultats/05-lacunes/disturbance.csv)

## Portée

Un taux plus fort, des pertes coordonnées, des tables qui varient au fil du texte, des groupes de plus de deux composants ou une autre définition des signes restent possibles. Un mécanisme qui introduit des blancs ou modifie les signes doit être testé séparément. Les hypothèses sur les lacunes et la fidélité des groupes marqués comme sûrs restent à contrôler sur le manuscrit. Je n’en tire aucune traduction.

[Protocole](PROTOCOLE.md) · [Étalon](ETALON.md) · [Contrôle des lignes difficiles](LIGNES_DIFFICILES.md) · [Méthode en anglais et reproduction](METHODS.md)
