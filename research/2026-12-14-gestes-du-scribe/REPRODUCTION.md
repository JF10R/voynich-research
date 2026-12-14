# Reproduire l’étude 89

[Rapport](RAPPORT.md) · [Méthodes en anglais](METHODS.md) · [Sources et attributions](SOURCES.md) · [Reçu du recalcul](REPLAY.json)

Les commandes partent de la racine du dépôt, puis du dossier de l’étude. Les chemins d’entrée qualifiés par `VOYNICH_89` désignent un dossier de sources extérieur au dépôt. Le dossier par défaut est `sources-gestes-2026-12-14` à côté du dépôt. Aucune donnée privée ni clé d’API n’est nécessaire. Les calculs et la création de la planche ne font aucun accès réseau.

## Vérification légère

```bash
cd research/2026-12-14-gestes-du-scribe
python3 -B verify89.py
```

Ce contrôle utilise la bibliothèque standard et les fichiers du dépôt. Laisser les assertions actives. Il vérifie notamment les 75 empreintes de sorties, les renvois des 20 emplacements aux deux éditions, les appariements et les rapports de mesures. Il recalcule les 16 distributions conditionnelles et les puissances dans les deux sens par une procédure utilisant des fractions exactes. Il vérifie les décomptes par position, les 576 décisions dans les livres, les références latines exploitables et la reconstruction des 43 groupes de f68r. Il ne recalcule ni la vision sur les images ni de nouveaux avis de lecture.

## Sources externes

- Le [manifeste](sources.csv) répertorie 106 fichiers, 425 369 547 octets. Il contient 96 JPEG de Yale, trois JPEG PSC, le relevé d’Allen, les deux archives de gestes, l’archive latine, deux textes italiens et le fichier de test PEN.
- Les [18 détails de Yale](regions.csv), 499 180 octets en plus, vont dans le sous-dossier `regions`. Ils servent uniquement à la consultation. Le registre des coordonnées est [exemples.csv](exemples.csv).
- [sources89.py](sources89.py) compare les tailles et les SHA-256. Si un autre dossier est utilisé, définir `VOYNICH_89` ou fournir `--sources` à chaque commande qui demande ces fichiers.

```bash
python3 -B sources89.py --check
python3 -B sources89.py --regions --check
```

Pour obtenir les fichiers manquants depuis les liens des manifestes, les deux commandes suivantes demandent explicitement des téléchargements HTTPS à `curl`. Le programme refuse les fichiers altérés et n’écrase pas ceux qui existent déjà.

```bash
python3 -B sources89.py --download
python3 -B sources89.py --regions --download
```

Les vérifications locales ont réussi pour les 106 fichiers et les 18 détails. Le téléchargement automatique intégral par ce petit utilitaire n’a pas été testé de bout en bout. Les fichiers PSC ont été obtenus auprès du dossier public via Google Drive. Si le lien direct renvoie une page au lieu du JPEG, les liens de consultation et les noms sont dans [SOURCES.md](SOURCES.md). L’archive de la carte des signes et les éditions Gutenberg peuvent changer. Conserver la version exacte, sans modifier le manifeste pour faire passer une nouvelle version.

## Recalcul complet

L’environnement utilisé sur macOS arm64 était Python 3.14.6, NumPy 2.4.6, OpenCV 4.13.0 (module `cv2`, libjpeg 80), Pillow 12.2.0 et Polars 1.35.2. Polars sert à lire le Parquet de PEN. [replay89.py](replay89.py) crée un répertoire temporaire, recopie les scripts, les votes archivés et les dépendances du dépôt énumérées dans `PREVIOUS`. Il rejoue les 24 étapes du tableau `PLAN`. Il fixe les limites de parallélisme des bibliothèques et compare chaque fichier aux résultats archivés. Les modèles de lecture visuelle ne sont pas rappelés. Le contrôle des images dépend notamment du décodeur JPEG et des opérations numériques d’OpenCV. Une autre plateforme peut produire des écarts numériques à examiner.

```bash
tempdir="$(mktemp -d)"
PYTHONHASHSEED=9471 python3 -B replay89.py --out "$tempdir/essai-a.json"
PYTHONHASHSEED=509211 python3 -B replay89.py --out "$tempdir/essai-b.json"
cmp "$tempdir/essai-a.json" "$tempdir/essai-b.json"
cmp "$tempdir/essai-a.json" REPLAY.json
```

Les deux exécutions du 14 décembre 2026 UTC retrouvent **75 fichiers sur 75 à l’octet près** et des reçus identiques. L’empreinte SHA-256 du reçu est `2949d9ff923dea822cf81ca377f0edb536db0054b2c1273be3e8003d44dda526`. Les deux graines varient le hachage interne de Python. Les graines scientifiques sont fixées par les programmes. Le dernier `cmp` suppose les mêmes versions et architecture que celles inscrites dans le reçu. Les fichiers comparés figurent dans [resultats/](resultats/).

Si le ZIP externe d’Allen a changé, on peut employer le registre publié et les ancrages déjà calculés en laissant les autres vérifications en place.

```bash
python3 -B sources89.py --stored --check
python3 -B replay89.py --stored
```

Ce mode a reconstruit 68 fichiers identiques et en a repris 7 des étapes 02 et 03. Les 7 reprises ne sont pas un nouveau calcul. La différence entre les deux modes est indiquée dans le reçu.

## Planche illustrée

La planche est un fichier HTML local autonome. Le programme requiert uniquement la bibliothèque standard, les 18 détails à leur empreinte exacte et les fichiers du dépôt, dont le registre compact des mots. Il incorpore les JPEG tels quels, sans retouche. Les repères SVG sont distincts des pixels. L’option `--compare` ajoute une vérification des détails contre les photographies entières avec NumPy et OpenCV.

```bash
python3 -B planche.py --out "$HOME/Voynich-gestes-2026-12-14.html"
```

Pour réexaminer les correspondances avec les scans, écrire dans un autre fichier. La commande refuse d’écraser une version déjà créée.

```bash
python3 -B planche.py --compare --out "$HOME/Voynich-gestes-controle.html"
```

Les 18 détails ont les dimensions attendues et la corrélation minimale de luminance avec la découpe de la photographie entière vaut 0,949556. Les réponses IIIF utilisent une compression différente. Cette vérification situe les détails, sans prouver l’identité des mots. Les 18 SHA-256 des JPEG incorporés sont identiques à ceux du manifeste. La planche montre 24 cadres et 4 écartements sur 20 emplacements. Chaque transcription et les liens vers Yale sont indiqués sous la photo. Aucune copie des photographies n’est ajoutée au dépôt dans cette étude.

Le fichier local vérifié a pour SHA-256 `29e76206994e58bb512ef53803c0f6b1213924f3489ac39c579e177d9b8e0a09`. Le document a passé HTML Tidy 5.8.0. Le rendu principal a été inspecté dans Chrome, ainsi que des sections isolées avec les repères visibles ou masqués, les deux sélections d’édition et les largeurs de 360 et 390 pixels. L’impression n’a pas été vérifiée.

## Ordre des décisions et limites de la reproduction

Le journal Git conserve notamment le plan de départ (`f63eb9b`), les choix du contrôle sur trajectoires (`5588564`), les seuils de géométrie (`5a9c074`), le test de place (`38d5cee`), la mesure en bande (`a26cfaa`), les deux questions sur l’ordre (`aebf288`), le gel du lecteur (`e39078a`) et ses prédictions sur PEN avant confrontation aux réponses (`3a75f7a`). Le changement de nom des rejets de largeur (`bb843d8`) précède la comparaison. Le tri stable des lignes du pilote de bande (`f72544c`) conserve les valeurs.

Une exécution identique établit la reproductibilité informatique à données fixes. Elle ne renouvelle pas les échantillons, les jugements des deux agents, les annotations des scribes ou la vérification paléographique des développements latins.
