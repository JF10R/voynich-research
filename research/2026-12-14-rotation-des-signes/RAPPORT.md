# 102 · Le scribe changeait-il de signe à tour de rôle ?

**Sur 917 lignes lues de la même façon dans les deux transcriptions, cette règle stricte ne peut pas expliquer 26 543 des 29 814 positions de signes regroupés.** Même en changeant la table à chaque vue et en laissant le copiste repartir où il veut dans la rotation à chaque ligne. Le calcul concerne des unités de transcription. Il laisse possibles des signes à valeur unique, des variantes choisies librement et des procédés plus complexes. Aucune valeur de lecture n’est découverte.

## Deux lignes qui permettent de vérifier le raisonnement

Imaginons que le scribe note une même valeur tantôt par `A`, tantôt par `B`, en alternant. D’autres signes peuvent s’intercaler. Entre deux `A` successifs, il faut alors lire un seul `B`. La contrainte reste vraie pour chaque partenaire si la liste contient trois signes ou davantage et qu’on en fait toujours le tour dans le même ordre.

Sur [f76v, ligne 32, groupes 4 à 6](https://collections.library.yale.edu/iiif/2/1006211/820,2390,1520,240/full/0/default.jpg), la ligne centrale du recadrage donne `chedy qokaiin chedy`. Sur [la même vue, ligne 41, groupes 3 à 5](https://collections.library.yale.edu/iiif/2/1006211/920,2935,1175,240/full/0/default.jpg), la ligne du bas donne `chedy qokedy chedy`. Si le groupe entier `chedy` avait un partenaire obligé, il faudrait que ce partenaire soit à la fois `qokaiin` et `qokedy`. Avec une graphie distincte par membre, c’est impossible sur cette page. Changer le point de départ à chaque ligne n’y change rien.

J’ai examiné ces deux détails de Yale après la recherche des contre-exemples. Les groupes extérieurs se ressemblent et le milieu diffère. [Cinq transcriptions](resultats/03-f76v/readings.csv), y compris trois écrites dans d’autres alphabets de travail, donnent le même constat. Ces lectures portent toutes sur le même original. Elles ne garantissent ni l’identité intentionnelle de tous les traits ni le statut de mot. Cet exemple illustre la preuve à l’échelle d’un groupe entier, distincte de celle à l’échelle d’un signe.

## Ce que le calcul exclut

Sur 3 850 lignes P0 de classes A ou B dans ZL et 3 849 dans IT, le [noyau concordant](resultats/02-lignes/coverage.json) retient 917 lignes simples, 165 vues et 48 bifeuillets. Les incertitudes, les interruptions par un dessin et les désaccords de lecture ont ainsi un coût important. On examine chaque graphie répétée dans une ligne, puis tous ses partenaires possibles dans le domaine où la même clé doit s’appliquer. Les lignes peuvent toutes redémarrer indépendamment.

| Domaine d’une clé | Positions incompatibles sur 29 814 signes regroupés | Positions incompatibles sur 6 740 groupes entiers |
|---|---:|---:|
| Vue | 26 543 | 271 |
| Bifeuillet identifié par le fichier | 28 631 | 581 |
| Main attribuée | 29 672 | 1 544 |
| Classe de Currier | 29 788 | 1 771 |

Les positions sont celles des formes qui ne peuvent avoir **aucun** partenaire. Les effectifs restants donnent un plafond, pas le nombre de signes qui alternent effectivement. Avec une clé par classe, sur les 26 positions de signes regroupés encore libres, 15 sont en A et 11 en B. En EVA non regroupé, la borne par vue est 33 001 sur 35 543. Les [sensibilités sur chaque édition et différents découpages](resultats/02-lignes/totals.csv) restent distinctes. Les 7 226 [certificats](resultats/02-lignes/witnesses.csv) revérifiés par un second programme couvrent plusieurs de ces calculs qui se recoupent.

Dans le même noyau, si l’on imposait spécifiquement `ch` et `sh` comme partenaires, on compterait 439 transitions fautives en A et 936 en B, soit au moins 220 et 468 modifications unitaires des suites extraites. Pour `k` et `t`, les minima sont 119 et 574. Pour `chedy` et `shedy` en B, 12. On ne peut pas les additionner. Une seule modification de transcription peut parfois modifier le découpage lui-même. [Erreurs par paire](resultats/02-lignes/pairs.csv) · [Exclusions par bifeuillet](resultats/02-lignes/sheets.csv)

## Peut-on retrouver une vraie rotation ?

L’emploi de plusieurs équivalents pour quatre voyelles est attesté à Mantoue en 1401 selon [Jara-Vera et Sánchez-Ávila](https://www.mdpi.com/2227-7390/9/18/2183). Rien dans cette référence n’impose le tour de rôle. La recherche de cycles a des antécédents rappelés par [Oranchak, Blake et Van Eycke](https://arxiv.org/html/2403.17350v1).

- Dans le chiffre résolu Z408, un seul des 8 855 quadruplets admissibles donne le cycle exact sur le premier tiers. `9 P U k` prédit les 15 occurrences suivantes dans le deuxième tiers, dont les sept entrées de ligne concernées. Un redémarrage fixe n’en donne que deux. Le cycle se rompt à la ligne 18, colonne 14. Parmi les onze paires qui tenaient sur les deux premiers tiers, trois rassemblaient des valeurs différentes. Le cas était connu avant le test. [Table de lecture](https://zodiackillerciphers.com/408/key.html) · [Transcription](https://zodiackillerciphers.com/wiki/index.php?title=Webtoy%27s_transcription_scheme) · [Décompte](resultats/01-temoins/projection.json)
- Sur 40 nouveaux tirages par niveau dans la [Vulgate](https://ebible.org/Scriptures/latVUC_vpl.zip), avec réponses cachées au détecteur, il retrouve **400 des 400 paires** injectées pour des lettres courantes, seulement **94 sur 400** pour des mots. Les quatre contrôles négatifs ne déclenchent aucune alerte. Le compteur sans message donne également les 400 paires. Le test détecte un mécanisme et peut donc réussir sans contenu. [Mesures complètes](resultats/01-temoins/controls.json)
- Les séries de lignes simples du Voynich n’ont fourni **aucun candidat dès la première partie**. Dans la segmentation principale, cela concerne 210 paires fréquentes en A et 276 en B pour ZL, 276 et 351 pour IT. Aucune paire n’a donc fait l’objet d’une prévision sur la seconde partie. Le fichier des prévisions est volontairement vide hors en-tête. Au niveau des mots, le contrôle manque de sensibilité et on s’en tient aux contradictions locales. [Sélection par étape](resultats/02-lignes/selection.csv)

**Limite.** Il suffit d’une entorse pour réfuter une rotation sans entorse. Une variante intermittente, un autre alphabet, une remise à zéro au milieu de la ligne ou le double emploi d’une forme pourraient produire d’autres résultats. La méthode ne fournit aucun argument pour ou contre une langue en général.

[Plan de départ](PROTOCOLE.md) · [Méthode et reproduction en anglais](METHODS.md)
