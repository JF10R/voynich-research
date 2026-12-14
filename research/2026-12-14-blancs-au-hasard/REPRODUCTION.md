# Vérifier les études 102 à 108

## Intégrité des résultats

Depuis la racine du dépôt, avec Python 3 sans optimisation, sans accès réseau et sans dépendances supplémentaires, on peut vérifier tous les fichiers sous les sept répertoires `resultats` et le diagramme `ordre.svg` de l’étude 105.

```sh
python3 -B research/2026-12-14-blancs-au-hasard/check_series.py
```

Le [registre de 509 empreintes](RESULTATS.csv) couvre les fichiers de résultats et la figure. La commande relit les octets, leurs tailles et leurs SHA-256. Pour vérifier l’origine du registre, utiliser le même commit Git que pour les rapports. La commande ne refait aucune expérience.

## Recalcul

Dans une copie de travail séparée, exécuter les commandes décrites dans chaque méthode depuis le dossier de l’étude. Les programmes produisent des fichiers sous `resultats`. Conserver les téléchargements et les exécutables dans des dossiers externes. Chaque étude indique les fichiers ou les résultats antérieurs nécessaires. Les adresses peuvent changer et une réponse HTML ou une image peut évoluer à adresse inchangée.

| Étude | Fichiers sous contrôle | Méthode, entrées et portée |
|---|---:|---|
| 102 | 16 | [Rotation](../2026-12-14-rotation-des-signes/METHODS.md). La vérification du manuscrit utilise les éditions et le partage de bifeuillets déjà dans le dépôt. L’étalonnage et les deux images demandent des entrées externes. |
| 103 | 9 | [Vents](../2026-12-14-rose-des-vents/METHODS.md). Passer le dossier des quatre images à `rays.py` pour contrôler également leurs empreintes. Les noms du témoin historique sont des relevés éditoriaux. |
| 104 | 56 | [Textes de référence](../2026-12-14-codes-et-passages/METHODS.md). C++17 et Python. Les ressources des études antérieures et les documents ajoutés servent à construire l’index externe. Exécuter aussi les deux commandes de l’étape 14. |
| 105 | 25 | [Calendriers](../2026-12-14-calendrier-syllabique/METHODS.md). HTML, photographies, trois éditions, lxml et programme Z3. Les contrôles sur les indices des syllabes sont aussi possibles sans retélécharger les éditions. |
| 106 | 311 | [Tables](../2026-12-14-tables-inconnues/METHODS.md). Le premier bloc vérifie les témoins de calcul fournis, le deuxième cherche des solutions et peut conserver celles déjà optimales. |
| 107 | 42 | [Dépêches](../2026-12-14-messages-en-double/METHODS.md). Compiler la bibliothèque C++ hors du dépôt. Les 16 relevés Git épinglés, deux textes témoins et deux images sont référencés. |
| 108 | 50 | [Espaces](METHODS.md). Les deux vérifications du taux et de la sélection utilisent des témoins différents. La vérification des preuves numériques est séparée de l’optimisation. |

**Portée du contrôle interne.** Les programmes ont été repassés dans une extraction séparée de l’historique local, avec les entrées externes déjà disponibles. Pour les tables de l’étude 106, la vérification des constructions et des certificats porte sur les témoins fournis. Réutiliser une construction optimale ne constitue pas une redécouverte indépendante. De même, relire un hachage d’image ne répète pas l’observation visuelle. Une lecture attestée sur des témoins historiques doit être distinguée des lectures de référence introduites par le chercheur, des expériences sur les codes simulés et du texte à déchiffrer.

[Retour à la synthèse](BILAN.md)
