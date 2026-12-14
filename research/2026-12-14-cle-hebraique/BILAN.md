# Trois lectures dont on peut vérifier les contraintes

**Études 116 à 118, le 14 décembre 2026.** Elles partent d’une roue médicale réelle, d’un texte latin qui répète un message dans les deux marges et d’une lecture hébraïque publiée. Dans chaque cas, on peut tester quelque chose avant même de donner un sens aux mots.

| Proposition et contrôle | Ce qui résiste à l’essai sur le Voynich |
|---|---|
| [116 · Quatre couples de qualités](../2026-12-14-roue-des-qualites/RAPPORT.md). Les trois premiers couples de la roue inférieure du Walters W.73 suffisent à compléter le quatrième. | Aucun découpage testé ne donne la répétition attendue autour des quatre personnages de f85r2. Une solution sur f86v3 dans deux relevés est égalée ou dépassée dans 557 et 424 des 999 mélanges de chaque relevé. L’autre façon de dessiner la roue avec un mot entre deux secteurs reste possible. |
| [117 · Deux messages identiques en marge](../2026-12-14-double-acrostiche/RAPPORT.md). Sur 12 lettres tenues à l’écart dans la préface d’Aldhelm, on peut en prévoir neuf, toutes correctes. | Aucune des 9 824 configurations de 36 rangs ne permet une bijection fixe. Même en laissant plusieurs signes désigner une lettre, on ne peut écrire que cinq lettres différentes au plus en ZL et trois en IT, contre quinze chez Aldhelm. Les limites des vers pourraient différer des lignes. |
| [118 · La première ligne en hébreu](RAPPORT.md). [MiDRASH](https://mssearch.midrash.eu/) a fourni un vrai manuscrit où l’on retrouve les 32 versets de quatre strophes sur 18 lignes quand le texte est connu. Sur des passages chiffrés à clé cachée, le lecteur ne passe pas tous les seuils. | Avec le ḥet imprimé, deux mots suffisent à la contradiction. Avec le tav d’une autre publication, quatre clés partielles conviennent, mais elles ne prédisent pas la suite mieux que les contrôles ne permettent de l’attendre. Les [six vérifications sur photos](PHOTOS.md) montrent aussi combien la limite d’un mot peut changer le verdict. |

Ces trois conclusions exigent les règles de lecture spécifiées dans les rapports. Aucune ne fournit un mot traduit. Les feuillets sont déjà connus, les expériences avec textes cachés évaluent la méthode seulement.

## Vérification

Les trois séries ont été réexécutées à partir d’extractions séparées du dépôt avec les références locales indiquées. Les 50 sorties numériques sont identiques octet pour octet. Les relevés visuels demeurent ceux des expériences. Pour contrôler l’intégrité des fichiers présents depuis la racine, exécuter `python3 -B research/2026-12-14-cle-hebraique/verify118.py`. Ce contrôle hors ligne utilise le [registre des tailles et empreintes](RESULTATS.csv).

[Reproduire 116](../2026-12-14-roue-des-qualites/METHODS.md) · [Reproduire 117](../2026-12-14-double-acrostiche/METHODS.md) · [Reproduire 118](METHODS.md) · [Bilan précédent](../2026-12-14-herbier-en-vers/BILAN.md)
