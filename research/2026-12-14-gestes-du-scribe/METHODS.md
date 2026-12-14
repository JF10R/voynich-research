# Stroke evidence and reading order in the Voynich manuscript

Study 89 · 14 December 2026 UTC

[Results in French](RAPPORT.md) · [Examples](EXEMPLES.md) · [Reproduction](REPRODUCTION.md) · [Provenance and licences](SOURCES.md)

## What can be identified

The low horizontal element conventionally transcribed `ch` is called a bench. The tall forms `t` and `k` are gallows. The working labels “overlapping” (`cth`, `ckh`) and “adjacent” (`tch`, `kch`) describe the transcribed layout. These labels do not assert a glyph inventory. A word is a field in a particular transcription. A sheet is the repository's bifolium grouping and can include more than one panel. Hand and section assignments are inherited.

We distinguish temporal order of pen movements, measurable geometry, a conditional choice between layouts, and the order of hypothetical reading units. The last of these would need a recoverable mapping or a prediction that the rival reading cannot satisfy. A significant association between shapes cannot supply that mapping on its own.

The repository history records successive internal decision points. The manuscript was already known. Partitions called `fit` and `test` come from earlier studies. The plans below are dated commitments within one study. There was no independent preregistration. Prior papers and images motivated the questions. The analyses share material. Multiplicity adjustments apply to the stated families and do not cover the entire research programme.

## 00–01 · Human paths and controlled renders

[Initial question](PROTOCOLE.md) · [Control choices](CONTROLES.md) · [Implementation](gestures.py) · [Evaluation](resultats/01-evaluation/summary.json)

The first filter on two-stroke background drawings yielded 53 crossings, below the planned 60. On the background set we expanded the candidate pool to drawings with at least two strokes and retained only the first qualifying pair of paths per drawing, with at least three points per stroke. We interpolated the intersections and cut boundaries. The resulting pilot had 280 examples. These choices were fixed before measuring the evaluation drawings. The archive format and initial file count were known.

Of 13,180 evaluation drawings, 10,206 had two or more strokes. The filter retained 78 crossings in six alphabets, 39 in each original order. Other strokes are omitted. Intersection coordinates are supplied. In the controlled renders a 12-pixel interruption with a nominal stroke diameter of 4 is large. Recognition of a gap and recognition of an intact bar each succeeded on 78/78. When two opaque intensities overwrite one another, the supplied trajectories in both orders were classified correctly on 78/78 each. The same readout noise is used within a pair.

With one uniform ink, exchanging the order of two paths left the rendered pixels identical in 78/78. A lift followed by resumption at the same location likewise gave 78/78 exact matches. For any deterministic image-only rule, equal inputs get the same answer. In a pair with opposite correct answers this yields at most one success. Randomisation cannot improve the expected bound on that balanced construction. This is a counterexample to universal recovery under the stated forward model. Ink accumulation, surface deformation, time-dependent colour and real starts and stops may produce additional evidence in an original. None is calibrated by these artificial interventions.

## 02–07 · Two landmarks above the bench

[Selection](sample.py) · [Neighbour estimates](anchors.py) · [Decision rules](DECISION.md) · [Image measurements](frame.py) · [Registration](register89.py) · [Inference](evaluate89.py)

**Selection.** We used the previous strict P0 paragraph reader for the ZL3b-n character stream with A/B and hand assignments. Of 3,128 fields containing a target pattern, 98 had another gallows and 475 lacked the identical indexed word in the map. This left 2,555. Pilot sheets A1 and G4 supplied 110 sites. Q1 was set aside for the second acquisition. The remaining 1,417 and 959 words belong to the two old partitions. Counts are available in the [roster](resultats/02-inventaire/eligible.csv). Agreement with IT2a-n here requires the same number of fields on the line and the same word at the ordinal in question. Other words may differ.

Pairs are disjoint within a panel, hand, tall type, exact preceding string and first-field status. Order all possible edges by absolute difference in fractional line position plus 0.25 for discordant paragraph role plus the absolute difference in lower ink coordinate divided by 4,000. Break ties by identifier and take the cheapest available edge until the minority arm is exhausted. This is greedy matching. It does not enforce the same suffix. The [fixed list](resultats/02-inventaire/pairs.csv) has 84 `t` and 79 `k` pairs on 86 panels in 40 bifolia. Hands 1, 2, 3 and 5 contribute 98, 12, 51 and 2 pairs. There are 94 and 69 pairs from the earlier partitions. Only 78 pairs fulfil the IT check for both words, before any landmark failures.

**Local frame.** The register supplies the gallows centre and a top hint. It depends on the transcription, and 325 of the 326 word boxes are automatic. Neighbouring short bodies outside the target triplet supply local slope, baseline and x-height. One x-height spans 24 resampled units. Four instances lack sufficient neighbour information. The upper detector sees neither the class nor the gallows type. It sees pixels at least 32 units above the estimated baseline. Inverting the excluded pixels checks the mask. An inaccurate baseline can still allow low ink above the mask. Two fitted axes supply spacing at a shared level. A separate upper bridge score supplies the second endpoint, the height of the upper junction above baseline. Missing measurements remain missing. The lower bridge is scored in a separate operation with threshold 0.32, chosen among seven pilot thresholds.

The pilot tested separate 10% and 20% scalings and recentering. Each endpoint and condition needed at least 80 comparable cases, median error factor at most 1.03 and at least 80% within factor 1.08. Changing vertical scale also changed the top hint in this first control. A later [withheld-hint check](resultats/13-amorces/summary.json) left that hint unchanged under 10% vertical scaling. The median measured height ratio was 1.100126 in 100 comparable cases. The summary function for that check reports factors relative to one, so its field called `median_factor_error` measures movement away from one. The planted target is 1.10. The [pilot record](resultats/04-pilote/controls.json) distinguishes measurable cases from the 110 intended. On manuscript pairs the low-bridge check needed at least 70% per class including failures. It recovered 145/163 overlapping and 130/163 adjacent cases. Incorrect classifications stay in the primary comparisons. The status string `span` originally covered a rejection as well as a valid spacing without height. Before the paired contrast we separated `span_rejected` from `span`. Three primary rejections and eleven rows across all settings are affected by this distinction. No numeric measurement was changed.

**Second acquisition.** Local SIFT correspondence centres are restricted to distances strictly between 115 and 600 Yale pixels from the target. Descriptors can have spatial extent. A RANSAC similarity transform transfers the Yale frame to the 2014 PSC image. The f8r pilot has ten complete repeats from thirteen candidates. It cannot meet the minimum of twelve and was excluded from the decision. The designated 28 cases are 25 on f93r and three on f71r. The latter lack reliable local baselines and two more sites on f93r fail. All 23 comparisons are thus on one folio. For each dimension we required at least 12 comparable instances, at least 75% within factor 1.10 and median error factor at most 1.05. Spacing passed on 22/23 within tolerance, height on 22/22. Low-bridge decisions agreed on 22/23. These results check repeat capture under a transferred frame. An error in the original frame can survive. See [individual records](resultats/05-photos/registered.csv).

**Estimand.** For each bifolium, average log ratios of overlapping to adjacent measures across its usable pairs. Average those means with equal weight, then exponentiate. Endpoints need at least 100 pairs and 25 bifolia. The percentile intervals resample bifolia 60,000 times at quantiles 0.0125 and 0.9875. The two-sided sign-flip test enumerates all signs up to 16 bifolia, otherwise draws 100,000 sign vectors with a plus-one correction. The two primary endpoints use a factor of two on the probabilities. Sign symmetry and independence across bifolia are assumptions. The material was never randomised. Mean equivalence requires the full interval inside [1/1.10, 1.10]. An effect beyond the practical margin requires the full interval outside on one side.

Spacing was measurable on 302 individual cases and 139 complete pairs. Height was measurable on 279 cases and 119 pairs. The [primary estimates](resultats/07-contrastes/estimates.csv) are 1.11116 and 1.00306. The former interval crosses the upper practical margin. The latter lies inside the equivalence band. The strict intersection of IT agreement and equal suffixes is a **post hoc** diagnostic with two increases among ten measurable pairs. The IT-only interval covers one. These are reasons to limit generalisation. They do not identify a cause.

## 08–09 and 12–15 · Masked readings and sensitivity

[First set](visual.py) · [Audit](audit.py) · [Second plan](RESERVES.md) · [Hints and landmark controls](hints.py) · [Fixed band](SANS_SOMMET.md) · [Implementation](strip.py)

Two model agents reviewed masked drawings independently of each other's replies. They are neither human palaeographers nor a new source of photographs. The first 100 fragments included 32 large displacements, all spotted by both reviewers. Both markers moved together in spacing controls. That task could not establish sensitivity to a 10% distance error. The second set used 60 other fragments, with widths unchanged or scaled about a centre by factors 1.10 or 1.40. The same reviewers, J/M then V/W, accepted all 20 unchanged controls. At 1.10 they flagged 0 and 1 of 20. At 1.40 they flagged 14 and 12 of 20. The [recorded votes](votes/) and the [grades](resultats/14-votes/grades.json) remain available. No re-scoring is inferred from the computational replay.

The first review flagged landmarks in P004 and P112. Dropping P004 changes the spacing increase to 10.94%. Dropping ten extreme pairs gives 9.04%. These are sensitivity checks. The published main result keeps the original cases. Moving the top hint by six units in opposite directions by class can change the spacing ratio to roughly 1.003 or 1.173. There is no evidence that either adversarial bias actually occurred.

This prompted a measurement within the 32–44 band with no supplied vertical top coordinate. It still uses the horizontal hint and the neighbours. The 154 pairs give 1.0792, with 1.0152 in 75 IT-concordant pairs. The overlap with the main sample and the membership change are given [separately](resultats/15-bande/result.json). This later diagnostic is conditional on having seen the initial results.

## 10–11 · Whole-word footprint and boundaries

[Plan after feasibility counts](ESPACE.md) · [Script](space.py) · [Widths](resultats/11-espace/width.json) · [Margin distribution](resultats/11-espace/position.json)

Within the full 2,555-site roster exclude segment starts, including restarts after a drawing. Require the same panel, hand, section, tall form and both identical outside strings. Compare medians of native ink-box width by layout within each set, then apply the bifolium procedure. The control uses interior words with and without one initial `o`, a matched remainder of at least three characters with one gallows, and no targeted triplet. One hash-selected comparison per bifolium gives 28/29 expected directions. Swapping the arguments and self-comparisons are checked.

In 36 sets comprising 85 sites from 25 bifolia the ink-width ratio is 0.931501, interval [0.890647, 0.971519]. Measuring to estimated neighbouring gap centres on the eligible subset gives 0.957820 [0.914359, 1.000286]. A tighter footprint and a wider internal gap can coexist. Even a real space saving does not demonstrate that the scribe used the shape in response to a lack of space.

A separate conditional test fixes the layout totals and number of final positions in each set. Its one-sided threshold is 0.025. The control enumerates 600 allocations and checks an extreme case. Only eight sets on eight bifolia have both layout and boundary variation, two involving drawings. Six overlapping forms occur at the eight ends. The tail is 0.1551. Under a fourfold odds increase, power is 0.1523. The planned minima were ten bifolia and 80% power. This question is unresolved.

## 16–17 · An exact conditional test of a writing rule

[Plan B](ORDRE.md) · [Script](policy.py) · [Control](resultats/16-temoin/reference.json) · [All results](resultats/17-politique/results.csv)

Use both inherited strict compound streams separately. In `front`, match the overlapping form to gallows then bench. In `back`, match it to bench then gallows. These are alternative expansions supplied to the comparison. Require one gallows and a nonempty remainder. Match on A/B, section, hand, panel, left and right remainder, and segment role (start or restart, then end, otherwise body). Keep every stratum with both gallows types and both layouts. This sample is separate in definition from the image pairs and does not require a map box.

For a stratum of size n containing a occurrences of `t` and e overlapping forms, the conditional count x of overlapping `t` has weight

    choose(a, x) × choose(n − a, e − x) × θ^x

Normalise within each stratum and convolve to obtain the distribution of the total. Under exchangeability θ = 1. The alternative controls use θ = 4 and 1/4. Use twice the smaller inclusive tail capped at one and a threshold of 0.0125 for four tests. Power sums the tilted probabilities over the null rejection set. Small-case brute force gives the same coefficients over 1,800 allocations. The balanced 64-stratum control has null size 0.00815 and power 0.99491 in either direction. The additional bifolium sign flips assume symmetry. Within-stratum repetition or long-range copying could violate the assumptions of the main test.

For `front` the two editions have 48 and 57 strata, 142 and 164 words on 28 and 34 bifolia. Both attain the planned power, direction and corrected significance. The observed counts are 54 and 63 against null means of 41.962 and 48.045. For `back` both corrected tails are small but power in both directions fails the 80% requirement. The results reject a restricted type-independent policy for `front` under its assumptions. They do not select an expansion. Two transcriptions of a shared page are dependent. Neither the old test partition nor completely concordant lines supply an independent confirmation.

Splitting the `front` totals into empty versus nonempty prefix was **post hoc**. ZL gives 39/46 versus 5/32 at the start of the word, then 15/31 versus 17/33. Of the 78 initial examples, 62 are in hand 1 and A, and 75 are inside line segments. No position interaction was specified as a primary test. See [position totals](resultats/23-limites/by_position.csv).

## 18–22 · A reader that can abstain

[Plan A](ORDRE.md) · [Final criteria](LECTEUR.md) · [Pilot](contexts.py) · [Distinct contexts](develop.py) · [Historical check](history89.py)

In the artificial task, compare an unknown masked sequence with a specified bigram and its reversal. For each work use the first half of normalised tokens as reference and the second half for queries. Fold j to i and v to u, remove combining marks, and extract lowercase Latin-letter runs. Choose 16 pairs per book by hash among pairs with at least 80 occurrences of each direction in each half and a first-half ratio between 1.4 and 4. Eligible words contain only one target and only one order. Compare both directions, then each with preferential masking at alternating word edges and about one quarter retention elsewhere. A decoy is a real bigram sharing an edge with a proposal, within a factor two of the geometric mean frequency. In collision controls the references have identical contexts.

The occurrence-based pilot recovered 18/32 common and 11/32 minority orders. Counting each full outside context once raised these to 30/32 and 30/32 on the same two pilot books. The positional pilot still missed one threshold. We froze that version for six other works. Reference sizes are balanced at the smaller count. The cap is 160 per arm including the query. Six views encode the left and right neighbours at one and two signs, the two immediate neighbours jointly, and the whole outside context. Compare weighted squared frequency differences with 399 size-preserving reallocations stratified by initial, final or internal position. At least four per side per included position and twelve overall are required. A compatible reference needs rank at least 0.10 with at least 70% query coverage. Its rival must have rank at most 0.01 with at least 50% coverage. Otherwise abstain. The ranks are decision statistics. We also swap the references.

Each positive family had to reach 80%, counting abstentions as misses. The six books yield [87, 79, 79 and 76 correct out of 96](resultats/20-ordre/scores.csv). The final family needed 77. All misses are abstentions. All 96 decoys and 96 constructed collisions were refused. Collision refusal is largely mechanical. The 576 decisions reuse words, pairs and books, so they are not 576 independent replications. These are new trials for the frozen procedure on works outside its pilots. The works themselves have appeared in the repository.

The Latin part of PEN's test file supplied 1,379 out of 1,879 records. Normalised source identifier groups were hash-split into 135 and 132 groups with 775 and 604 excerpts. These groups need not be distinct physical manuscripts. The mask step reads only `source`, `lang` and `manuscript`. For each mark, exclude stand-alone occurrences and words containing other special signs. Predictions for the query half were committed before scoring against `target`. The candidate readings and the public dataset were already known. This is a programmatic holdout with earlier supervised use in phase 39.

Word alignments retain equal sequences and one-to-three-word equal-length replacements flanked by matching material or shared boundaries. At least 12 alignments, coverage of at least half the eligible queries and at least 75% exact agreement on one expansion among all aligned cases are required. Other edits and unchanged aligned words remain in the denominator.

| Mark | Eligible | Aligned | Direct | Proposed | Assessable |
|---|---:|---:|---:|---|---|
| `&` | 61 | 23 | 15 | abstain | no |
| `ꝰ` | 313 | 157 | 120 | abstain | yes, `us` |
| `ꝓ` | 100 | 49 | 40 | abstain | no |
| `ꝯ` | 51 | 29 | 16 | `con` | no |

The historical requirement was three successes including `&`. Only one reference is assessable and the method abstains there. No historical success is validated. The artificial and historical gates both fail. **No reading-order classifier was applied to Voynich data.** The conditional test above uses no output of this classifier.

## 23 · Reconstructing the same inscriptions

[Implementation](audit89.py) · [Audit](resultats/23-limites/audit.json) · [Each segmentation](resultats/23-limites/roundtrip.csv) · [Earlier construction](../2026-12-13-coupures-obligatoires/EXEMPLES.md)

Two prefix-free inventories of 19 units reproduce the same 43 EVA strings at 41 concordant locations on f68r outside the motivating examples. They differ on four segmentations, including `o·ct·h·e·y` versus `o·cth·e·y`. These are conditional constructions under the earlier assumptions. The artificial string `octy` separates the inventories. Adding `cth` alongside `ct` to the first creates ambiguous parses. The program checks these controls and exact character reconstruction.

The equality proven is at the transcription level. Neither inventory specifies a physical trace model. No observation here forces either segmentation, and proximity to a star supplies no independently verified lexical value. Additional hypotheses would need externally justified predictions and a passed positive control before an interpretation could be evaluated.
