# Le Voynich peut-il être un texte suivi noté mot pour mot ?

16 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Rectification du 14 décembre 2026, étude 104.** L’expérience initiale a été conduite les 8 et 9 décembre, comme l’explique la [note de datation](../../DECOUVERTES.md). Les comptes sont conservés. Le rapport ne permet pas d’écarter tous les répertoires. Il est invariant sous une substitution bijective à ordre, pagination et frontières inchangés. Lorsqu’un mot peut s’écrire de plusieurs façons, il peut monter ou descendre. [Contre-exemple de l’étude 84](../2026-12-12-initiales-masquees/resultats/14-repetitions/proof-by-example.json) · [Nouvelles bornes sur des copies exactes](../2026-12-14-codes-et-passages/RAPPORT.md)

**Résultat descriptif.** Pour 47 extraits latins et italiens, le rapport va de 0 à 0,243 avec une médiane de 0,02. Dans les quatre extraits du Voynich, il va de 1,041 à 1,163. Sur les flux entiers, il va de 1,065 à 1,237. Ces extraits se distinguent nettement sur cette mesure.

Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `4b381e1`).

## Pourquoi ce test

Dans un **répertoire bijectif**, à chaque groupe correspond un seul mot et à chaque mot un seul groupe. Cette règle conserve l’identité des mots et leur ordre. Elle suggère un test qui ne demande pas d’en connaître la lecture.

## Mesure

On divise le nombre de voisins identiques dans une page par l’attente calculée en permutant les mots de la page. Les comptes sont agrégés avant division. Une valeur de 1 indique l’égalité avec l’attente sur ce seul critère. Le programme d’origine supprime les mots illisibles avant le compte, ce qui peut rapprocher des mots séparés sur le parchemin. Son témoin de Timm et Schinner inclut les lignes d’en-tête. [Rejeu historique](../2026-12-12-initiales-masquees/resultats/14-repetitions/historical.json)

## Résultats

| Texte (environ 9 000 mots) | Répétitions observées | Attendues par hasard | Rapport |
|---|---:|---:|---:|
| 47 textes latins et italiens, minimum | — | — | 0,00 |
| 47 textes latins et italiens, médiane | — | — | 0,02 |
| 47 textes latins et italiens, **maximum** (Salluste) | — | — | **0,24** |
| Générateur de Timm et Schinner (sans message) | 88 | 98,9 | 0,89 |
| **Voynich A**, ZL | 81 | 77,8 | **1,04** |
| **Voynich B**, ZL | 91 | 79,5 | **1,15** |
| **Voynich A**, IT | 90 | 78,3 | **1,15** |
| **Voynich B**, IT | 92 | 79,1 | **1,16** |

Sur le texte entier, le rapport est de 1,07 (A) et 1,22 (B) pour ZL. Le panel couvre la prose technique (Pline, Columelle, Caton, Varron, Vitruve), l'encyclopédie d'Isidore, l'histoire, la philosophie, les vers de Dante et de l'Arioste, et des romans. [Détail par texte](RESULTATS.json)

La règle fixée déclarait l'idée écartée si le Voynich dépassait le maximum du panel pour A et B dans les deux transcriptions. Il le dépasse quatre à cinq fois.

La version initiale affirmait à tort qu’autoriser plusieurs graphies ne pouvait que diminuer ce rapport. L’espérance au dénominateur change également. Les nombres bruts d’égalités forcées restent utilisables sous les conditions décrites dans [la démonstration](../2026-12-14-codes-et-passages/AUDIT.md).

Aux distances 2 et 3, la mesure ne sépare rien : certains vrais textes y dépassent largement 1 (tournures du type « et… et… »), et le Voynich aussi.

## Ce que cela dit, et ne dit pas

- Les extraits testés n’ont pas le même rapport. Un autre texte, des limites de pages différentes ou une table qui accepte des variantes restent possibles.
- Sur cette mesure, il se comporte comme le texte du générateur sans message.
- Le panel ne contient ni liste pure, ni table de nombres, ni litanie. Un contenu de ce genre pourrait répéter davantage.
- Seuls le latin et l'italien sont représentés.
- Un répertoire qui changerait aussi l'ordre des mots n'est pas couvert.

## Récapitulatif historique des hypothèses de cette série

Les verdicts ci-dessous sont limités aux modèles, langues et transcriptions des expériences citées. Le [bilan plus récent](../../DECOUVERTES.md) inclut les révisions ultérieures.

| Idée | Verdict | Étude |
|---|---|---|
| Un mot = une ou deux lettres | écartée (B, latin) | 8 décembre |
| Un signe composé = une lettre | écartée | 13 décembre |
| Idem avec signes nuls ou abréviations | écartée | 14 décembre |
| Idem avec mots à l'envers, signes déplacés, anagrammes | écartée | 15 décembre |
| Un mot = un mot d'un texte suivi | écart entre les extraits testés, généralisation retirée | cette étude et [rectification](../2026-12-14-codes-et-passages/RAPPORT.md) |
| Liste, table de nombres ou notation propre | non testable par ces moyens | — |
| Texte fabriqué sans message | compatible avec toutes les mesures | — |

Aucune lecture n’a été obtenue. Le rapport ne mesure pas la probabilité d’une langue ou de l’absence de message.

## Reproduction

La commande d’origine ci-dessous suppose l’ancienne arborescence et son fichier Dante. Dans le dépôt actuel, utiliser le [rejeu de l’étude 84](../2026-12-12-initiales-masquees/src/repeats.py) ou la [reconstruction des 47 extraits](../2026-12-14-codes-et-passages/METHODS.md).

```sh
python3 repetition.py "$T" RESULTATS.json
```

Quelques secondes.
