# Study 109 · Recovering a common order in paragraph endings

The [plan](PROTOCOLE.md), [calibration choices](ETALON.md) and [implementation details](CADRE.md) appear in that order in the local Git history. A four-document pilot was known when designing the method. The last note fixed the manuscript details and injection controls after the historical and synthetic controls. The real folios had been studied previously. The later [arithmetic audit](check.py) is a second implementation of the decision counts from saved windows.

## Inputs and execution

Use the unchanged `MILAN` and `PLACE_91` inputs of the [previous study](../2026-12-14-messages-en-double/METHODS.md). They contain [the original transcriptions](../2026-12-14-messages-en-double/SOURCES.csv) at revision `5175e69292b3c1a71674773411e48da8ddaaf9b0` of dbourdeau/cyphersolver and two [corpora](../2026-12-14-alphabet-de-ligne/SOURCES.csv), `latVUC_vpl.zip` and `ita1885_vpl.zip`. The other files are in this repository. Python 3.14.6 and NumPy 2.4.6 were used. Run from this directory with assertions enabled.

```sh
set -e
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for step in order known dispatches pages injections check
do
    python3 -B "$step.py"
done
```

The [illustration](https://collections.library.yale.edu/iiif/2/1006275/full/full/0/default.jpg) in the French report is a visual check only. The local Yale JPEG has digest `5700486404459fe1abfc11f6347aa0171bd651e39bcf71d594beecfb170ed8a3` (SHA-256). The position was selected after counting. No image classifier or retokenization based on this instance was used.

## Signed order

For two symbol IDs x < y observed m and n times respectively, use the sign of precedence at the first encounter, minus (m−n)/(m+n). Set absent pairs to zero. The first encountered ID among the m+n positions would be x with probability m/(m+n) under uniform permutation. This removes a frequency effect while preserving order. It does not remove dependencies between successive signs. `order.py` checks 9,840 possible short sequences in 164 composition classes and compares 1,092 small sign problems against enumeration.

Each observation is the difference between this vector at two line ends. Average within sheet and then across training sheets. Compute the dot product of that average with each assessment sheet. Compare the sum of the resulting scores to all sign flips, or 99,999 draws plus the observation when there are more than 18 sheets. A flipped subset must sum to at most zero to match or beat the original sum. Numerical ties use 10⁻¹⁰ on the difference in total. For all nine actual comparisons we used every assignment. `check.py` uses exact rational arithmetic from the saved signs, checks the cut at zero and also the numerical tolerance. An order requires at least ten sheets on each side, a positive overall mean, a positive sum after deleting any one assessment sheet, two thirds of assessment sheets strictly positive, and a one-sided tail no greater than 0.01. Require success in both transcriptions at once. The common subset is a sensitivity check. Sign exchangeability is a reference assumption. Paragraph termination may itself alter the writing.

## Historical and synthetic controls

`dispatches.py` parses only left-hand sign identifiers and specially marked closing sequences in 14 continuous transcripts. It verifies input digests and the sign stream before restoration against study 107. For each document, score the terminal length-16 vector against all other fixed pilot terminal vectors. Rank against length-16 windows in the preceding text from position zero, at stride 16 and stride 1. Internal ties count against the terminal window. The reported title truncation for document 8 retains the last eight symbols, including the two identified nulls. Comparisons confound length with title removal. The second agent’s pilot and dependence on a transcriber's readings preclude any independent historical accuracy estimate.

`known.py` draws disjoint 16-letter positions anew within each trial of 384 windows, 50 keys per source. This does not require distinct content. An independent fair choice of two signs represents each clear letter. Simulated positives replace a full or a Bernoulli half-sample of first windows by the first 16 normalized letters in order. Comparators use a fresh shuffle of those same signs, no replacement, or a fixed text fragment with homophones. Each case has 16 training and 16 assessment pseudo-sheets with six pairs per sheet. Score the 120 distinct letter pairs across four spellings per pair. The known reference order is used only for evaluation. Wrong and unavailable signs both count against the numerator. Exceeding the 90% recovery criteria on full tables and meeting the 5/100 bound on null alerts qualifies testing of a recurring order. The fixed-formula counterexample prevents alphabet identification. The Timm control uses consecutive groups of six eligible lines, six such pairs per pseudo-sheet, without claiming that these boundaries exist in the original.

## Manuscript and recovery at observed sizes

`pages.py` reads A and B P0 records using the [input digests](../2026-12-14-rotation-des-signes/resultats/02-lignes/inputs.json) and [prior split](../2026-12-12-initiales-masquees/resultats/01-inventaire/split.json). Consecutive records must have consecutive locus numbers, on the same page within one paragraph and with the same numerical hand tag. Exclude continuation alignment `=`. Only use certain lowercase fields at the very end, ignoring metadata, stopping at uncertainty, special glyphs and drawing breaks. Both full stops and commas separate runs during left-to-right grouping of `cth ckh cph cfh ch sh iii ii eee ee` and single residual letters. For ablation remove the last group only if preceded by a full stop, then take the previous 16 signs on both lines. `matched` keeps the same observations without ablation. `before` contrasts the preceding two lines where all three are long enough. `common` requires matching windows, hand and class in the two editions at the same paragraph end. This can allow spacing differences. Eligibility and table order do not identify the physical strokes.

For each of 100 fresh keys in `injections.py`, use 32 reserved IDs for 16 values. A common random draw for each distinct end locus determines replacement in each of four nested samples and throughout the editions. Keep all original comparison lines, sheet assignments and case counts. New IDs never overlap ordinary signs. Thus any observed training precedence among these pairs is correct by construction. Report the number recovered with all 480 as denominator separately from the order decision. It is an optimistic visibility check. Neither a detection limit on natural data nor a confidence bound on filler frequency follows.
