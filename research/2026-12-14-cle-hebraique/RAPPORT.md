# 118 · Une lettre change le résultat d’une proposition de lecture du Voynich

**La ligne imprimée en 2016 est impossible sous une substitution fixe qui conserve les lettres de chaque mot. Une variante publiée en 2018 admet quatre clés partielles. Aucune n’a permis de lire la suite de la page.** Ce résultat concerne deux chaînes publiées et une convention précise. La langue du manuscrit reste inconnue.

## Une contradiction que l’on peut vérifier à la main

Au bas de la [page 84 de Hauer et Kondrak](https://aclanthology.org/Q16-1006.pdf#page=10), les auteurs donnent un exemple tiré de la première ligne. Ils signalent plusieurs difficultés et ne présentent pas une lecture établie. J’ai comparé le PDF agrandi à l’[entretien de 2018](https://momentmag.com/is-this-mysterious-language-hebrew/). J’utilise la [transcription Currier](https://www.voynich.net/reeds/gillogly/voynich.now) pour les signes. J’autorise même toutes les permutations de lettres dans chaque mot.

| Place dans f1r.1 | Signes | Forme de 2016 | Forme de 2018 |
|---|---|---|---|
| 1 | `VAS92` | המצות | המצות |
| 7 | `QOR92` | לביחו | לביתו |

Deux signes, **9 et 2**, figurent dans les deux groupes. Ils doivent apporter au moins deux lettres communes aux deux mots, répétitions comprises. Dans la colonne de 2016, les deux mots n’ont en commun que le vav, une fois chacun. Même donner la même valeur aux deux signes demanderait deux vav dans chaque mot. On peut soumettre les dix mots à **tous les 72 réordonnancements** respectant les longueurs pour lever le doute sur le retour à la ligne en hébreu. Aucun ne convient.

En 2018, le septième mot porte un tav à la place du ḥet. L’intersection est maintenant suffisante. Les dix mots ne tolèrent qu’un ordre. Sur 14 signes, 10 équivalences sont alors imposées et deux paires sont interchangeables, `S/V` et `M/P`. C’est le résultat que laisse aussi voir la [table publiée par René Zandbergen](https://www.voynich.nu/misc/img/m01_a.jpg) dans sa [discussion](https://www.voynich.nu/misc/misc_01.html). Les [quatre clés](resultats/03-ligne/keys.csv) demandent de conserver les formes finales comme graphies distinctes pour être injectives. Si on les réunit, deux signes doivent partager une lettre. Cette différence d’une lettre est vérifiable dans les publications. Je n’en connais ni la cause ni la relation exacte avec le fichier de travail des auteurs.

## Le contrôle fourni par MiDRASH

Le [moteur signalé par Alex](https://mssearch.midrash.eu/) m’a conduit à la [page 113r du Vatican, Ott.lat.2911](https://mssearch.midrash.eu/#ms=Ott.lat.2911&canvas=https%3A%2F%2Fdigi.vatlib.it%2Fiiif%2FMSS_Ott.lat.2911%2Fcanvas%2Fp0233). J’y ai vérifié l’image et les lignes de reconnaissance automatique pour les 32 premiers versets du [psaume 119](https://www.sefaria.org/Psalms.119?lang=bi). Quatre strophes commencent par quatre séries de huit initiales identiques. Sur la page, les versets occupent **18 rangées**, à raison d’un ou deux versets par rangée. Lire les seules marges escamoterait donc quatorze débuts.

En connaissant le passage et en utilisant seulement l’initiale et la longueur de chaque mot reconnu, l’alignement retrouve [le seul bon découpage parmi 3 060](resultats/01-ott/summary.json). Le coût est de 6 contre 16 au deuxième. Dix-sept initiales de rangée sur dix-huit sont exactes. La dernière présente un resh au lieu d’un dalet dans la reconnaissance. C’est un contrôle de segmentation sur de l’hébreu attesté. Il ne donne aucune lettre du Voynich.

## Quand les dix premiers mots sont réellement connus

J’ai chiffré des passages de 200 mots, caché la clé, brouillé les lettres de chaque mot, puis fourni les dix premiers mots. Sur la suite, il faut que **toutes les clés** donnent les mêmes lettres et qu’un seul mot écrit soit possible dans un lexique établi sur 34 autres livres. Un même ensemble de lettres n’est compté qu’une fois par passage. [Les scores](resultats/04-validation/summary.csv) mesurent les réponses justes parmi les annonces. Beaucoup de mots restent sans réponse.

| Corpus réservé au calcul | Passages | 27 graphies | 22 lettres après fusion |
|---|---:|---:|---:|
| Cinq livres bibliques | 419 | 4 857 / 5 367, soit 90,5 % | 3 980 / 4 691, soit 84,8 % |
| Maïmonide, règles du nouveau mois | 80 | 719 / 862, soit 83,4 % | 691 / 848, soit 81,5 % |

Le seuil fixé de 90 % sur toutes les conditions échoue. Le cas de Maïmonide est particulièrement instructif. Même avec un vrai texte hébreu et un début entièrement exact, 143 des 862 réponses qui paraissent uniques sont erronées. Le mot correct peut manquer au lexique. [Réunir les abréviations](CONVENTIONS.md) ne sauve pas ce résultat.

## Les vingt-sept lignes suivantes de f1r

Parmi 205 groupes, 20 sont incertains, 5 reprennent les lettres d’un exemple et 39 répètent une combinaison déjà rencontrée. Sur les 141 combinaisons nouvelles et distinctes, 63 contiennent un signe inconnu et les clés divergent pour 33 autres. Il reste **45 ensembles de lettres imposés**. Le lexique en accepte 26, dont 17 avec plusieurs possibilités. Même les neuf apparentes solutions uniques sont privées de validation. En élargissant à tous les livres bibliques, on passe à 29 ensembles attestés. [Détail des 205 décisions](resultats/05-folio/groups.csv).

Une permutation commune des valeurs des quatre clés donne une couverture au moins aussi élevée dans **289 essais sur 999** avec le lexique fixé. Après fusion des finales, le résultat est de 29 sur 45, égalé ou dépassé 554 fois. [Table de comparaison](resultats/05-folio/summary.csv). Les permutations conservent la structure des groupes tout en rompant les lectures enseignées. Ce diagnostic ne donne aucun avantage probant à la clé proposée.

## Une autre conséquence, inscrite dans la forme des mots

Les [cinq formes finales](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-9/) offrent une vérification sans dictionnaire, envisagée après avoir dénombré les clés. Quel que soit l’ordre des lettres, un mot ordinaire ne peut demander **deux** emplacements finaux. À l’inverse, un groupe formé uniquement de lettres qui exigeraient toutes une autre forme en fin de mot n’a aucune fin régulière possible.

- Dans les [corpus témoins](resultats/06-finales/witnesses.csv), aucun mot à deux finales sur 305 507 groupes bibliques et 16 110 chez Maïmonide. Supprimer une frontière sur dix suffit à en produire 2 030 dans la Bible. Le second critère est beaucoup plus fragile, avec deux exceptions bibliques (`מנ` en Job 38,1 et 40,6) et 219 chez Maïmonide, réduites à 53 en réunissant les abréviations.
- Pour les dix mots enseignés, `8` correspond toujours au noun médian, et `M` ou `P` au noun final. Sur la suite de f1r, seul le petit `8` isolé au bout de la ligne 13 gêne les quatre solutions. Il pourrait abréger un mot ou marquer une fin.
- Ailleurs dans les 86 faces marquées A, sur 6 806 groupes retenus dans cette transcription, il reste [au moins 31 exceptions](resultats/06-finales/summary.csv). La branche `P` demande 18 fois deux finales, la branche `M` jamais. Le [premier groupe de f8r.2](https://collections.library.yale.edu/iiif/2/1006090/260,1120,700,315/full/0/default.jpg) montre les deux hampes dans une même unité apparente. Cela gêne la branche `P` si l’unité est un mot. Sur f113r en revanche, la prétendue deuxième hampe ne se confirme pas. [Les six vérifications visuelles et leurs limites](PHOTOS.md).

**Verdict.** La première incompatibilité est arithmétique. La seconde version survit à cette objection mais n’apporte pas de lecture prédictive. Les objections orthographiques supposent des mots bien délimités, une clé transférable et une écriture régulière. Aucune de ces trois conditions n’est acquise. On ne peut en déduire que le manuscrit exclut l’hébreu, ni que la branche la moins contredite soit une clé réelle.

[Protocole et connaissance préalable](PROTOCOLE.md) · [Clés et décisions intermédiaires](CONSTAT.md) · [Contrôle lexical](ETALON.md) · [Finales](FINALES.md) · [Méthode et reproduction](METHODS.md) · [Sources](sources.csv)
