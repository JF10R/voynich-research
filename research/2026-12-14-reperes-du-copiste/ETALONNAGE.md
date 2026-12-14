# Décision de faisabilité avant les cibles

La [simulation](resultats/03-calibration/simulations.csv) autorise la comparaison des deux repères sur l'ensemble, **aucune décision spécifique aux dessins**.

| Famille et effectif | X retrouvé si on demande 25 % de X | R retrouvé si on demande 25 % de R | Choix à tort sans reprise | Choix en mélange équilibré |
|---|---:|---:|---:|---:|
| Graphies Voynich, 681 | 983 | 953 | 12 | 10 |
| Graphies Voynich, 42 | 175 | 89 | 12 | 4 |
| Latin, 681 | 999 | 999 | 13 | 14 |
| Latin, 42 | 216 | 143 | 17 | 10 |

Chaque case rapporte un nombre sur 1 000 **expériences**, et non sur 1 000 mots. Une expérience complète porte sur 681 ou 42 positions et les calculs réutilisent des sources. Les tirages à deux alphabets emploient les mêmes indices pseudo-aléatoires dans la grille. Modifier un mot de la source peut changer la longueur de la cible. Les cas sans contrepartie de cette longueur gardent la cible neutre. Pour les graphies Voynich, des 170 299 substitutions X demandées sur 681 000 occasions au niveau 25 %, 162 508 ont effectivement lieu. Pour R, 160 230 sur 169 854. À 10 %, la réussite sur l'ensemble n'est plus que de 330 et 279 sur 1 000.

Ces contrôles vérifient une reprise à un signe de différence, avec substitutions sans règle linguistique. La ligne d'arrivée n'est pas réécrite pour produire les positions physiques. Ils ne garantissent aucune puissance contre un mélange, une copie à plus longue distance, un biais de sélection ou des corrections informées. Le critère de sensibilité avec substitutions demandait ≥ 800 sur 1 000. Les diagnostics sont conservés même en cas d'abstention. [Règles](DECISION.md) · [Vérification des positions](LECTURE.md).
