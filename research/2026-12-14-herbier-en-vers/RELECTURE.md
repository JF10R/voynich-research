# Le mot écarté qui révèle une mauvaise lecture

Le [test sur des codes à clé cachée](resultats/01-chiffres/summary.csv) retrouve les 1 052 départs. Parmi eux, 941 offrent au moins trois prédictions sur deux mots et tous les 941 réussissent. Quand on mélange les mots dans chaque ligne, aucune des 1 052 copies ne réussit. Quand on échange une paire de mots de la suite pour détruire au moins une prédiction, zéro sur 1 045 réussit. Le choix entre les deux départs 207 et 1506, qui ont les mêmes douze longueurs, requiert les égalités entre les groupes du préfixe.

La [copie physique](resultats/02-copie/summary.csv) donne **0/42** succès avec la règle stricte. Avec la règle tolérante, 24 fenêtres ont un départ unique choisi, dont 21 au bon rang. Dans neuf cas sur deux vues, la méthode choisit le bon départ et réussit les prédictions dont la position est comparable selon la règle fixée. Aucun départ erroné ne passe la suite. Ces neuf fenêtres se chevauchent. J’ai relu les deux images correspondantes après la mesure. Les 36 prédictions jugées correctes se réduisent à 17 emplacements physiques.

## Relecture sur les deux photos d'origine

| Photo et lignes de corps | Rangs sur la ligne et graphies observées | Mots rendus dans l'édition |
|---|---|---|
| [Vue 10](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0010.JP2/full/2300,/0/default.jpg), lignes 16, 17 et 18 | 16.3 `eius`, 16.5 `si`, 17.2 `et`, 18.5 `si`, 18.7 `eius` | `ejus`, `si`, `et`, `si`, `ejus` |
| Même vue, ligne 21 | 21.1 `Si` | `si` |
| [Vue 11](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0011.JP2/full/2300,/0/default.jpg), lignes 14, 17 et 20 | 14.3 `si`, 17.1 `Cū`, 17.6 `illud`, 20.5 `cū` | `si`, `cum`, `illud`, `cum` |
| Même vue, lignes 21 et 22 | 21.1 `Et`, 21.4 `sic`, 22.1 `Et`, 22.2 `sic` | `et`, `sic`, `et`, `sic` |
| Même vue, lignes 24, 27 et 28 | 24.7 `illo`, 27.4 `et`, 28.4 `coctū` | `illo`, `et`, `coctum` |

Sur la ligne 17 de la vue 11, on peut vérifier d’un coup d’œil les deux extrémités prédites, `Cū` et `illud`. À la dernière ligne de la photo, les deux mots consécutifs `crudū coctū` illustrent ce qu’on peut vérifier quand l'une des formes abrégées revient. L'essentiel des prédictions réussies porte sur des mots très courants.

### Prévisions non évaluées par le critère de départ

Huit autres prévisions dans les mêmes neuf fenêtres sont à l’intérieur d’une ligne qui a un mot de plus ou de moins. Le protocole n'y juge que les extrémités. **La relecture manuelle découvre une erreur**. La quatrième forme `uel` de la ligne 16, vue 11, est réinterprétée comme `gradu` par les départs aux lignes 1, 2 et 3. La ligne 3, qui avait fixé cette équivalence, rassemble `Inquarto`, puis donne le mot abrégé en fin de ligne sur deux groupes et déplace `uel`. La copie et l'édition ont sept groupes à cet endroit. Les deux découpages différents se compensent. Le latin de [l’édition](../2026-11-18-opcheor-paralleles/latin/vers.tsv#L164-L177) montre bien `vel` dans les deux vers. Il s'agit d’une erreur répétée au même emplacement. Les autres prévisions sans rang comparable portent sur `mouet` (vue 10, ligne 20) et `si` (vue 11, ligne 24, quatre fenêtres).

Si l’on rejette **aussi** les trois réussites du score associées à cette erreur, six fenêtres sur les deux nouvelles photos restent compatibles avec les lectures de la suite. La condition d’application au manuscrit reste atteinte de justesse sur les débuts, 21/42. Ces vérifications portent uniquement sur les lectures prédites et sur la localisation. Elles ne valident pas tous les mots de la table d'un début de passage. Les graphies des mots non répétés échappent encore au contrôle.

## Règle pour la suite

Ouvrir les comparaisons du protocole. Un bon score tolérant exigera un examen des prévisions écartées et la confrontation avec les photos avant toute proposition de lecture. En complément, faire le même passage sur les six vues après des permutations conservant chaque longueur, pour vérifier si le programme se laisse tromper sur des copies réelles. Ce diagnostic est décidé après le premier contrôle, avant ouverture du Voynich. Il ne sert à choisir aucun des paramètres.
