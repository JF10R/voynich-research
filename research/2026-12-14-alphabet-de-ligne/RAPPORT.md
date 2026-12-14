# 101 · Le premier signe change-t-il l'alphabet de la ligne ?

**Le contrôle décisif a échoué sur des textes dont on connaît la clef.** Sur des passages latins et italiens mis en regard, les deux lecteurs améliorent le score dans 40 cas sur 40 et aucun n'atteint l'exigence de récupération de la permutation. Leur appliquer le Voynich et publier la meilleure correspondance aurait été trompeur. Les deux recherches de clef se sont arrêtées aux témoins.

L'[observation de RemoteFox et Bystroushaak](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/remotefox/remotefox_analyza_kola_pokusy.md#L241-L245) sur la main 1 a suggéré une question précise. Si l'initiale indique deux réglages différents d'un même alphabet circulaire, le passage de l'un à l'autre devrait déplacer **tous** les signes. Si les deux ensembles contiennent une écriture comparable, on s'attend à retrouver davantage de paires voisines en appliquant une telle correspondance. Le [disque d'Alberti](https://www.cs.trincoll.edu/~crypto/historical/alberti.html) fournit une analogie. Son [traité de 1466–1467](https://dm.unife.it/divulgazione/2010/de_componendis_cyfris.php) est postérieur à la [plage de datation du parchemin](https://www.voynich.nu/papers/Carbon_GH_2009.pdf#page=3). La date du support ne date pas directement le texte. Le test ne suppose ni la présence d'un disque ni la connaissance d'Alberti.

## Récupérer la vraie règle avant de l'utiliser

Sur les mêmes longueurs de lignes, des passages non chevauchants des moitiés finales des deux livres de référence sont encodés par des alphabets anonymes. Il faut identifier la permutation relative appliquée aux symboles sur au moins 80 % des positions de contrôle **et** améliorer le score sur le passage suivant sans réajuster la clef. L'un des lecteurs impose le déplacement complet, l'autre autorise les signes fixes.

| Contrôle | Déplacement imposé | Permutation libre |
|---|---:|---:|
| Rotation cachée, latin | 24/40 | 24/40 |
| Rotation cachée, italien | 27/40 | 27/40 |
| Rotation, deux langues différentes | 0/40 | 0/40 |
| Rotation, texte artificiel Timm | 11/16 | 11/16 |

Il fallait au moins 32/40 dans chaque langue. Avec un alphabet identique sur les deux passages de même langue, le lecteur libre donne aussi des gains de score dans 1/40 et 2/40 cas. Le test de la borne ci-dessous identifie seulement 6/40 et 11/40 cas identiques, et zéro cas avec rotation dans chaque langue. Sa sensibilité est elle aussi trop faible. [Mesure](MESURE.md) · [368 essais](resultats/01-calibration/trials.csv) · [Comptage](resultats/01-calibration/control.csv) · [Décision avant la cible](DECISION.md).

## Ce que l'on peut tout de même prouver sans apprendre de clef

En IT, main 1, comparer les lignes en `d` et en `y` après suppression de leurs deux premiers groupes et des espaces. Par exemple [f16r.3 et .7](../../voynich_20261028/data/IT2a-n.txt#L384). Appariement sur le même panneau, troncature à la même longueur, exclusion de f49v. Les unités groupent entre autres `ch`, `sh` et les séquences de traits. Compter chaque rencontre d'une paire ordonnée d'unités dans les deux ensembles. Une paire qui apparaît deux fois d'un côté et trois fois de l'autre donne six rencontres.

| Données | Paires de lignes | Bifeuillets | Signes par côté | Sans changement | Plafond de tout changement sans signe fixe |
|---|---:|---:|---:|---:|---:|
| Premier lot | 27 | 9 | 553 | 5 128 | 4 467 |
| Second lot | 43 | 10 | 796 | 12 224 | 10 761 |
| Réunion | 70 | 19 | 1 349 | 32 537 | 26 669 |

La réunion compte aussi les rencontres entre lots. Ces ensembles avaient déjà été vus. Le [certificat](resultats/02-bornes/witness.json) et sa [vérification indépendante](VERIFICATION.json) prouvent que **toute permutation sans point fixe fait moins bien que l'identité pour ce score et ces lignes**. La comparaison accepte plus de possibilités qu'une simple rotation. Elle ne démontre pas l'impossibilité historique d'un chiffrement. Les groupes de lignes peuvent différer de sujet ou de rôle, des signes peuvent rester fixes et les unités peuvent être inadéquates.

L'[inventaire complémentaire](resultats/02-bornes/bounds.csv) donne l'inégalité pour 32 des 36 regroupements sur les deux lots réunis. ZL main 1 reste indécis pour `d/s` et `y/s`, dans les deux découpages. Ces 36 comparaisons se recouvrent. Elles n'apportent pas 36 confirmations indépendantes. **Aucune correspondance apprise n'est proposée pour le manuscrit.**

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
