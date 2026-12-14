# 95 · Une limite exacte pour deux programmes de copie

**Deux générateurs du dépôt peuvent imiter des propriétés du texte tout en étant incapables de produire certaines de ses formes.** Dans l'épreuve la plus permissive, 353 positions restent impossibles sur 5 005 examinées. Pour que tous les débuts de mots nécessaires deviennent accessibles avec les ressources autorisées, il faut ajouter au moins 206 formes au stock commun de 1 308. Une liste de 206 atteint ce minimum pour les débuts de mots. Cela ne constitue pas une recette de production du livre.

## D'abord, un test trop faible

L'[idée initiale](PROTOCOLE.md) reposait sur la mémoire du début de page. Si la plume réutilise son propre texte, les deux premières unités des groupes de lignes voisines peuvent se ressembler davantage en haut. Dans des cahiers simulés, le contraste fort implanté est retrouvé 400/400 fois dans chaque classe. Le mécanisme précis à distinguer est repéré seulement [42/400 en A](resultats/01-A/summary.csv) et [168/400 en B](resultats/01-B/summary.csv). Le test historique sur 105 et 82 pages ne permet pas de rejeter ces programmes. [Observations](resultats/02-observe/results.csv).

## Une condition nécessaire qui se vérifie signe par signe

On reprend sans les ajuster les programmes [6 en A et 4b en B](../2026-12-19-fabrication/RAPPORT.md). Un mot peut venir d'un stock ou de sa page. Pour changer sa fin, certaines transitions doivent exister. Le [contrôle](POSSIBLE.md) accepte plus de solutions que les programmes, autorisant des retouches, des coupes et des enchaînements très généreux. Une forme impossible même dans cet ensemble élargi réfute l'explication exacte de cette transcription par le programme.

- Sur [60 nouveaux cahiers simulés](resultats/03-calibration/runs.csv), le vérificateur accepte les 785 580 positions intérieures légitimes et rejette les 175 266 séquences interdites injectées. Les substitutions aléatoires ou réarrangements internes ne sont pas tous interdits.
- Avec les deux éditions et les deux classes réunies, la [sélection normalisée](resultats/04-possibles/limits.csv) laisse 458 incompatibilités sur 5 330. Un [contrôle distinct](resultats/04-possibles/verification.json) exige une même ligne brute, autorise tous les ex æquo au seuil du stock, mélange les transitions et rend même accessibles les autres mots futurs de la page. Il reste 102 positions sur 1 500 en A et 251 sur 3 505 en B, soit [353 positions](resultats/07-exact/unlocked.csv) et 336 formes sur 111 pages. Le sous-ensemble certifiant la borne basse couvre 90 de ces pages.
- [Au f93v](https://collections.library.yale.edu/iiif/2/1006239/1095,205,516,214/full/0/default.jpg), entre `qoteeo` et `opchody`, le troisième groupe est `qoshocphy` dans [ZL](../../voynich_20261028/data/ZL3b-n.txt#L6060) et [IT](../../voynich_20261028/data/IT2a-n.txt#L3942). Dans la [ligne 145 du certificat](resultats/07-exact/certificate.csv#L146), trois chemins rencontrent respectivement `dq`, `oshocp` ou `qoshocp`. Un des quatre donneurs énumérés est nécessaire dans ce modèle. La solution exhibée choisit `shocphor`. Le groupe est une graphie EVA, sa présence ne révèle aucun son.

## Comment vérifier 206

Le [coût](COUT.md) est une question posée après les incompatibilités. Parmi 6 725 donneurs autorisés, un premier encadrement va de [182 à 210](resultats/06-cout/summary.json). Le [certificat](resultats/07-exact/certificate.csv) donne 206 exigences dont les ensembles de donneurs sont disjoints. Aucun donneur ne peut satisfaire deux de ces 206 exigences. Dans l'autre sens, on peut choisir 206 formes et montrer [pour chaque position](resultats/07-exact/unlocked.csv) une branche dont tous les préfixes sont alors accessibles. Les deux bornes se rejoignent. Les [90 masquages](resultats/05-masques/held.csv) et le [second vérificateur autonome](verifier206.py) contrôlent la logique.

Cette solution a vu les réponses et réintroduit notamment 103 formes cibles dans le stock. Même les transitions permises ne garantissent ni une suite complète réalisable ni une probabilité raisonnable de produire cette page. Une autre table, d'autres unités, des ajouts hors banque ou des erreurs de transcription sortent de la preuve. **La génération artificielle en général reste ouverte.**

[Méthode et reproduction](METHODS.md) · [Bilan des douze études](../2026-12-14-alphabet-de-ligne/BILAN_FINAL.md)
