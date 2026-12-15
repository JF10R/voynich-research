# Deux vérifications que l’on peut faire sur les photographies

**Études 119 et 120 · 14–15 décembre 2026.** Aucune lettre du manuscrit n’est identifiée. On peut en revanche dire où deux façons de le lire rencontrent une difficulté.

## 119 · La force d'une barre

Regarder [f2v.3](https://collections.library.yale.edu/iiif/2/1006079/665,793,1596,140/full/0/default.jpg) puis [f47v.10](https://collections.library.yale.edu/iiif/2/1006167/1855,2627,471,119/full/0/default.jpg). Deux groupes `chol chody` se suivent. Dans la première image, la barre du second est plus forte. Dans la suivante, elle est plus pâle. Trois lecteurs IA qui ne voyaient que les signes ont indiqué les mêmes directions. Sur les 26 paires de transfert, la mesure donne sept victoires au signe que l’on attendait plus fort, deux égalités et dix-sept inversions. La remarque incertaine de Hannig ne donne pas une distinction m/n stable pour ces groupes.

[Rapport et exemples](../2026-12-14-barre-du-scribe/RAPPORT.md) · [Étalonnage](../2026-12-14-barre-du-scribe/ETALON.md) · [Sources](../2026-12-14-barre-du-scribe/CREDITS.md)

## 120 · Un seul tour d’alphabet

Sur [f14r.3](https://collections.library.yale.edu/iiif/2/1006100/1110,618,409,91/full/0/default.jpg), un rond suivi d’une boucle revient deux fois. Si les exemplaires de chaque lettre se suivent sur un cercle, les deux ronds et les deux boucles ne peuvent alterner ainsi, sauf s’ils sont confondus, muets, répartis sur deux mots ou mal transcrits. J’ai accordé aux groupes un ordre différent à chaque fois, un cinquième des signes muets et jusqu’à un cinquième des lettres pour une seule valeur. Même alors, dans la transcription Currier CD, au moins 244 groupes sur 6 919 en A et 334 sur 8 801 en B doivent échapper à la règle. La plupart des autres réarrangements possibles restent en dehors du test.

[Rapport](RAPPORT.md) · [Quinze photos et variantes](PHOTOS.md) · [Comment les limites ont été vérifiées](VERIFICATION.md)

## Reproduction

Les 34 fichiers de résultats ont été recalculés depuis des copies extraites de l’historique du dépôt et comparés octet pour octet avec les sorties initiales. Les jugements visuels de l’étude 119 restent les décisions enregistrées. La [vérification des empreintes](RESULTATS.csv) s'exécute hors ligne depuis la racine avec `python3 -B research/2026-12-14-ordre-des-signes/verify120.py`. Le recalcul exige les entrées indiquées dans les méthodes [119](../2026-12-14-barre-du-scribe/METHODS.md) et [120](METHODS.md).
