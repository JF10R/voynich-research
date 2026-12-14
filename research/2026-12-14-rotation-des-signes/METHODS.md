# 102 · Deterministic rotation of alternatives

Work plan in `3ff0dac`, mechanism checks in `fcef779`, application and selected visual illustration in `8066251`. These identify local steps. No external registration or independent blind reading of the Voynich is claimed.

## Run from this directory

Use unoptimised Python 3.14 and its standard library. Both manuscript transcriptions and the earlier bifeuillet split are tracked. Set `CTRL102` to an external directory containing `key.html` and `webtoy.html` as recorded in [the control manifest](resultats/01-temoins/sources.json), as well as `ligne32.jpg` and `ligne41.jpg` from [the f76v manifest](resultats/03-f76v/sources.json). Set `PLACE_91` to a directory containing the pinned Vulgate ZIP plus the three additional IVTFFs in the latter manifest. No script downloads data. Hash checks deliberately fail on modified editions. A later server rendering of HTML or a JPEG may be bytewise different. Obtain the recorded version for byte replication.

```sh
python3 -B calibrate.py "$CTRL102" "$PLACE_91/latVUC_vpl.zip"
python3 -B manuscript.py
python3 -B verify102.py
python3 -B witness.py "$PLACE_91" "$CTRL102"
```

The middle two commands also work with just the repository and the committed calibration outputs. The JPEG check authenticates files inspected separately. It performs no automated reading. The Z408 scan compares 408 symbol positions across two renderings on one site, then uses the published solution for verification. No plaintext or page capture is republished. One of 8,855 possible quartets qualifies. Sixteen of 40,320 permutations of the middle eight lines still fit the order with its phase fixed from the first third. This previously known example does not provide a blind p-value.

## Observation and exact contradiction

Group `runs` greedily recognises `cth ckh cph cfh ch sh iii ii eee ee` within a token and then uses literal EVA characters. `benches` omits grouping consecutive i and e, `EVA` is literal and `words` uses complete graphic groups. These encodings are hypotheses. Individual editions also contribute clean segments separated by illegible or uncertain groups, comments and figure boundaries. The primary joint core requires identical whole P0 lines at the same locus, dot-separated lower-case terms with only paragraph and technical markup removed. Hand labels come from headers with local changes in metadata. A sheet is the inherited Q/B index. Numeric hand agreement is required for the joint hand calculation.

Project a strict cyclic family of distinct members onto any two of them. Its subsequence alternates in every contiguous segment. Hence a member between successive occurrences of another must be present exactly once. In each key domain find one repeated-symbol interval, list alternatives appearing once in it, and check each alternative in both directions throughout that domain. A failure list disposes of every possible partner. Fresh starts between segments only weaken this necessary condition. A form never observed twice in one segment cannot be excluded from a family with an unseen partner by this method. Feasibility of every pair separately need not yield a single valid order across independent segments. The independent verifier reconstructs all intervals and checks all partner intersections and source receipts on the joint core. The fixed-pair lower bound divides the count of bad projected adjacencies by two and rounds up, assuming token edits on already segmented strings.

## Separate continuation experiment

A pair must have 20 hits of each form in that partition, at least eight within-line transitions in total, ten transitions across lines within uninterrupted runs, at least three in either direction and at least three different panels contributing crossings, with no violation. Consecutive P0 lines must belong to the same view and uninterrupted paragraph. A panel is the view label, and multiple lines in a view are dependent. The saved split is reused as a transfer exercise. No training pair qualified on the manuscript. There was no fitted pair to take to a holdout or to a permutation test.

In each of 40 draws per level we circularly sample 32 pieces of the same Vulgate text, with 32 lines of 45 letters or 10 words each, split 16/16 by piece. The top three plaintext types receive respectively 2, 3 and 4 distinct aliases for a total of ten true pair relations. The cycle restarts by piece. Identifiers are scrambled and no answer is given to the pair finder. Positive power requires 90% recovery and 99% precision, with at most two alarms per 40 trials per negative control. The free-choice, block, line-reset and shuffled-line decoys test four failure modes. The separate random generator includes an actual counter. Its success demonstrates why recovery of a counter cannot establish meaning. The letter-level strength in these balanced, common-target simulations does not carry over to rare units, irregular transitions or transcription noise.
