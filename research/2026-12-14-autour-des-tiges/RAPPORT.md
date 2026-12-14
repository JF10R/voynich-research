# 92 · Les dessins coupent-ils des mots ?

Sur le [feuillet 52r de Bodl. 130](https://iiif.bodleian.ox.ac.uk/iiif/image/ff9ecad9-3748-4065-8045-c92930bf2b1f/full/1024,/0/default.jpg), le scribe peut répartir *leporina* autour d'une plante en `lepo | rina` puis en `lepori | na`. Quel serait l'équivalent dans le Voynich ? Nous avons vérifié la paire de signes aux deux bords du dessin, sans demander au mot reconstitué d'être connu.

[À f53r](https://collections.library.yale.edu/iiif/2/1006178/full/full/0/default.jpg), deux lignes successives donnent `qokod | ykchdy` et `okod | ykchody` ([6 et 7](resultats/03-sites/group-sites.csv)). À la jonction, `d+y` apparaît 2 448 fois à l'intérieur et 5 fois entre groupes dans le corpus de référence. Les deux raccords obtiennent donc le même score élevé de 0,990. Aucune des deux formes complètes n'est attestée dans cet apprentissage. Deux lignes sur la même page avec le même bord n'apportent qu'un seul type de raccord. Aucune traduction ne suit de cette observation.

### Ce qui tient

- Sur deux relevés IA de 99 vues d'Oxford et 36 de Londres, la reconnaissance des coupures latines communes passe à Oxford (64 coupures, 226 espaces, AUC 0,839) et échoue à Londres (14 et 43, AUC 0,676). L'échange des partenaires à Londres coûte très peu, p = 0,333. **Pas de décision mot par mot.** [Détail](ETALONNAGE.md).
- Pour distinguer des intérieurs graphiques et des espaces du Voynich sur d'autres bifeuillets, l'AUC atteint 0,978. Sur 1 000 simulations avec 25 % de raccords implantés, le contraste est détecté 1 000 fois. Sans implantation, 8 fausses alertes. [Étalonnage](resultats/02-calibration/report.json).
- [15 des 255](resultats/03-sites/counts.csv) interruptions isolées sont classées comme des intérieurs, contre 224 des 3 937 espaces ordinaires. Pour les 189 sites comparables à 509 espaces sur 29 bifeuillets, la différence de score est −0,0285, p unilatérale = 0,909. Mélanger les partenaires sur 217 cas ne dégrade pas le résultat (p = 0,786). [Appariements](resultats/03-sites/matched.csv) · [Partenaires et borne](resultats/03-sites/report.json).

Pour les 253 sites couverts par les témoins de sensibilité, la moyenne à poids égal des 31 bifeuillets est de 8,08 % et la sensibilité présumée de 92,13 %. La limite supérieure conditionnelle à 99 % est **38,35 %**. Elle exclut une moitié de coupes **si** elles sont distribuées comme les intérieurs des groupes de même classe et tailles et si les bifeuillets sont indépendants comme précisé dans les [règles](REGLES.md). Un quart reste possible. Des coupures préférentielles, une finale modifiée ou une autre unité de lecture peuvent échapper au test. Les 56 obstacles contigus et les deux cas de classe inconnue restent hors de cette borne.

### Vérification du lien de James Tauber

Le [billet](https://voynich.jtauber.com/posts/bpe-structural-probe/) aide à distinguer les combinaisons fréquentes des mots identifiés. Le [tableau des fusions](https://voynich.jtauber.com/data/bpe/slot_merges.json) place `c+h` puis `d+y` en tête. Ce second résultat donne une raison supplémentaire de ne pas surinterpréter f53r. Une analyse BPE effectuée à partir des mots déjà délimités ne vérifie pas l'emplacement d'une coupure devant une plante.

J'ai contrôlé ses données publiées sans réentraîner son modèle. La [courbe](https://voynich.jtauber.com/data/bpe/curves.json) descend plus vite que celles des contrôles anglais et latin au début. Deux détails de la prose divergent de cette version des fichiers. La fraction de longueur restante vaut 0,44572 à la 50e fusion, franchit 0,35 à la 154e et vaut 0,33177 à la 200e. Les [effectifs](https://voynich.jtauber.com/data/bpe/merge_counts.json) dépassent le 95e centile fourni aux rangs 1 à 16. Au rang 17 ils valent 1 570 contre 1 675 et au rang 50, 353 contre 623. Ces écarts ne font pas disparaître la concentration initiale. Le [choix de l'alphabet](https://voynich.jtauber.com/posts/alphabet-hypotheses/) reste déterminant. [Vérification chiffrée](TAUBER.json) · [Étude 97](../2026-12-14-deux-bits/RAPPORT.md).

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
