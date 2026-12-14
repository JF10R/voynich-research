# 112 · Peut-on reconnaître la couleur d’une étoile en lisant la ligne voisine ?

**Sur 113 paires, le texte donne 64 bonnes réponses. Annoncer systématiquement la deuxième étoile en donne 76.** L'hypothèse d'un contraste stable et prononcé entre les ouvertures des deux sortes de notices ne franchit pas les contrôles. Le test manque aussi d'assurance pour reconnaître deux interlocuteurs dans un véritable dialogue médiéval.

[Hypothèses](PROTOCOLE.md) · [Décisions avant les scores](DECISIONS.md) · [Résultats des témoins](TEMOINS.md) · [Méthode et reproduction](METHODS.md)

## Exemple visible sur f103v

[![Deux étoiles à gauche du début de deux paragraphes sur f103v, Yale, MS 408](https://collections.library.yale.edu/iiif/2/1006255/370,332,1410,485/full/0/default.jpg)](https://collections.library.yale.edu/catalog/2002046?child_oid=1006255)

Sur le [détail de Yale](https://collections.library.yale.edu/iiif/2/1006255/370,332,1410,485/full/0/default.jpg), regarder les deux grands signes à trait horizontal, au départ de la ligne face à chaque étoile. La première zone est tachée, les deux centres sont différents. Voici la lecture conventionnelle des quatre premiers groupes.

| Position | [ZL](../../voynich_20261028/data/ZL3b-n.txt#L6775-L6781) | Centre |
|---|---|---|
| f103v.5 | `pcheor.olkeey.cheky.qokshdy` | clair |
| f103v.9 | `pchal,shal.shorchdy.okeor` | rouge |

La virgule représente un espacement incertain. En la traitant comme une coupure, les deux éditions donnent les mêmes groupes. Les deux ouvertures commencent par `pch`. Le classement fondé sur les autres bifeuillets **inverse les couleurs** sur cette paire dans les deux éditions principales. C’est un exemple d’échec choisi après mesure. La photo permet de contrôler le voisinage. Elle ne garantit aucune lecture sonore.

## La question posée à l’ensemble

Les centres alternent souvent, mais des pages commencent par le clair, d’autres par le rouge. J’ai comparé deux ouvertures voisines sur une même page, de la même main attribuée, l’une face à un rouge et l’autre face à un clair. Le programme essaie de reconnaître laquelle va avec le rouge en utilisant uniquement les quatre premiers groupes, leurs débuts et leurs fins. Il retire du calcul tout le bifeuillet sur lequel il est interrogé.

Les [323 étoiles principales](resultats/02-liens/stars.csv) donnent 145 paires candidates après retrait de la première étoile de chaque page, sans réemploi. Dans ZL, sept ont la même couleur, 24 autres ont une ouverture insuffisamment sûre et une traverse un changement de main attribuée à f115r. Il reste 113 décisions.

| Comparaison | ZL | IT |
|---|---:|---:|
| Toutes les paires retenues | 64/113 | 72/136 |
| Deux débuts de paragraphe explicites | 43/86 | 42/99 |
| Les deux lignes sont les plus proches des centres selon les coordonnées | 37/67 | 41/84 |
| Prédire toujours la deuxième sur le premier ensemble | 76/113 | 93/136 |

Sur ZL le bon classement vaut 22/37 quand la première est rouge et 42/76 quand c’est la seconde. Aucun des deux taux ne dépasse 60 %. Sur les 64 façons de renverser ou de garder les couleurs de chaque bifeuillet, 4 donnent une cohérence au moins aussi élevée. Sur les seuls débuts de paragraphe explicites, c'est 26 sur 64. La répartition des rangs reste un facteur de confusion. [Décisions](resultats/03-transfer/classification.csv) · [Contrôle de position](resultats/03-transfer/order.csv) · [Exclusions](resultats/03-transfer/eligibility.csv)

## Ce que ce résultat écarte réellement

Dans la [Somme théologique](https://www.thelatinlibrary.com/aquinas/q1.2.shtml), après avoir caché les formules introduisant le contre-argument et la réponse, le même test classe correctement 109 paires sur 120. Il reste de nombreuses façons stéréotypées d'introduire une citation. Chez [Alcuin](https://www.thelatinlibrary.com/alcuin/rhetorica.shtml), une fois les initiales des locuteurs retirées, il ne dépasse pas les critères annoncés. Les deux rôles y existent pourtant.

Sur le Voynich, on ne retrouve donc aucune séparation des ouvertures aussi nette que dans ce contrôle scolastique, avec cette transcription et cette façon d’associer les étoiles aux lignes. On ne peut exclure ni un dialogue, ni des catégories s’exprimant plus loin, ni un procédé qui ferait varier l’écriture d’un même mot. La couleur pourrait aussi guider le regard. Ce test ne démontre aucune de ces interprétations.
