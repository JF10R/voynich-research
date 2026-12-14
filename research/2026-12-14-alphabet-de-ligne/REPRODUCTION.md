# Reproduce studies 90–101 offline

[French findings](BILAN_FINAL.md) · [Illustrated guide](PLANCHE.md) · [Catalogue](../../DECOUVERTES.md)

Run from the repository root on a complete checkout. Use a fresh directory outside the repository for every run. Leave Python assertions on. The verification scripts do not download anything. The separate image acquisition utility in study 90 makes network requests only with its explicit `--download` switch.

## What can be checked without external files

```bash
s=research/2026-12-14-alphabet-de-ligne
first=research/2026-12-14-manuscrits-apparentes
python3 -B "$s/check_inputs.py"
python3 -B "$s/verify101.py"
python3 -B research/2026-12-14-memoire-du-feuillet/verifier206.py .
python3 -B research/2026-12-14-deux-bits/verifier97.py .
python3 -B "$first/verify_index.py" --data voynich_20261028/data --details --extra-unknowns
```

[check_inputs.py](check_inputs.py) uses the standard library. It checks five pinned repository inputs, the public manifests and the exact names and hashes of **217 stored result files**. Its final counters explicitly indicate which external files were checked. Without options those counters are zero. The other commands check specific claims against the underlying data. The manuscript transcriptions are [ZL](../../voynich_20261028/data/ZL3b-n.txt) and [IT](../../voynich_20261028/data/IT2a-n.txt). Each retains its own credits and conventions. Additional inputs include the [Allen register and associated credits](../2026-12-12-unites-de-lecture/references/allen-2026-11-22), the [earlier partition](../2026-12-12-initiales-masquees/resultats/01-inventaire/split.json), the [archived generators](../2026-12-19-fabrication) and the [Timm example](../../voynich_phase6/data/timm_generated_text.txt). Keep the older studies in place.

## External material

Reserve two data directories. The names below are examples. Use local copies obtained according to the providers' conditions. The repository contains measured features, transcriptions of selected fragments, observations, links and checksums. It does not bundle these scans, books or neural weights. Links can move and providers may change JPEG encodings. Retain the exact downloaded bytes and investigate any mismatch before comparing results. File counts include overlapping views, alternate scans, controls and preparations. They do not count independent folios.

- **Directory A** contains `sources/` with 2,567 JPEGs and `dinov2.safetensors` at the top level. For each of [external](../2026-12-14-manuscrits-apparentes/catalogues/external.csv), [Yale](../2026-12-14-manuscrits-apparentes/catalogues/yale.csv), [Ross](../2026-12-14-manuscrits-apparentes/catalogues/ross.csv) and [supplement](../2026-12-14-manuscrits-apparentes/catalogues/supplement.csv) match `item` to the corresponding `hash-*.csv` in the [same directory](../2026-12-14-manuscrits-apparentes/catalogues). Use the URL in the first file and save as `sources/ITEM.jpg` for each item with a receipt. Collection metadata and the exact [DINOv2-S/14 checkpoint](https://huggingface.co/facebook/dinov2-small/blob/ed25f3a31f01632728cabb09d1542f84ab7b0056/model.safetensors) are in [documents.csv](../2026-12-14-manuscrits-apparentes/catalogues/documents.csv). The [acquisition utility](../2026-12-14-manuscrits-apparentes/acquire90.py) can also check a local catalogue with `python3 -B "$first/acquire90.py" "$A/sources" --catalogue external.csv`.
- **Directory B** follows the exact relative paths in [SOURCES.csv](SOURCES.csv). The inventory covers a sufficient local collection of 413 files. A single study may need far fewer. It includes 191 full Yale images under `yale/`, the full f57v image at the top level, tiles from [Voyager](https://www.jasondavies.com/voynich/), historical controls and comparative texts. The HTTP Range for `favre.gt.zipfrag` is inclusive. Save only bytes 927735961 through 927789897 of the [CFRAMUZ archive](https://www.epfl.ch/labs/ivrl/research/handwriting-recognition/cframuz/) and check the resulting 53,937 bytes. `YALE_91` can point to another directory of full images.
- The [f57v angles](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f57v_prstence.tsv) and [f66r rows](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f66r_sloupce.tsv) come from Bystroushaak and RemoteFox. The files with those names retain their original UTF-8 bytes. We used the measurements and checked specific predictions with our own code. We did not run the other repository's full suite. The [James Tauber check](../2026-12-14-autour-des-tiges/TAUBER.json) reads three published chart files without refitting BPE. Two other chart files are included in the source inventory for context.
- For [the f66r note](../2026-12-14-petite-note-f66r/METHODS.md), the 112 [source records](../2026-12-14-petite-note-f66r/sources.csv) are a subset of B. Replace the folder label `YALE_91` by `yale` for the standard layout. See the linked methods for the full credits, licenses, adaptations and reading uncertainty. Other manuscript and edition credits appear in each study. Photograph credits for the Voynich are Beinecke Rare Book and Manuscript Library, Yale University, MS 408.

## Commands with external files

Recorded on macOS with Python 3.14.6, NumPy 2.4.6, Pillow 12.2.0, OpenCV 4.13.0 with JPEG, PNG and WebP support, lxml 6.1.1, CPU PyTorch 2.12.1 (study 90), a C++17 compiler (Apple Clang 21, study 101) and the `z3` command 5.3.1 for the optional integer check in study 98. Use `CXX` to select another compiler executable. The Python environment must expose the packages being used.

```bash
set -eu
s=research/2026-12-14-alphabet-de-ligne
first=research/2026-12-14-manuscrits-apparentes
A=/absolute/path/to/sources-paralleles-2026-12-14
B=/absolute/path/to/sources-place-2026-12-14
work="$(mktemp -d)"
export VOYNICH_90="$A/sources" PLACE_91="$B" YALE_91="$B/yale"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=2
python3 -B "$s/check_inputs.py" --images "$VOYNICH_90" --weights "$A/dinov2.safetensors" --place "$B"
python3 -B "$first/replay90.py" "$work/books" --weights "$A/dinov2.safetensors"
python3 -B "$s/replay.py" "$work/rest" --z3
python3 -B "$s/planche.py" "$work/Voynich.html"
```

For the botanical register alone, use `python3 -B "$first/replay90.py" "$work/register" --index-only`. For a selection of studies from 91 to 101 use e.g. `python3 -B "$s/replay.py" "$work/geometry" 98 100 --z3`. The plate generator needs only Pillow, the five full images listed in its source, the angle and column tables and the checked-in results. It makes a local HTML file with embedded crops.

## Interpretation of the receipts

- [Study 90](../2026-12-14-manuscrits-apparentes/replay90.py) checks every JPEG and the weight file, reruns CPU feature extraction and compares 21 CSV/JSON files with `resultats-complets`. Compare `books/comparison.json` with [its receipt](../2026-12-14-manuscrits-apparentes/REPLAY.json). `COUVERTURE.csv` is a separate post hoc check. The preliminary files and superseded reading of Florence 131 remain available for the history of the work.
- [Studies 91–101](replay.py) regenerate the eleven `resultats` trees in separate folders. Compare `rest/REPLAY.json` with [the receipt](REPLAY.json). The eleven counts are 14, 19, 38, 9, 26, 13, 15, 11, 2, 41 and 8. Separate checks cover the Tauber tables, the descriptive page inventory, the regenerated study 98 plates, the study 99 input tables and the verifier receipts for 98 with Z3, 100 and 101. Omitting `--z3` skips the solver pass.
- The comparison is bytewise. Numerical libraries, JPEG decoding, font rendering, XML tools and compiler versions can affect a replay. Each failed result-tree comparison retains intermediate files for diagnosis. Some scripts intentionally read earlier deposited tables or observations. This is a consistency check given the recorded data and choices. It does not repeat the masked judgements or provide a new independent handwriting sample. A code check, a positive control and a prediction on unseen evidence answer different questions.
