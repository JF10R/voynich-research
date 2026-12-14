# 93 · Reprendre le groupe au-dessus ou celui de même rang ?

À f53r, les deux reprises en `ykch…` ont presque le même emplacement, mais diffèrent d'un rang. Nous avons exclu le bifeuillet G4 qui a suggéré la question, puis cherché les endroits où **le groupe au-dessus et celui de même rang sont différents**. La question porte sur le geste du copiste.

### Le voisin de la ligne précédente ne départage pas les deux modèles

[39 fenêtres sur 40](LECTURE.md) confirment l'emplacement des groupes. Sur [681 conflits, 89 panneaux et 41 bifeuillets](resultats/04-compare/effects.csv), le gain moyen de ressemblance, corrigé par comparaison à d'autres groupes de même longueur, vaut +0,04387 pour le voisin horizontalement aligné et +0,04429 pour le même rang. La différence vaut −0,00042, intervalle à 99 % de −0,0617 à +0,0653, p = 0,987. Il y a 12 et 13 reprises identiques respectivement.

Dans les [simulations](ETALONNAGE.md) où une reprise avec une substitution est demandée une fois sur quatre, le bon mécanisme est identifié 983 ou 953 fois sur 1 000. Sur les 42 conflits impliquant une ligne à obstacle, seulement 175 ou 89 fois. Nous ne pouvons rien en conclure pour ces derniers. Une copie à l'échelle d'un passage, un mélange ou des modifications informées restent ouverts.

### Une trace de mise en page

Une autre [expérience](PRESSION.md) compare la même graphie répétée sur la même face et les blancs autour des mots. Nous ne détectons pas de contraction fiable des lettres dans les groupes récurrents. Pour trois groupes A B C, la variation du blanc BC par rapport à AB est plus négative de 9,06 pixels avant l'image (120 cas) et de 4,59 à la fin d'une ligne non terminale (679), par rapport aux triplets intérieurs. La première comparaison est sensible aux simulations de forte dispersion. [Mesures initiales](resultats/06-pressure/effects.csv) · [Puissance](PUISSANCE.md).

Un trou au f99r et une initiale haute au f8r ont motivé un [contrôle après observation](CONTROLE-ENCRE.md). Sur 528 blancs réels relus en cartes par deux lecteurs IA, [525](resultats/09-lectures/quality.json) sont retenus. Chacun réussit les 32 essais de distance et les huit vides. Sur ces paires, le blanc BC seul se réduit en moyenne de 7,27 pixels devant le dessin et de 6,52 en fin de ligne. Il se réduit aussi de 5,84 pixels en fin de paragraphe. L'[appariement supplémentaire](resultats/08-audit/checks.csv) à 25 pixels près sur la largeur de C réduit l'écart BC à 1,74 pixel devant le dessin, contre 8,13 en fin de ligne, sur d'autres sous-ensembles. Le résultat dépend du choix du témoin.

### Vérification plus sévère sur une seule ligne

En échangeant deux espaces, on préserve la longueur totale. Pour des paires aux mêmes bords graphiques et de largeur suivante voisine, le dernier blanc est plus petit dans 54 des 77 lignes (3 égalités), sur 26 bifeuillets. La proportion pondérée est 69,8 %, p = 0,01238, **au-dessus du seuil de 0,01**. En élargissant aux 50 pixels de tolérance, p = 0,0088. Ce complément ne remplace pas le test principal. Une dérive apparaît aussi à l'intérieur et le témoin qui devrait l'isoler échoue à l'étalonnage. [Règles](ECHANGE.md) · [Résultats](resultats/11-echange/main.csv) · [Sous-ensembles](resultats/11-echange/groups.csv).

Les [quatre extrêmes](resultats/11-echange/views.csv) ont été revus. À f105r.26 l'intervalle s'ouvre devant le dernier `q`. À f14r.6, il s'ouvre aussi, face à un aplat vert. À f18r.6, les deux groupes en `d` se resserrent au-dessus d'un motif rouge. À f115r.24, les deux blancs comparés sont distants de neuf rangs. On observe bien des espaces variables. On ne peut attribuer au scribe une stratégie unique, encore moins une valeur de signe.

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
