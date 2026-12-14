# 97 · Deux bits ne donnent pas la clef

**Sur les bifeuillets de test, deviner le signe le plus fréquent après celui que l'on vient de voir réussit dans 47,65 % des cas.** Sur l'ensemble de la prose retenue, `q` est suivi de `o` 4 768 fois sur 4 874, tandis qu'après `o` l'option la plus fréquente, `k`, ne représente que 5 118 des 19 148 cas. La prévisibilité varie beaucoup selon le signe. Il s'agit de caractères de la transcription EVA, sans attribution phonétique. [Fréquences détaillées](resultats/01-bits/following.csv).

Sur 28 711 groupes de prose ZL stricte, 6 043 segments et 166 044 transitions, espace conservé, l'entropie du caractère suivant sachant le précédent vaut **2,07139 bits**. Cela correspond à l'incertitude d'environ 4,20 possibilités équiprobables, en moyenne géométrique. Les valeurs de notre banc, avec la même répartition du nombre de mots entre segments, sont 3,31 en anglais, 3,34 en latin et 3,15 en italien. Le simple fait de doubler systématiquement chaque lettre latine fait passer la valeur à 2,63 sans perte d'information. La comparaison dépend du codage. [Table](resultats/01-bits/entropy.csv) · [Sources et littérature](PROTOCOLE.md).

## Deux démonstrations différentes

**1. Le même chiffre pour des textes très différents.** À l'intérieur de chaque segment on peut redistribuer les transitions en conservant le premier signe, le dernier et chaque paire dans son sens. [Une réalisation](resultats/01-bits/pair_witnesses.json) modifie 23 971 des 28 711 positions de mots. 6 990 occurrences produites n'existaient même pas sous cette forme dans le corpus. L'entropie reste exactement la même, puisqu'elle dépend uniquement du tableau préservé. L'expérience ne dit pas comment le Voynich a été produit.

**2. Ce que la table de paires ne reproduit pas.** Prenons un copiste qui choisit la longueur et la place de chaque groupe, puis consulte, indépendamment pour chaque groupe, une table de transitions adaptée à la page, au rang, à la longueur et à la place sur le segment. Si seul le dernier signe compte dans cet état, on doit pouvoir échanger les fins entre deux groupes qui se rejoignent sur le même signe central. Toutes les paires nécessaires au modèle sont conservées. On demande combien de groupes ainsi obtenus existaient sur d'autres bifeuillets.

Par exemple, à [f89v1.17](resultats/04-temoins/transfer-1.csv) les deux groupes `dolchey dalshdy` peuvent devenir `dolshdy dalchey` en échangeant les fins après `l`. Les deux premiers figurent dans le lexique de référence. Aucun des deux nouveaux n'y figure. Sous la règle d'échange, chaque réaffectation admissible a la même probabilité conditionnelle. Le [calcul](resultats/03-test/scores.csv) porte sur toutes, et non sur cet exemple choisi après coup.

| Mémoire du modèle | Groupes attestés | Attente | Gain | Bifeuillets favorables | Décision |
|---|---:|---:|---:|---:|---|
| Un signe groupé | 4 043 / 4 694 | 3 948,66 | +2,01 points | 17/22 | Rejet du modèle défini |
| Deux signes groupés | 1 310 / 1 536 | 1 291,76 | +1,19 point | 12/21 | Abstention |

Avec un signe, p = 2,37 × 10⁻¹⁶. L'écart, de faible amplitude, se retrouve dans les deux classes A et B et dans IT. Avec deux signes, p = 0,00267, mais il fallait au moins 14 bifeuillets favorables. L'[exigence de dispersion](SEUILS.md) compte même quand la probabilité est petite. [Décisions](resultats/03-test/decision.json) · [Exemples et contrôles d'invariance](resultats/04-temoins/proof.json).

## Pourquoi ce résultat ne démontre pas un message

Pour chaque mémoire, 3 des 1 000 témoins nuls et les 1 000 témoins avec accord forcé déclenchent le rejet. Les trois textes lisibles passent aussi. **Un programme sans message qui recopie une partie de sa propre sortie réussit lui aussi.** Le contrôle artificiel Echo obtient 384/384, contre 196,8 attendus. Le texte Timm du dépôt et un tirage des programmes 6A et 4b présentent également un excès. [Témoins](resultats/02-tables/controls.csv) · [Étalonnage](resultats/02-tables/gate.json).

On peut donc défendre une contrainte plus riche que la dernière unité seule dans cette famille de tables. Elle peut notamment venir d'un stock de formes, d'une copie locale, de règles de combinaison, d'un système d'écriture ou du traitement de la transcription. Elle ne privilégie à elle seule aucune langue, aucun chiffre particulier ni la présence ou l'absence de sens.

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
