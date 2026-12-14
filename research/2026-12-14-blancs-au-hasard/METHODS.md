# Study 108 · Exchangeable omissions and the probability of a lost boundary

This is a retrospective mechanistic test on two transcriptions of one manuscript. The two readings and their intersection reuse data. This is neither a test of all verbose ciphers nor an inference of a historical key. The three decisions in order were [position](PROTOCOLE.md), [selection and lacunae](LIGNES_DIFFICILES.md), then [rate](TAUX.md). The latter two were designed after examining the earlier results.

## Reproduction

Run in this directory in a fresh checkout with assertions enabled. Python 3.14.6, NumPy 2.4.6 for the shared corpus reader and `highspy` 1.16.1, one HiGHS thread for certificate discovery. All cipher and transcription inputs used here are already in the repository. See the [IVTFF definitions](../../voynich_20261028/data/IVTFF_format.txt#L839), [reader and SHA-256 checks](../2026-12-14-codes-et-passages/dispatch.py#L30), [integer verifier](../2026-12-14-tables-inconnues/proof.py) and [reference spacing code](../../voynich_20261028/controls/naibbe_cv_vc_reuse.py#L455). Do not update the stored results when comparing solvers.

```sh
set -e
python3 bench108.py
python3 sample.py
python3 bounds.py
python3 test108.py
python3 verify108.py
python3 selection.py
python3 difficult.py solve
python3 rate.py trials
python3 rate.py
```

For verification with the saved witnesses, run `sample.py`, `test108.py`, `verify108.py`, `difficult.py` **without** the solve argument, and `rate.py` without arguments. These five steps do not require an optimizer. The two benchmark scripts and `selection.py` use optimizers for the simulated cases. The numeric tests in [margin.py](margin.py) and the separate [tail checker](verify108.py) use the standard library. Different solver solutions can change the strength of a certificate. The published decisions use the stored integer allocations.

## Conditional test

1. [sample.py](sample.py) extracts complete A and B P0 rows in ZL and IT requiring only lowercase letters and dots or commas after removing formatting tags. For the overlap, align by locus, class and exact letters without space indicators. A firm boundary requires two dots, a possible boundary requires at least one dot or comma. Index the internal edges by the number of characters on their left. A firm edge or endpoint on each side and no possible internal edge are required for a fragment to contribute to K. There are 2,473 aligned candidate lines, no class conflicts and 740 letter disagreements. Individual edition runs merge no observations.
2. [bounds.py](bounds.py) and [test108.py](test108.py) bound the count of occurrences unrepresentable by any one dictionary as in [study 106](../2026-12-14-tables-inconnues/METHODS.md). Such occurrences span distinct missing boundaries if deletion alone is permitted. Exactly matching IT inventories reuse the earlier witnesses. The fixed budget is 138 entries per role and the flexible budget is 414 in total. The covered text itself can be arbitrary.
3. Fix the unspaced text and its original eligible boundaries. Let S be the number retained and D the number omitted. For any pre-existing marker, let M be the original count of marked boundaries. Uniformity of the retained S-subset in S+D makes the survivor count hypergeometric. For each outcome the number of certain marked survivors V is at most the true count. There are at most H possible marked positions, U retained spaces and at least K omissions. Raising M to H, raising S to U and lowering D to K increases the upper tail. Equivalently, place H marks uniformly among kept and lost positions. Adding a kept slot or removing a lost slot can only help. If H would exceed population size, return 1. These inequalities hold pointwise even though the observed bounds are random. Uniformity in the selected domain is essential. Conditioning on the letters being accurately observed can invalidate the assumption.
4. In [all.csv](resultats/04-hypergeom/all.csv), `*q` marks positions immediately before q, `y*` those after y, and `yq` their intersection. There are 728 properties per set of readings, class and budget. Family threshold 0.05/13,104. Cells without a displayed probability were skipped by a rigorous lower bound above the threshold. If the mean number of lost marks is H K/(U+K), Markov's inequality at H−V+1 upper-bounds the complementary probability. A second formula counts subsets of lost positions for all 245 displayed tails and checks both boundaries of the two inversions on the 80 rejections. Decisions use exact integers. `max_k_nonrejected` is the largest K still not rejected at fixed H,V,U by this bound. `looser_V` is the first reduction of V that suspends rejection at fixed H,U,K. A suspension does not construct a solution.

## Failure modes

[bench108.py](bench108.py) uses 100 seeds, 300 lines per seed, 24 groups per line. Six one-letter U entries and two other disjoint six-letter inventories as P and S make the original spacing recoverable. A fair 15% draw is compared with an exception protecting `a`. The optimizer is supplied the six-slot budget and observed counts. The controls include incorrectly adding spaces before `m` and [dropping lines](selection.py) with an unmarked interior `a`. The latter operation selects on the draw itself and invalidates the test. These synthetic failures do not measure real transcription bias. Exhaustive checks cover 45,056 deletion outcomes counting the different numbers of marked positions, 1,364 tails and 41,283 weakened bounds.

[difficult.py](difficult.py) retains all eligible A and B P0 loci. Interruptions `<->` and `<~>` are fixed endpoints. A field with alternatives, free in-line notes or non-simple codes never contributes to K. Possible q counts include each `?` and the maximum over bracketed alternatives, including the first position unless demonstrably initial. Ligatures are expanded to EVA, reserved codes and apostrophes count as distinct. The assumption is that sign ambiguity within fields does not by itself hide extra visible separations. The exception is a budget for unknown-length runs (`???`) and comments about gaps, tears and possible erasure. The final audit added `<!gap and vertical jump>` at f89r2.27 and `<!erased?>` at f112r.1 to the allowance, taking ZL from 23 to 25 intervals. No group count used to prove K changed. IT has 18 intervals. For x arbitrary characters across g intervals, use H = finite + x and U = possible + x + g. Report x = 0, x = 8g and the first total x suspending rejection. No finite upper limit can be guaranteed from those markers alone.

For r false spaces and t visible ones missed, at most 2r + t previously usable fields lose their status. One valid relaxation uses K' = max(0,K−2r−t), V' = max(0,V−r), U' = U+t. The combined column gives a sufficient safe range below the first failure using r+t errors applied adversely to **each** term. The signs must stay fixed. This does not estimate how many edits actually occurred.

## Independent omissions at most 3%

[rate.py](rate.py) uses all loci and no marked-sign property. Independent deletions with rates at most p = 3/100 are dominated by independent p trials, using the same uniform random number for each eligible edge. Conditional on the original eligible population, the binomial upper tail for the true D out of S+D is therefore conservative. For fixed S the event is at least D successes before the (S+1)-st failure. It becomes easier on lowering D or raising S. Thus its tail is pointwise at most the one at K out of U+K. This argument accommodates unknown population size without choosing it from a grid.

With n = U+K and K/n above p, bound the latter probability by

`(3n/(100K))^K × (97n/(100U))^U`

using the exponential moment inequality for the binomial distribution. A zero exponent contributes one. Otherwise return one. Comparisons with the threshold use integer powers and cross-products. Base-10 logarithms are for display only. Sensitivity searches use approximate logs to locate a candidate, then exact checks on both sides of the cutoff. `relaxation` gives the first d suspending the bound with U+d and max(0,K−2d). `hidden` gives the first d with U+d and unchanged K. Neither number guarantees that a corresponding transcription exists.

The same stringent numerical cutoff is retained for 24 post hoc diagnostics. It is not a claim of multiplicity control across all studies. [New synthetic trials](resultats/06-taux/positive.json) use new seeds and paired random draws for three rates. They have simpler and smaller tables than the manuscript model. The calibration checks numerical validity and a strong alternative. It cannot establish sensitivity to modest departures or to a different unit definition.
