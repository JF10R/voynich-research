# 115 · Local verse retrieval and forced word readings

[French report](RAPPORT.md) · [Decision rules](PROTOCOLE.md) · [Image register](images.tsv) · [Yale details](details.tsv)

## Inputs and extraction

The [line index](../2026-11-18-opcheor-paralleles/latin/vers.tsv) and [word sequences](../2026-11-18-opcheor-paralleles/latin/corpus.json) are from the [pinned edition](../2026-11-18-opcheor-paralleles/latin/SOURCE.md). Line IDs count the verse rows from one. Printed numerals need not agree. Each of 1,052 possible starts has 18 verses available in one entry. Each query consists of 12 lines for localization and a further six lines for evaluation. A match does not require a key to transfer across passages.

[MS.458](https://wellcomecollection.org/works/cfqd658f) contributes six successive photographs. The [working transcription](copies.tsv) uses AI readers, with source images linked at their requested resolution. The [answer key](TEMOIN.md) and the word readings in [the manual check](check115.py) rely on comparison with the edition. The dates, book order, titles and letter shapes play no role in the localization. The code does not use the identities of any source letters. Unknown groups consume a slot without imposing an equality.

The MS 408 parser comes from [study 104](../2026-12-14-codes-et-passages/dispatch.py). The two primary transcriptions [ZL](../../voynich_20261028/data/ZL3b-n.txt) and [IT](../../voynich_20261028/data/IT2a-n.txt) have file hashes checked against the earlier survey. A new window begins at every P0 line with 17 more consecutive P0 numbers on the same face. Parsing permits passage through paragraph boundaries. Dot and explicit interruptions remain group boundaries. Comma boundaries are uncertain. Internal markup obscuring a reading suppresses the equality. Directions are the written group order or its reversal on every line, without reversing the order of the lines. For the optional final collation only, obtain [GC](https://www.voynich.nu/data/GC2a-n.txt), [FG](https://www.voynich.nu/data/FG2a-n.txt) and [CD](https://www.voynich.nu/data/CD2a-n.txt). Their hashes and file names are in [collate115.py](collate115.py). These are different representations of one manuscript.

## Two algorithms and a lower bound

1. Index the 12 exact word counts, then reject a start when an input identity forces two distinct reference words. The map may be many-to-one. Require a unique start. An additional exhaustive check compares all 18 lines against every length-compatible start regardless of the 12-line decision.
2. Minimize the L1 distance of the 12 counts. Keep a single optimum with cost at most four. Align all positions in equal-length lines, only the two endpoints on lines differing by one with both lengths at least two, none otherwise. A conflicting form cannot enter the prediction key and disqualifies the passage. Even disqualified candidates retain diagnostic forecasts. The continuation is revealed only after selection and construction of the key. Score all aligned forecasts against the predicted reference positions, charging the same length loss up to two. Require at least three positions rendering at least two different reference words, and zero scored errors. The strict test additionally disallows new conflicts anywhere in the continuation. The loose test can miss errors at unaligned positions. [The visual check](RELECTURE.md) demonstrates such an error.
3. For a reference count `n` and a manuscript line with attainable lengths `[l,h]`, the minimal absolute loss is `max(l−n,0) + max(n−h,0)`. Because a comma controls a single boundary, every intermediate length is attainable. Add these minima separately over 12 and six lines. After the strict result, [a separate decision](BLANCS.md) extended this bound to the loose case and removed the unique-optimum requirement. For all feasible pairs, enumerate every comma vector. In [the table](resultats/05-espaces/versions.csv) the prefix `b` preserves leading zeros, `0` joins and `1` splits in reading order before reversal. Each disproof in [witness.csv](resultats/05-espaces/witness.csv) uses just one equal-length line without commas. Even a choice of orientation per line cannot eliminate this particular pair in the corresponding ZL reading. A separate [diagnostic](resultats/06-collation/pairs.csv) examines other transcriptions at specified positions without re-running retrieval in them.

The exact recoding uses anonymous 96-bit identifiers. Its purpose is a retrieval test in a closed book. The positive control is constructed from the reference, so success there says nothing about an unknown original. The historical check instead uses observed spellings, six views of the same volume and overlapping queries. Report raw counts. The shuffles are conditional diagnostics. No probability of finding a similar book by chance is inferred.

## Reproduction

From this directory in a clean checkout, use Python 3.14.6 with NumPy 2.4.6 and enabled assertions. The first five scripts only require the repository. Place the three optional transcriptions in a directory pointed to by `PLACE_91` for the sixth. All commands read fixed records or local inputs. No optimization or downloading is needed.

```sh
python3 -B controls.py
python3 -B copies.py
python3 -B check115.py
python3 -B ms408.py
python3 -B blanks115.py
python3 -B collate115.py
git diff --exit-code -- resultats
```

The `blanks115.py` positive control hides four real boundaries per excerpt and inserts four false ones inside words. All 1,052 original segmentations occur exactly once among the respective 256 versions. The search checks both extreme segmentations of all 2,254 manuscript windows against the original parser. The six scripts reproduced the saved output files byte for byte in a second checkout. Hash verification does not certify a transcription or an interpretation of a drawing.
