# 98 · La colonne de f66r donne-t-elle la clef de la roue de f57v ?

Le [rapprochement publié par RemoteFox et Bystroushaak](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/remotefox/remotefox_analyza_kola.md#L1516-L1524) est concret. [f57v](https://collections.library.yale.edu/iiif/2/1006187/full/1300,/0/default.jpg) et [f66r](https://collections.library.yale.edu/iiif/2/1006192/full/1300,/0/default.jpg) appartiennent au même bifeuillet H1. Les métadonnées de [f57v](../../voynich_20261028/data/ZL3b-n.txt#L2506) et [f66r](../../voynich_20261028/data/ZL3b-n.txt#L2676) donnent des attributions de main différentes, 1 et 5, au niveau des pages. La colonne comporte 34 entrées et le deuxième anneau quatre séries de 17 positions. Les auteurs ont déjà [comparé les moitiés et discuté les autres anneaux](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/remotefox/remotefox_analyza_kola_pokusy.md#L127). Nous testons ici les conséquences supplémentaires de deux correspondances fixes. Nous reprenons leurs [angles](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f57v_prstence.tsv) et [repères de colonne](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f66r_sloupce.tsv) pour retrouver les signes sur les photos.

## Une prédiction qui ne tient pas

En ZL, les positions 9 et 23 de la colonne donnent `@169;` et `@172;` aux [lignes 24 et 38](../../voynich_20261028/data/ZL3b-n.txt#L2722). Ce sont des références de transcription à des formes rares. En regroupant les lignes deux par deux et en isolant la partie gauche de `@169;v` sur la roue, les paires 5 et 12 iraient aux stations 10 et 17. Les deux écarts valent sept. Pour un parcours régulier de 17 places, le pas est donc +1 et le départ se fait à 6. Ces deux correspondances ont servi à construire la règle.

**Sur les 15 autres paires, aucune première entrée ne correspond.** En autorisant l'une ou l'autre entrée, quatre des quinze correspondent après les regroupements permissifs. Même en abandonnant les deux attaches et en autorisant toute sous-suite de la colonne, le meilleur parcours sur 272 ne conserve que 10 des 17 stations dans leur ordre, et au plus 12 sans ordre. Le même programme retrouve les 15 positions hors attaches d'une série implantée et les 17 stations entre chacun des vrais quarts de roue une fois les variantes regroupées. [Positions](resultats/positions.csv) · [Parcours](resultats/transfer.json) · [Témoins](resultats/controls.json).

**Une paire pourrait-elle coder une station au lieu de la recopier ?** Sous un code fixe injectif, des paires égales doivent répondre à des stations égales, et réciproquement. Les paires `y o` se répètent aux rangs 1 et 9. Dans la lecture en `r`, la roue se répète aux stations 4 et 12. Les deux parcours qui respectent cette répétition commencent en 4 ou 12. Aucun ne respecte aussi les deux attaches. À l'inverse, décaler le début de paire et lire `s` en station 12 permet les 272 parcours avant les attaches. Tout devient distinct et le code libre n'enseigne rien. [Douze dispositions vérifiées](resultats/pairs.json).

## Les deux attaches sont-elles visibles ?

Deux agents IA de même famille voient chacun trois exemplaires anonymes de chaque classe, puis 51 images mélangées. Les recadrages sont faits par un opérateur qui connaît les hypothèses. Chacun obtient 16/17 sur le quart caché et 17/17 sur les transferts évidents de la colonne. Les deux commettent la même erreur, la station 16 du premier quart classée 17. [Protocole](LECTURES.md) · [Votes et erreurs](resultats/lectures/positions.csv).

| Marque | Classe attendue | Premier choix des deux lecteurs | Détail |
|---|---:|---:|---|
| C09, f66r.24 | 10 | 13 | Second choix 16 pour les deux. L'attache 10 n'est pas confirmée. |
| C23, f66r.38 | 17 | 17 | Bonne ressemblance, 2 sur 2. |
| C27, f66r.42 | 17 comme autre candidat | 17 | Ressemblance plus faible, 1 sur 2. |

IT donne `?`, `r` et `?`. La version v101 / GC distingue `@204;` et `@202;` sur la roue et `@165;`, `@203;` et `@202;` dans la colonne. Les numéros ont un sens interne à chaque alphabet. Cette divergence importe même si l'on accepte la parenté visuelle. Il reste possible que les deux pages puisent dans un même répertoire. Aucune substitution n'est établie.

## Et si c'étaient des numéros à l'envers ?

Les [images tournées](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/remotefox/remotefox_analyza_kola.md#L1569-L1577) existaient déjà. Nous avons essayé une interprétation précise des quinze entrées voisines, un chiffre décimal fixe par signe, zéros initiaux permis, plusieurs signes admis pour le même chiffre et progression à pas entier non nul. Le sens vertical est libre.

- Dans le sens direct, `rary` et `fary`, positions 1 et 8, auraient les trois derniers chiffres identiques. Donc 7 fois le pas serait multiple de 1 000. Le pas devrait lui-même être multiple de 1 000.
- Après inversion interne, `rary` et `raral`, aux positions 1 et 15, finiraient par les mêmes trois chiffres. Il faudrait un pas multiple de 500. Or le troisième terme, `qor` ou `qon`, est au plus 999. En avançant ou en reculant, la seule non-négativité aux deux bouts impose un pas entre −83 et +499. Aucun pas possible dans les deux sens.

L'[énumération](resultats/serie/words.csv) confirme l'impossibilité sur sept lectures dans deux sens, et [18 lectures des paires](resultats/serie/pairs.csv). Deux diagnostics ajoutés ensuite ne la lèvent pas, 1 904 placements de quinze entrées sur dix-sept ou 210 retraits d'une entrée en laissant sa place libre. Ces deux libertés ne sont pas combinées. Le [contrôle en nombres entiers](CONTROLE.json) vérifie aussi les cas qui passent les premières bornes.

Témoin positif, les nombres rouges du calendrier Plimpton 254 de Columbia, [janvier](https://liturgical.columbia.edu/liturgical/plimpton254_jan/) et [février](https://liturgical.columbia.edu/liturgical/plimpton254_feb/), transcrits en décimal et recodés. La règle correcte est unique et prédit les trois dernières valeurs masquées, 4, 3 et 2. Sur 200 séries artificielles, la vraie solution figure 200 fois dans la liste et n'est unique que dix fois. Les cinq chiffres de f49v admettent 16 solutions. [Contrôles](resultats/serie/controls.json). On élimine ici une progression régulière sous l'encodage dit. Ni une valeur numérique isolée ni les autres systèmes de numération ne sont exclus.

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
