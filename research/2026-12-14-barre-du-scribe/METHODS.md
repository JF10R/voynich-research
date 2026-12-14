# A test on physical ink traces · 119

[Results in French](RAPPORT.md) · [Input files, attribution and hashes](CREDITS.md)

The question is whether Hannig’s proposed readings can be distinguished by the apparent strength of the crossbar between two low arches. The units are whole signs at specified locations. This is a paired ordinal test with a practical threshold, not a test for a statistically significant difference or an inference about ink chemistry. Data used earlier in the repository are not a new blind manuscript sample.

## Reproduction

Keep the repository structure. Use Python 3.14.6, NumPy 2.4.6, OpenCV 4.13.0 and assertions enabled. Set `VOYNICH_89` to an external directory containing the pinned `allen-glyph-map.zip` and the 83 JPEGs using the file names in [pages.csv](resultats/01-signes/pages.csv). Set `PLACE_91` to the directory containing `GC2a-n.txt`. Inputs are read locally. The [corpus reader](../2026-12-12-initiales-masquees/src/corpus.py) and [image reader](../2026-12-14-gestes-du-scribe/data89.py) check hashes.

```sh
python3 -B inventory119.py
python3 -B stroke119.py
python3 -B transfer119.py
```

These commands reproduce the outputs from the recorded [judgments](votes/), including half points for ties. Recognition decisions themselves are observations. New readers may disagree. No model runs or network calls are required for reproduction.

1. The [protocol](PROTOCOLE.md) and site decisions preceded scoring. Counting positions from one in the ZL slots, use the frame enclosing the two letter boxes, with three specified exceptions. Of 186 control sites, 182 passed the dimension check. All 28 source sites were located. The transfer starts from 300 candidate ZL sites. Require agreement in the sequence of target types on a P0 line under strict parsing in all three transcripts. Other words on that line may disagree. Exclude 42 sites for disagreement, 4 for dimensions, 3 without map positions, 3 on pages unavailable in the pinned register. [Exclusion ledger](resultats/01-signes/alignment.csv). All 458 retained sites were measured, including unmatched ones.
2. In source lines use every n versus every m. In controls take disjoint consecutive pairs after filtering. On transfer pages, greedily match by same line first, then absolute vertical and horizontal centre separations and site IDs. Match the lexical control independently. A site can recur between these two sets. `A` is n in the primary comparison and `chor` in the lexical control. Sides in rendered forms are shuffled separately for each reader. [Assignment key](resultats/01-signes/key.csv).
3. The [fixed measurement](MESURE.md) estimates integrated local contrast, with a dead band of 0.10 equivalent pixels on pair differences. Clip the effective darkness between zero and one after normalizing by the local paper and ink estimates. Sum vertically and take the median over the columns in the central window. Shifting the window by three pixels each way and using the outer arches as a reference are sensitivity checks. Synthetic trials and the separate masked visual controls had to pass before transfer. The [calibration record](ETALON.md) preceded unmasking of the research judgments. The [judgments](https://github.com/alxbouchard/voynich-research/commit/fe68109aab2d07a95274642596f2fa7fd30189ad) preceded transfer scoring.
4. The formal decision is in [transfer119.py](transfer119.py). Both main scores must reach 0.75, both visual majorities favor n in aggregate, more than three quarters of transfer bifolia favor n, and the transfer score must beat the best direction of the lexical control by at least 0.15. The minimum sample of 20 transfer pairs and 10 bifolia was reached. No independence of pairs sharing a source sign, a bifolium or a word form is assumed. The equal-line and unanimous-only results are descriptive. The three instances of one AI model share potential sources of error. None is an independent historical reading.

## Optional viewing forms

Use a private output directory. Only rendered pages were shown to the three scoring agents. Each had the task of judging the centre of the upper horizontal stroke, with no hypothesis, transcription or page ID in its task. The PDF uses a clipping path and contains **full original JPEG streams**. It is unsuitable for distribution as a redacted file.

```sh
python3 -B sheets119.py "$PRIVATE_DIR" C
python3 -B sheets119.py "$PRIVATE_DIR" R
pdftoppm -png -scale-to 1690 "$PRIVATE_DIR/C.pdf" "$PRIVATE_DIR/C"
pdftoppm -png -scale-to 1690 "$PRIVATE_DIR/R.pdf" "$PRIVATE_DIR/R"
```

J, K and L saw pages 1–3, 4–6 and 7–9 of C, respectively, and 1–5, 6–10 and 11–15 of R. Each saw the same pairs in a different order and orientation. `G` means left, `D` right and `?` no decision. Read the votes in order, ignoring whitespace. Two identical directional judgments are needed for a majority. The sixteen linked line details are an additional examination with context visible. No scores were revised after that examination.
