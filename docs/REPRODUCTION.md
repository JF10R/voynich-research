# Reproduire et vérifier

## 1. Vérifier l'édition

Depuis la racine du dépôt :

```bash
python3 tools/verify_snapshot.py
python3 tools/hydrate.py
```

Le premier programme recalcule les SHA-256 des fichiers de l'inventaire, en décompressant les gros fichiers en mémoire si nécessaire. Le second restaure ces fichiers à leur chemin historique. Il refuse d'écraser un fichier existant différent. Les octets restaurés sont identiques à ceux des archives sources.

Les empreintes historiques conservées dans chaque phase couvrent parfois des images omises ici. Une différence de périmètre avec ces manifestes n'est pas nécessairement une altération. L'inventaire de cette édition est `artifacts/file_index.json`.

## 2. Environnement

Python 3.12 a servi aux expériences. Le compilateur g++ avec C++17 est nécessaire aux solveurs C++. Node est nécessaire à l'audit de phase 11. Poppler sert à rendre les rapports PDF.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Les versions racines décrivent l'environnement de consolidation. Les fichiers `ENVIRONMENT.json`, `requirements.txt` et notices de chaque phase font autorité pour leur exécution historique. Le parcours des optimiseurs peut varier avec le compilateur ou les arrondis ; ne pas confondre cela avec une validation de lecture.

## 3. Choisir une phase

Lire d'abord son `README.txt` ou `LISEZ_MOI.txt`, puis son protocole et ses addenda. Les dossiers restent voisins. Certains scripts partent de leur dossier, d'autres du dossier parent : suivre les commandes de la notice de la phase.

Exemples de vérifications rapides, sans nouveau déchiffrement :

```bash
python3 voynich_phase15/src/controls.py
python3 voynich_phase17/src/crib_scan.py
```

Ces commandes réécrivent leurs résultats. Pour préserver la référence, travailler dans une copie ou une branche dédiée. Les commandes d'optimisation complètes sont plus longues. Certaines réutilisent des résultats présents : vérifier les options `--force` ou les instructions de suppression dans une copie avant de revendiquer une nouvelle exécution.

## 4. Images, modèles et ressources externes

Les sources photographiques Yale, les TIFF multispectraux et certaines matrices binaires ne sont pas inclus dans Git. Leur inventaire est dans `artifacts/omitted_binary_assets.json`. Les sources officielles sont décrites dans `docs/SOURCES.md` et les manifestes d'origine. Certaines petites figures dérivées sont également omises ; elles peuvent être régénérées lorsque les données sources correspondantes sont présentes.

Les archives de reproduction complètes déjà produites restent les ensembles les plus simples pour reproduire une phase dépendant d'images. Les modèles de langue binaires régénérables se reconstruisent avec les scripts de préparation de chaque phase. Aucun téléchargement de TIFF ou recalcul coûteux ne se lance automatiquement.

Pour la phase 17, la cryptanalyse utilise les deux fichiers IVTFF inclus. L'analyse spectrale requiert en plus `data/f116v_native_roi_22bands.npz`, ou les captures brutes référencées. Ne pas annoncer une reproduction spectrale si seule la cryptanalyse a été exécutée.

## 5. Portée de la validation de cette migration

La migration vérifie les archives ZIP utilisées, les octets des fichiers sélectionnés, les rapports PDF et les chemins de documentation. Elle ne réexécute pas les 17 séries de calculs. Les comptes rendus de vérification historique sont archivés dans chaque dossier `results/`.

La copie locale ZIP de phase 5 était illisible au moment de la consolidation. Les 285 fichiers de phase 5 présents dans l'archive valide de phase 6 ont servi de source de récupération. La provenance de chaque fichier est enregistrée, et le PDF de phase 5 a été conservé séparément. Aucun contenu absent n'a été inventé.

## Études 102 à 108 du 14 décembre 2026

Lancer `python3 -B research/2026-12-14-blancs-au-hasard/check_series.py` pour vérifier les empreintes des 509 fichiers recensés. Les [procédures et témoins](../research/2026-12-14-blancs-au-hasard/REPRODUCTION.md) distinguent les entrées externes, les calculs à refaire et les preuves entières à vérifier directement.

## Études 90 à 101 du 14 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-alphabet-de-ligne/check_inputs.py` contrôle les inventaires, cinq entrées du dépôt et 217 sorties de calcul sans réseau. Le [guide de reproduction](../research/2026-12-14-alphabet-de-ligne/REPRODUCTION.md) sépare les certificats vérifiables avec le seul dépôt des recalculs qui demandent les sources externes. La copie Git propre a reproduit les 21 fichiers de l’[étude 90](../research/2026-12-14-manuscrits-apparentes/REPLAY.json) et les 196 des [études 91 à 101](../research/2026-12-14-alphabet-de-ligne/REPLAY.json) à données et avis visuels fixés. Le [guide illustré](../research/2026-12-14-alphabet-de-ligne/PLANCHE.md) accompagne la planche locale.

## Étude 89 du 14 décembre 2026

Le [guide des gestes du scribe](../research/2026-12-14-gestes-du-scribe/REPRODUCTION.md) sépare la vérification des résultats archivés, le recalcul à partir des 106 fichiers externes et la planche locale des 18 détails de Yale. Depuis la racine, cette commande vérifie les tables avec Python seul.

```bash
python3 -B research/2026-12-14-gestes-du-scribe/verify89.py
```

Les deux recalculs complets avec votes visuels conservés ont retrouvé les [75 fichiers de résultats](../research/2026-12-14-gestes-du-scribe/REPLAY.json) à l’identique. Le mode utilisant le registre déjà publié en reprend sept et en recalcule 68.

## Études 86 à 88 du 13 décembre 2026

Le [guide des trois études](../research/2026-12-13-coupures-obligatoires/REPRODUCTION.md) précise les versions, les 58 fichiers externes, les contrôles sans connexion et les commandes complètes. Les [421](../research/2026-12-13-signes-aux-espaces/REPLAY.json), [36](../research/2026-12-13-retour-au-repere/REPLAY.json) et [63](../research/2026-12-13-coupures-obligatoires/REPLAY.json) fichiers de résultats ont été reproduits deux fois à l’identique. Pour contrôler les résultats archivés depuis la racine, avec Python et NumPy, sans réseau ni compilation, utiliser ces trois commandes.

```sh
python3 -B research/2026-12-13-signes-aux-espaces/audit.py
python3 -B research/2026-12-13-retour-au-repere/audit.py
python3 -B research/2026-12-13-coupures-obligatoires/audit.py
```

## Études 84 et 85 des 12 et 13 décembre 2026

Depuis la racine, les deux contrôles rapides sont disponibles sans réseau.

```sh
python3 -B research/2026-12-12-initiales-masquees/src/audit.py
python3 -B research/2026-12-12-unites-de-lecture/src/audit_report.py
```

Le [guide des initiales masquées](../research/2026-12-12-initiales-masquees/REPRODUCTION.md) couvre ses 34 étapes et les examens visuels. Le [guide des unités de lecture](../research/2026-12-12-unites-de-lecture/REPRODUCTION.md) détaille les 88 étapes, les vérifications isolées, les caches de sources externes et la génération locale des planches et de la carte étoilée. Le contrôle historique `verify_snapshot.py` reste limité aux phases 1 à 17.

Sur une archive Git du code des deux études, les tests en mode `python3 -B -m unittest discover -s tests -q` passent dans les deux répertoires respectifs, 39 pour les initiales et 73 pour les unités. Le [test des grilles](../research/2026-12-12-unites-de-lecture/grille/RAPPORT.md), les [votes et alignements](../research/2026-12-12-unites-de-lecture/lectures/METHODS.md) et les [calculs de sensibilité](../research/2026-12-12-unites-de-lecture/echelles/METHODE.md) ont leurs propres commandes. La lecture d’une photographie et la validation d’une hypothèse linguistique ne font pas partie des tests automatisés.

Les deux recalculs isolés ont rendu [522 fichiers sur 522](../research/2026-12-12-initiales-masquees/verification-isolee.json) et [667 sur 667](../research/2026-12-12-unites-de-lecture/replay-01-88.json). Depuis la racine, `python3 -B research/2026-12-12-unites-de-lecture/audit_bilan.py` contrôle les chiffres de clôture et vérifie les empreintes des 88 dossiers. Ces vérifications reposent sur les données publiées, sans accès réseau.

## Seize études des 8 et 9 décembre 2026

Les seize études antérieures de `research/2026-12-08-…` à `research/2027-01-02-…` (hors initiales masquées et unités de lecture) ont chacune une section « Reproduction » dans leur `RAPPORT.md`. Elles demandent en plus : un compilateur C++ (`g++`), SciPy, et le téléchargement de textes latins et italiens dont les adresses et empreintes sont dans `research/2026-12-08-message-ou-generateur/SOURCES_LATIN.json` et `SOURCES_ITALIEN.json`. Les images Yale se récupèrent aux adresses de `voynich_resources/yale/image_index.json`. Aucune de ces chaînes n'a été rejouée d'un bout à l'autre dans un dossier neuf.

## Études 109 à 112 du 14 décembre 2026

Le [bilan](../research/2026-12-14-deux-voix/BILAN.md) renvoie aux quatre méthodes. Pour vérifier les [89 résultats](../research/2026-12-14-deux-voix/RESULTATS.csv) sans connexion, puis refaire les deux contrôles arithmétiques des dernières études à partir des fichiers conservés, exécuter depuis la racine du dépôt avec Python standard.

```sh
python3 -B research/2026-12-14-deux-voix/verify112.py
python3 -B research/2026-12-14-rouge-et-lune/audit111.py
python3 -B research/2026-12-14-deux-voix/audit112.py
```

Ces trois commandes ne téléchargent pas les sources. Elles ne refont ni les examens visuels ni l’étalonnage.

## Études 113 à 115 du 14 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-herbier-en-vers/verify115.py` vérifie hors ligne les [46 résultats](../research/2026-12-14-herbier-en-vers/RESULTATS.csv). Le recalcul se fait successivement selon les méthodes sur [les phases lunaires](../research/2026-12-14-cinq-figures/METHODS.md), [les éclipses](../research/2026-12-14-eclipse-et-legende/METHODS.md) et [la copie en vers](../research/2026-12-14-herbier-en-vers/METHODS.md). Les références externes vérifiées par empreinte sont précisées dans chaque dossier. Les relevés visuels sont les entrées des calculs. Leur vérification exige de rouvrir les images.

## Études 116 à 118 du 14 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-cle-hebraique/verify118.py` compare les [50 sorties](../research/2026-12-14-cle-hebraique/RESULTATS.csv) à leurs empreintes. [Instructions séparées de reproduction](../research/2026-12-14-cle-hebraique/BILAN.md#vérification). Les lectures de photos, les signatures de reconnaissance et le relevé de la ligne imprimée exigent une vérification visuelle distincte.

## Études 119 et 120 des 14 et 15 décembre 2026

Depuis la racine, `python3 -B research/2026-12-14-ordre-des-signes/verify120.py` compare les [34 fichiers de sortie](../research/2026-12-14-ordre-des-signes/RESULTATS.csv) aux tailles et empreintes attendues. Les [mesures photographiques](../research/2026-12-14-barre-du-scribe/METHODS.md) et les [contraintes sur l’ordre des signes](../research/2026-12-14-ordre-des-signes/METHODS.md) ont chacune leurs sources et instructions de recalcul. Les jugements masqués sont les entrées enregistrées.
