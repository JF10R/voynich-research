# 117 · Reading both edges of a line

Two independent arbitrary bijections compose to one bijection from the left edge to the right. Pairs with at least one free symbol impose no constraint. Every consistent partial correspondence extends by using fresh symbols for masked values, with no alphabet size limit. For homophones, union rows that share **either** observed endpoint in its own column. Each component must read one letter. Giving every component a different letter and supplying fresh symbols at masked sites attains the bound. The result is an upper bound for more restrictive alphabets. A script whose symbols change meaning with context need not obey it.

The [protocol](PROTOCOLE.md) fixes the two sizes and orientations. Take **positions** 1–24 including masks, estimating only from complete pairs in those positions, and evaluate positions 25–36. Don't extend the training interval past 24 to replace missing letters. Zero full bijections would remain zero irrespective of that choice. The reversed direction reverses the *whole* second 36-row window before the split. It was simulated on the positive controls. Both columns of the [Birmingham text](https://theriddleages.bham.ac.uk/riddles/post/aldhelm-preface/) actually read downwards in the published line order. No Latin name search was used.

The eligibility decision requires six checked letters, three different predicted symbols, no mistakes and a global fit. A related enumeration checks the separate 23-distinct-letters condition against [Sedulius](https://www.thelatinlibrary.com/sedulius.solis.html) and artificial alphabets. The number of unrestricted new letters in that test is the number of masked sites. The estimated error rate for hidden placements in [Cicero](CHERCHE.md) is descriptive. Overlapping excerpts of the Caesar carrier are not independent draws.

## Registration and output

All files below use 1-based indices. See [the attachment decisions](CALIBRATION.md) for `=P0` and `=Pt`. `joined.csv` lists every attachment and exception. `register.csv` has one record per position in a contiguous run. Source line indices count even comments in each pinned IVTFF file. These indices refer to [ZL](../../voynich_20261028/data/ZL3b-n.txt) and [IT](../../voynich_20261028/data/IT2a-n.txt). `star_entry` ends at the last selected P0, Pr or Pc on the same face before the next selected star. `star_row` always takes the final unit of the marked row. Check both source line numbers against the [323 existing links](../2026-12-14-deux-voix/resultats/02-liens/stars.csv). Reuse of those links inherits any attribution errors.

`edge` in [borders.py](borders.py) ignores paragraph boundaries, treats commas and full stops as separators, and masks any compromised outer group. `mark` uses the grouped regular expression in that file and `char` uses literal transcription characters. The mask policy may overstate freedom where only an internal symbol is uncertain. The calculation makes no guarantee that apparently clear signs were transcribed correctly.

In `windows.csv`, `clash` contains two **window-relative** positions with equal endpoint on one side and different endpoints on the other. In the up direction, use 37 minus the recorded index for the right column. `free` is the maximum distinct letters in the homophone model. `richest.csv` supplies the tied maxima within each setting, oriented sequences, and component labels as first member indices. A separate bitset algorithm checks these partitions. Every test of length 23 has its own record in `alphabet.csv`. The extra hidden-start test in [blind117.py](blind117.py) is independent of the known-start offsets, using the preceding excerpts from the same two books. No Voynich page is claimed as a new blind sample.

## Reproduction

Use standard CPython 3.14 with assertions on. Supply `latin-library.zip` in `YALE` from [the pinned CLTK archive](https://codeload.github.com/cltk/lat_text_latin_library/zip/76229acaf02efd1964ac32009408a90b6f279758) and `aldhelm-preface.html` in `BORDS` from the linked university edition. Each input is SHA-256 checked. No manuscript photographs or external page dumps are redistributed here. If the edition changes bytes the import stops. The compact [verified edge strings](resultats/01-etalon/edges.json) remain available for comparison.

```sh
cd research/2026-12-14-double-acrostiche
export YALE=/path/to/archive
export BORDS=/path/to/edition
python3 -B controls117.py
python3 -B blind117.py
python3 -B scan117.py
```
