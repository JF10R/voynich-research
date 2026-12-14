# 109 · Le scribe remplissait-il les fins de paragraphes en parcourant une table ?

**Aucune des 251 fins dont les deux transcriptions concordent avec leur témoin ne permet de lire seize valeurs différentes, signe par signe, sur les seize dernières positions.** Le maximum est quatorze. L’ordre plus souple appris sur une partie du manuscrit ne se retrouve pas assez régulièrement ailleurs pour annoncer une suite. Les remplissages courts ou irréguliers restent possibles.

## Une ligne que l’on peut vérifier

Sur la [photographie de f115v](https://collections.library.yale.edu/iiif/2/1006275/full/full/0/default.jpg), descendre jusqu’au groupe de trois lignes dont l’étoile a un centre rouge, juste avant l’avant-dernière étoile de la marge gauche. La [troisième ligne, beaucoup plus courte](https://collections.library.yale.edu/iiif/2/1006275/510,2220,1030,380/full/0/default.jpg), est transcrite `ytar.aiin.qoteey.lkchedy` par [ZL](../../voynich_20261028/data/ZL3b-n.txt#L8409) et [IT](../../voynich_20261028/data/IT2a-n.txt#L5384). L’observation de la photographie confirme la disposition, pas la valeur des signes. Le numéro est `f115v.36`. Le bifeuillet T2 appartient à l’apprentissage.

Sur les seize dernières positions avec la [convention de regroupement](order.py), on obtient

```text
a  r  a  ii  n  q  o  t  ee  y  l  k  ch  e  d  y
```

Les positions 1 et 3 portent `a`. Les positions 10 et 16 portent `y`. Même en donnant à une lettre plusieurs graphies, si chaque graphie n’a qu’une valeur, on ne peut donc obtenir seize valeurs toutes différentes. C’est la seule fin à atteindre quatorze formes dans cet ensemble commun. Un signe lu selon le contexte, une coupure différente, une table avec des répétitions ou une erreur de lecture changeraient la question.

## La piste historique

Des [transcriptions de dépêches milanaises de 1446 et 1447](../2026-12-14-messages-en-double/SOURCES.csv) décrivent des signes ajoutés en fin de message. Le [commentaire de l’éditeur](https://github.com/dbourdeau/cyphersolver/blob/5175e69292b3c1a71674773411e48da8ddaaf9b0/targets/visconti1446/texts/closing_groups.md) propose notamment un parcours partiel de signes de la clé. Une telle habitude, si elle était régulière, pourrait fournir un ordre de lecture. L’inspiration est historique. Le modèle strict de seize valeurs et la statistique sont des constructions de cette étude.

Le premier repérage, par un second agent IA, portait déjà sur les pièces 31, 37, 64 et 158. En rétablissant sept suites particulières omises par le découpage de l’étude 107, le calcul détaillé retrouve les quatre fins en première place face aux fenêtres disjointes du corps du message. Dès que l’on autorise un décalage d’un signe, la fin du 64 passe au rang 16 avec le calcul brut et au rang 7 après centrage. La pièce 8, extérieure aux quatre, arrive première aussi. Huit des seize signes y appartiennent à la fin d’une titulature selon le relevé. Si l’on ne conserve que les huit derniers, le score brut passe de 17 à −1 et le score centré de 16,5 à 0,5. La fenêtre est alors deux fois plus courte. Aucune conclusion causale ne découle de ce retrait.

Les quatre cas étaient connus avant le protocole et les fins restantes ne sont pas étiquetées comme des contre-exemples sûrs. Le calcul utilise les signes relevés par l’éditeur. Une expertise des identifications sur chaque pièce originale manque. [Suites rétablies](resultats/02-milan/files.csv) · [Rangs sur 14 dépêches continues](resultats/02-milan/ranks.csv)

## Ce que le test apprenait

Pour chaque paire de graphies, laquelle précède l’autre à sa première apparition ? Je corrige la réponse pour le nombre de fois où chacune est visible. Je compare la fin d’un paragraphe à la fin de la ligne juste au-dessus. Le calcul apprend ces différences sur des bifeuillets puis vérifie l’ordre annoncé sur d’autres. Les témoins partagent la page, la main attribuée, la position en fin de ligne et le nombre de signes retenus. La place disponible et le contenu des deux lignes peuvent différer.

| Cas artificiel, 100 essais par ligne | Ordre détecté | Paires de la table correctement orientées sur 48 000 |
|---|---:|---:|
| Table de 16 valeurs, 2 graphies par valeur | 100 | 48 000 |
| Table sur une fin sur deux en moyenne | 100 | 47 571 |
| Mêmes signes mélangés | 4 | 23 021 |
| Texte ordinaire chiffré sans ajout | 0 | 21 986 |
| Formule constante chiffrée | 100 | 18 444 |

L’ordre des lettres de l’alphabet sert ici uniquement à noter les prédictions après calcul. La formule chiffrée est détectée aussi souvent que la table et ne donne même pas la moitié des orientations alphabétiques. **Un ordre prévisible pourrait être une formule.** Sur un texte artificiel de Timm, en regroupant les lignes par convention, le test ne déclenche rien. L’ajout d’une suite fixe aux mêmes endroits le fait déclencher. [Étalonnage](resultats/01-temoins/summary.json) · [Contrôle Timm](resultats/01-temoins/timm.json)

## Le résultat du manuscrit

| Lecture | Couples admis | Bifeuillets d’apprentissage puis d’évaluation | Positifs en évaluation | Proportion des inversions au moins aussi favorables | Remplacements minimum à positions fixes |
|---|---:|---:|---:|---:|---:|
| ZL | 363 sur 653 | 22 puis 16 | 9 sur 16 | 0,297 | 2 246 |
| IT | 494 sur 687 | 23 puis 18 | 9 sur 18 | 0,770 | 3 007 |
| Concordance des deux fenêtres | 251 | 20 puis 15 | 9 sur 15 | 0,307 | 1 556 |

Ces nombres ne s’additionnent pas. Les mêmes feuillets reviennent. La projection moyenne change même de signe entre ZL et IT. Aucun des trois calculs n’atteint le seuil de 0,01 et les deux tiers de bifeuillets positifs fixés d’avance. Le résultat reste négatif pour les comparaisons entre les deux lignes précédentes et après retrait du dernier groupe là où la longueur le permet. Un second programme retrouve les neuf décomptes en fractions exactes. Pour les remplacements, on additionne 16 moins le nombre de formes distinctes de chaque fin. C’est une borne nécessaire pour le modèle strict, sans estimation du nombre d’erreurs de transcription.

[Situations admises et exclues](resultats/03-fins/sites.csv) · [Fenêtres](resultats/03-fins/windows.csv) · [Résultats par bifeuillet](resultats/03-fins/sheets.csv) · [Neuf décisions](resultats/03-fins/decisions.csv) · [Vérification](resultats/verification.json)

## Aurions-nous vu une pratique occasionnelle ?

J’ai remplacé les vraies fins à une fréquence donnée en conservant leur emplacement, la ligne du dessus et la partition des bifeuillets. Dans chaque essai, le même tirage vaut aux emplacements communs. Les signes artificiels ont leurs propres identifiants. Cette facilité favorise la récupération de l’ordre caché.

| Proportion visée | Détection simultanée ZL et IT sur 100 | Détection sur les seuls couples concordants sur 100 |
|---|---:|---:|
| 10 % | 0 | 1 |
| 25 % | 54 | 79 |
| 50 % | 100 | 100 |
| 100 % | 100 | 100 |

À 10 %, le programme oriente déjà correctement 47 353 paires sur 48 000 dans l’apprentissage commun, car les signes ajoutés n’ont aucun autre usage. La décision globale échoue 99 fois sur 100 dans ce même ensemble. Il faudrait connaître les signes pertinents pour profiter de ce bon classement. Aucun seuil de fréquence ne peut être imputé au manuscrit avec cette manipulation. [Essais](resultats/04-injections/summary.csv)

Le résultat solide concerne les seize valeurs différentes dans les seules fenêtres admises. L’absence d’un ordre transférable au seuil prévu apporte une information plus limitée. Les fins trop courtes, les ajouts variables, les signes aux valeurs multiples et les parcours rares restent ouverts. Le partage des bifeuillets préexistait et le projet avait déjà examiné ces pages. Aucun mot, aucune lettre ni aucune clé du manuscrit n’a été retrouvé.

[Protocole initial](PROTOCOLE.md) · [Étalon](ETALON.md) · [Conventions avant les fenêtres](CADRE.md) · [Technical method and reproduction](METHODS.md)
