# Vérifier les études 86 à 88

[Jonctions et variantes](../2026-12-13-signes-aux-espaces/RAPPORT.md) · [Repère commun](../2026-12-13-retour-au-repere/RAPPORT.md) · [Coupures](RAPPORT.md) · [Bilan](BILAN_FINAL.md)

Toutes les commandes partent de la racine d’une copie Git complète. Ne pas désactiver les assertions. Les sources du dépôt sont utilisées à leur emplacement d’origine. Les deux premières études des 12 et 13 décembre sont des dépendances, en particulier l’[analyseur des transcriptions](../2026-12-12-initiales-masquees/src/corpus.py) et le [registre de sources](../2026-12-12-unites-de-lecture/SOURCES.json). Aucun besoin de restaurer les gros fichiers des anciennes phases pour ces trois études.

## Contrôles hors ligne

Environnement vérifié sur macOS arm64, Python 3.14.6 et NumPy 2.4.6. Aucune compilation nécessaire pour les trois audits. Ils reprennent les transcriptions du dépôt, les règles d’extraction, les témoins, les preuves et les tableaux archivés. Ils vérifient aussi les empreintes des répertoires de résultats. L’option `--fast` du deuxième audit omet la reconstruction modulaire des 151 932 déterminants signés.

```sh
set -e
a=research/2026-12-13-signes-aux-espaces
b=research/2026-12-13-retour-au-repere
c=research/2026-12-13-coupures-obligatoires
python3 -B "$a/audit.py"
python3 -B "$b/audit.py"
python3 -B "$c/audit.py"
```

Sans NumPy, les commandes suivantes vérifient des propriétés plus ciblées. Les deux premières contrôlent les coupes des séquences déposées. La troisième contrôle les calculs sur les orientations à partir des lignes déjà extraites. La dernière exécute les huit tests de petites tables.

```sh
python3 -B -S "$a/verify.py" "$a/manuscrit/proofs"
python3 -B -S "$a/verify.py" "$a/extraits/proofs"
python3 -B -S "$b/verify_turns.py" "$b/sens"
(cd "$c" && python3 -B -S -m unittest toy -v)
```

## Retrouver les textes externes

Pour refaire les calculs numériques, ajouter un compilateur C++17 et `curl` pour la collecte éventuelle. Environnement de référence Apple Clang 21.0.0. Le programme de collecte utilise la bibliothèque standard Python. Il refuse d’écraser un fichier différent et n’utilise le réseau qu’avec `--download`. Les 58 fichiers se répartissent entre trois dossiers, tous hors du dépôt. Pour employer des dossiers existants, donner leur chemin absolu aux trois variables au lieu de définir de nouveaux caches.

```sh
work=$(mktemp -d)
export VOYNICH_REFS="$work/ref"
export VOYNICH_MORE="$work/more"
export VOYNICH_NEW="$work/new"
python3 -B "$c/sources.py" --download
python3 -B "$c/sources.py"
```

- `VOYNICH_REFS` regroupe 53 fichiers. Les 47 entrées de langue, Celse, Artusi, deux textes de cuisine et deux archives bibliques donnent [190 documents normalisés](../2026-12-12-initiales-masquees/resultats/31-bibliotheque/sources.csv). Les archives bibliques peuvent changer d’enveloppe si le texte utilisé reste identique, ce qui est alors signalé. La [liste d’origine](../2026-12-12-initiales-masquees/SOURCES.json) indique les crédits, les empreintes et les fichiers à convertir depuis Latin-1. Pour le *Liber de coquina*, voir [AtLiTeG, Francesca Cupelloni](https://corpus.atliteg.org/testi/liber-de-coquina-a/93) et sa [licence](https://creativecommons.org/licenses/by-nc-nd/4.0/).
- `VOYNICH_MORE` contient [l’archive de la Latin Library de CLTK](https://github.com/cltk/lat_text_latin_library/tree/76229acaf02efd1964ac32009408a90b6f279758). L’archive entière et les quatre textes utilisés ont leurs propres empreintes.
- `VOYNICH_NEW` contient les fichiers des éditions Gutenberg de [Dante](https://www.gutenberg.org/ebooks/71218), [Graf I](https://www.gutenberg.org/ebooks/61541), [Villani](https://www.gutenberg.org/ebooks/69898) et [Graf II](https://www.gutenberg.org/ebooks/61542). Voir [sources.py](sources.py). Les contenus distants peuvent évoluer. Un téléchargement divergent doit être signalé et la version enregistrée retrouvée. Nous avons vérifié les empreintes sur les fichiers utilisés. La disponibilité future de chaque URL n’est pas garantie.
- Les régions de Yale sont des illustrations de contrôle, sans rôle dans les calculs. Les [quatre inscriptions](EXEMPLES.md) et la [ligne f75r.38](../2026-12-13-signes-aux-espaces/RAPPORT.md) ont leurs références et empreintes. Aucun scan n’est envoyé au lecteur de langue.

## Recalcul complet

Le [pilote](../2026-12-13-retour-au-repere/replay.py) lance les étapes dans l’ordre de leurs dépendances, avec des dossiers de sortie neufs. Il n’écrit pas dans les résultats du dépôt. La comparaison confronte noms et SHA-256 de tous les fichiers attendus et produits. Chaque empreinte de dossier porte sur une table JSON triée des chemins relatifs vers leurs SHA-256. Un écart lève une erreur et laisse les fichiers de travail. Des bibliothèques numériques ou compilateurs différents peuvent changer certains arrondis ou choix à égalité.

```sh
python3 -B "$b/replay.py" 86 "$work/86"
python3 -B "$b/replay.py" 87 "$work/87"
python3 -B "$b/replay.py" 88 "$work/88"
cmp "$a/REPLAY.json" "$work/86/REPLAY.json"
cmp "$b/REPLAY.json" "$work/87/REPLAY.json"
cmp "$c/REPLAY.json" "$work/88/REPLAY.json"
```

| Étude | Résultats identiques | Empreintes |
|---|---:|---|
| 86 · Jonctions et variantes | 421 / 421 | [Relecture](../2026-12-13-signes-aux-espaces/REPLAY.json) |
| 87 · Repère commun | 36 / 36 | [Relecture](../2026-12-13-retour-au-repere/REPLAY.json) |
| 88 · Coupures | 63 / 63 | [Relecture](REPLAY.json) |

**Deux relectures internes, 520 fichiers distincts.** La première a utilisé une copie de travail séparée et les caches disponibles. La seconde a utilisé [la version contenant le collecteur](https://github.com/alxbouchard/voynich-research/commit/d5df3e36d40dacece8af744829667d41e0a0fe13), avec une copie des seuls 58 fichiers vérifiés. Les trois journaux de la seconde sont identiques à ceux de la première. Ces reprises utilisent les mêmes données et les mêmes algorithmes, dans des dossiers de calcul vides. Les résultats de référence restent présents dans le dépôt pour comparaison. Il ne s’agit pas de validations scientifiques indépendantes.
