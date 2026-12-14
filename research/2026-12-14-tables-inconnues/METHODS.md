# Study 106 · Unknown writing tables

The observed unit is a nonempty dot-delimited lowercase EVA string, accepted intact in U or concatenated from P followed by S. Each role has 138 entries, or a total of 414 can be distributed freely between the roles. Every cut is admissible. There is no clear letter, dictionary, frequency law, decoding rule, reuse model or requirement on uniqueness. The model is a relaxation of a token-generating component of [Michael Greshko's Naibbe](https://www.michaelgreshko.com/naibbe-cipher). Later spacing operations are addressed separately. Numerical bounds on manuscript data are checked in integers.

## Checks requiring only Python

Use a fresh copy of the study. Do not run Python with `-O`. In this directory, the first four commands verify stored certificates, summaries, complete and partial tables and both restored segmentations. The last one recomputes the independent direct-product check.

```sh
set -e
python3 proof.py
python3 proof.py resultats/03-feuillets
python3 tables.py
python3 spaces.py
python3 thirdcheck.py
```

[proof.py](proof.py) validates the integer allocation of each form's weight among the possible prefixes and suffixes. The untouched U case pays the full weight. A word omitted from an allocation has weight zero. At any feasible cut the two charges sum to the weight, so summing the highest charges payable within the budget gives an upper bound on weight explained. Integer ceiling of the unpaid mass divided by the largest weight bounds uncovered types. For uncovered positions use instead the largest ceiling of weight divided by occurrences. Divide total mass by the sum of the three maximum charges to bound the largest table, or by the maximum overall charge to bound combined size. Six objectives are attempted except in small cases fitting in U. Every allocation contributes simultaneously to all reported bounds, even if it came from another objective. Totals in [proofs.csv](resultats/02-lectures/proofs.csv) and the hash of each witness are recomputed. The column `approx` is an optimizer log value and is irrelevant to proof.

[tables.py](tables.py) checks the inventories delivered by the integer search independently. [spaces.py](spaces.py) checks the shortest path and the toll certificate described in the [amendment](FUSIONS.md). The directed acyclic graph orders edges by starting character index, then end, then U, P, S among feasible structural roles. Only pending prefixes can finish with S. Start and end are both in state zero. The price for crossing an internal boundary for a type equals its frequency. The per-edge toll table is sparse, indexed from zero with omitted entries set to zero. Sum the shortest tolled costs and subtract the most the selected dictionary could pay over all edges. A path cannot reuse an edge. All reported lower bounds follow from integer costs, independent of solving the potential program. For the upper bound use the published tables and zero tolls. [thirdcheck.py](thirdcheck.py) builds the direct-product list and uses elementary substring dynamic programming with the cost of the first unit removed.

## Regeneration

Python 3.14.6, NumPy 2.4.6, HiGHS via `highspy` 1.16.1, single thread. Install dependencies separately if rerunning optimization. The scripts do not fetch any data. Set `PLACE_91` to the directory containing the pin-matched `latVUC_vpl.zip` and `ita1885_vpl.zip` from [study 101's source list](../2026-12-14-alphabet-de-ligne/SOURCES.csv). [Study 102](../2026-12-14-rotation-des-signes/manuscript.py) supplies the strict P0 reader. [Study 105](../2026-12-14-calendrier-syllabique/resultats/03-inscriptions/labels.csv) supplies the zodiac rows. Inputs and generated regression hashes are recorded in [pins.json](resultats/01-temoins/pins.json) and [cases.csv](resultats/01-temoins/cases.csv).

```sh
set -e
python3 bench106.py
python3 cases.py
python3 repeat.py
python3 construct.py
python3 checkspaces.py
python3 recover.py
python3 restore.py
python3 thirdcheck.py
```

* [bench106.py](bench106.py) enumerates 113 small banks at three budgets. It also checks 25 sets whose prefixes and suffixes do not recur across types. The pinned [original code](../../voynich_20261028/controls/naibbe_cv_vc_reuse.py) is loaded in memory with a two-column CSV reader standing in for pandas. This is an adaptation, with an exact Pliny regression using the published random spacing mode, 52-card setting, unambiguous mode on, reuse off and seed 20261028. The six fresh runs use 9,000 Latin or Italian letters each in blocks of 90, random/CV/VC modes and seeds 106041 through 106046. A second set of six keys independently draws 138 distinct trigraphs per role from nine symbols and encodes the same letters after the source program's grouping routine. These are synthetic controls. The first suppression experiment flattens blocks and can cross lines. The supplementary one uses internal positions only and new 26-line passages in the two languages. See [checkspaces.py](checkspaces.py). Within-word shuffling in the first control uniformly permutes all characters of each token, including its edges. The control outputs retain hashes, measured bounds and known feasibility checks. The full toll and allocation vectors retained in this study are for manuscript cases. Regenerating numerical control bounds requires the solver.
* [cases.py](cases.py) keeps the 917 exactly matching ZL/IT lines, all accepted lines per transcription and the intersection of the inventories with minimum counts. Separate by Currier class or by numbered hand. No pooling of editions. Suffix `twice` means repeated in that profile. [repeat.py](repeat.py) adds the two post hoc folio-number profiles. [optimize106.py](optimize106.py) finds allocations by a linear program. For the top B positive loads, minimize B times a threshold plus total excess above threshold. An interior-point search replaced a slow simplex run during the known controls, with no change to the criterion. Variables are rounded to integer witnesses and checked. [construct.py](construct.py) seeks feasible solutions with binary P and S choices and continuous auxiliary variables. Once P and S are fixed, U can always take the most frequent uncovered strings first. The initial 128-node run produced the archived tables. An additional search allowing 4,096 nodes and up to 360 seconds on the five remaining gaps did not improve them. No optimality claim depends on a reported solver gap. The saved witness is retained if no strict improvement is found.
* [recover.py](recover.py) searches the shortest-path dual via potential inequalities. A finite cap on tolls prevents unbounded objectives in infeasible toy cases and only weakens the search. [checkspaces.py](checkspaces.py) compares 123,840 costs against explicit concatenations with restricted component widths and additionally enumerates 40 unrestricted short cases, of which 28 admit feasible tables. Some long toy words cannot be represented with the restricted widths, and infeasible cases are excluded from finite-cost comparisons. The control also has a five-cut case. [restore.py](restore.py) starts with the saved partial P and S, reserves every attested one-character U, fills in otherwise impossible words and then prioritizes the largest remaining costs. It tries one extra short U at a time when necessary. No parser sees a plaintext value.

Reproducibility resides in the exact checks on the supplied witnesses. A different release or platform can find different equally valid tables or looser bounds. Do not overwrite the published results when comparing runs. All treatments of missing spaces preserve each original group in character order and preserve every submitted separator and line boundary. Under mixed insertions and deletions, a bound K on uncovered occurrences implies only D + 2I ≥ K. No rate is extrapolated to the codex. Neither having enough writing slots nor fitting a finite sample identifies plaintext.
