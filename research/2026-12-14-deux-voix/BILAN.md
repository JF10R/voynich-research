# Quatre épreuves sur le geste, le calendrier et les couleurs

**14 décembre 2026 · Études 109 à 112.** J’ai retrouvé une inscription récurrente à côté de deux dessins et une série de couleurs exactement compatible avec un calendrier. L’une contredit une identification proposée. L’autre admet une explication complète par l’espacement des marques. Aucune des deux ne permet de lire une phrase.

## La même légende sur deux dessins

[Au-dessous du Taureau](https://collections.library.yale.edu/iiif/2/1006203/3050,1270,720,800/full/0/default.jpg) et [à droite des Gémeaux](https://collections.library.yale.edu/iiif/2/1006203/5420,645,690,812/full/0/default.jpg), on trouve deux groupes transcrits `okeey.ary`. Le rapprochement résiste à trois transcriptions. Si l’inscription indiquait à elle seule quel astre gouverne la tranche de dix degrés, il lui faudrait désigner Mercure, la Lune ou Saturne au premier endroit et Jupiter, Mars ou le Soleil au second. On peut retourner les roues dans tous les sens, les deux listes resteront disjointes. [Étude 110, deux autres contradictions et les limites des tables](../2026-12-14-degres-et-astres/RAPPORT.md)

Cette répétition montre qu’on peut retrouver une forme près d’un dessin. Dans ces scènes se côtoient une figure, une étoile, un lien et une place dans un anneau. On ignore à quoi renvoie l’inscription, si elle renvoie à l’un de ces éléments.

## Le calendrier qui peut aussi se dessiner en comptant

Sur [f103r](https://collections.library.yale.edu/iiif/2/1006254/full/full/0/default.jpg), les sept centres rouges occupent les rangs 1, 4, 6, 9, 12, 14 et 17. Le rapprochement signalé par [END](https://end.rito.one/solved/sky.html) est exact après décalage. Sept années particulières d'un cycle de dix-neuf ans prennent ces places. On peut tout aussi bien répartir sept marques le plus régulièrement possible. Les deux méthodes produisent **exactement les mêmes dix-neuf motifs**. Aucun autre segment de dix-neuf étoiles évitant cette page et la lacune du cahier ne reproduit le cycle. [Étude 111, photos et vérification historique sur deux cycles de la table de Denys le Petit](../2026-12-14-rouge-et-lune/RAPPORT.md)

Le [relevé de 324 étoiles](../2026-12-14-rouge-et-lune/INVENTAIRE.md) sépare une petite compagne des 323 marques principales. Pour les paires utilisables dans ZL, prédire la couleur d'après les quatre groupes voisins réussit 64 fois sur 113. En annonçant simplement que le deuxième centre sera rouge, on obtient 76 réussites. Le même outil reconnaît 109 paires de fonctions textuelles sur 120 chez Thomas d’Aquin après suppression des formules, mais n’atteint pas les seuils dans un dialogue d’Alcuin. [Étude 112, exemple sur f103v](RAPPORT.md)

## Que cachent les fins de paragraphes ?

Dans des dépêches chiffrées du XVe siècle, certains signes de fin peuvent servir à remplir l’espace. Si, dans le Voynich, les seize derniers signes correspondaient chacun à une valeur fixe et parcouraient seize valeurs distinctes, il faudrait seize signes différents. On en trouve au plus quatorze dans les 251 fins concordantes examinées. Une règle d’ordre plus souple ne s’étend pas assez bien aux autres bifeuillets. Le test a une faible sensibilité quand l’ajout est rare. [Étude 109, exemple sur f115v](../2026-12-14-remplissage/RAPPORT.md)

## Vérifier le travail

Les quatre séries ont été rejouées depuis une extraction propre du code avec les sources indiquées. Les 89 fichiers de résultats sont identiques octet par octet. Depuis la racine du dépôt, vérifier leur intégrité hors ligne avec Python standard.

```sh
python3 -B research/2026-12-14-deux-voix/verify112.py
```

Le contrôle d’intégrité compare les fichiers au [registre SHA-256](RESULTATS.csv). Il ne refait pas les mesures. Pour rejouer chaque étude, voir les méthodes [109](../2026-12-14-remplissage/METHODS.md), [110](../2026-12-14-degres-et-astres/METHODS.md), [111](../2026-12-14-rouge-et-lune/METHODS.md) et [112](METHODS.md). Les photographies, les transcriptions et les annotations conservées sont des entrées. Leur relecture indépendante reste souhaitable. Les contrôles sur données artificielles et textes connus indiquent ce que chaque test détecte dans des conditions définies. Aucun n’établit la langue du manuscrit.
