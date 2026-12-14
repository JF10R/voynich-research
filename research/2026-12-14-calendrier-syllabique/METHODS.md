# 105 · Calendar capacities and the order of four labels

The [original plan](PROTOCOLE.md), [transcription audit](CONTROLE_DES_LECTURES.md) and [position audit](CERCLE.md) delimit three different stages. The latter two use already observed data. All claims are conditional feasibility statements. There is no independent reading of Voynichese in these experiments.

## Inputs and transformations

* [Erik Drigsdahl's table for GkS 79 2°](https://www.manuscripts.org.uk/chd.dk/cals/gks79cal.html) supplies two numbered entries per HTML row when present, except for headers. The parser checks every day and month. It uses the short strings in the day cells. His [French text](https://www.manuscripts.org.uk/chd.dk/cals/cisiojan.html#Enianvier) supplies whitespace and punctuation separated runs of letters on twelve lines. July has 30 such runs. We do not correct the text. Normalize to lower case a–z with i/j and u/v merged. The resulting 365 Latin slots use 207 distinct strings and 364 French slots use 221. Integer IDs are assigned by first occurrence in January–December order, separately in each source. See [file pins](resultats/01-calendriers/inputs.csv), [normalized row hashes](resultats/01-calendriers/summary.csv) and [IDs](resultats/01-calendriers/ids.csv).
* The ZL3b and IT2a files in `voynich_20261028/data` are checked against [the pins from study 102](../2026-12-14-rotation-des-signes/resultats/02-lignes/inputs.json). We match 299 `@Lz` or `&Lz` identifiers, remove a leading time annotation, then require only a–z with optional single internal dots. Any other annotation or uncertainty, including a trailing editorial comment, makes that slot free in this conservative filter. In the joined sensitivity, remove commas and periods first. A free slot is a new singleton code. A compound retaining dots is one label. Adding [GC2a](https://www.voynich.nu/data/GC2a-n.txt) checks a case-sensitive equality relation using ASCII letters and digits with optional internal dots. We never convert GC symbols to EVA. A repeated three-way code requires agreement between ZL and IT at each slot as well as an identical GC string at all its occurrences. The individual GC test uses GC alone.
* [Image and text references](DETAILS.md) point to sources and coordinates. All descriptions are post-selection comparisons. The local Yale JPEG hashes refer to full images. Timestamps are editorial approximations. The circular order comes from ZL's sequence between `f72r2.6` and `f72r2.22` and image inspection. A comment between .19 and .20 mentions a figure without a label.

## Feasibility with no within-month order

Every label type chooses one unit, shared across every location of the type. Several types may choose the same unit. For every unit and month, their total demand must not exceed the number of slots carrying that unit in the month. The month must have enough slots for all labels including singletons. These conditions are sufficient because singletons can fill arbitrary unused slots. No plaintext spelling is assigned in advance.

[capacity.py](capacity.py) checks size, then each repeated type's domain, then joint feasibility by recursive assignment up to eight types or Z3 cardinality and pseudo-Boolean constraints for larger instances. A recursive branch can omit equivalent candidates with identical remaining capacities. Every satisfying solution is cross-checked. The decisions `length`, `single`, `joint` and `ok` refer to the first failed test or to compatibility. The 90 [configurations](resultats/03-inscriptions/summary.csv) reuse data. The length failures include the deliberately undersized February, and their domain counts are inapplicable. The column `single` counts individually forced domains, not total solutions. The 5,618 enumerated small cases include two specific tests. Of these cases, 110 also went through Z3. On the 400 known calendars, one or two codes per unit were chosen independently and assigned after sampling the days. The excess controls violate a capacity by construction. Between-month shuffles need not fail. The controls use more repeated types than the manuscript.

[third.py](third.py) solves the ordinary alignment again by directly enumerating residual day use in a different order with no solver, pruning only failed capacities. It verifies an explicit 299-day allocation for every compatible case, including how to fill the free slots. [examples.csv](resultats/04-lectures/examples.csv) consists of arbitrary witnesses, never translations. Fix each candidate assignment in turn and check for a completion to get [all feasible IDs](resultats/04-lectures/options.csv). Find all smallest infeasible sets of **types** by size and all smallest sets of individual **occurrences** whose release as singleton codes allows the original two-edition problem to pass. The auxiliary randomization shuffles all codes including free ones among the same 299 slots, seeded identically across paired readings. The proportions describe this diagnostic, not a calibrated probability of any historical model.

## A posteriori order test

[circle.py](circle.py) assigns a run of fifteen dates in a 30-day cyclic month to fifteen inscribed positions. It allows a missing date inside the run or outside. Starting days, positions of the break and either orientation are free. Enumerating all ways to delete one day from the month and take fifteen adjacent survivors gives the identical set of 13,500 date vectors. The four inspected labels have zero-based indices 2, 3, 4, 11. Of the 960 distinct projections, any candidate would require equal units at the first and third indices and at the second and fourth. No other equality is required. The empty [accepted file](resultats/05-cercle/possible.csv) is deliberate.

Dropping the contiguous run while keeping order and the links to August and December reduces the problem to intersection of two chords. Inside the June spectrum choose every repeated pair also present in the appropriate other month. Test all disjoint combinations for alternation. The [version without cross-month links](resultats/05-cercle/no_links.csv) was added after checking that inference. In Latin, December alone already forces 24 and 26 June. The only day inside the shorter arc carries a unit with multiplicity one. With neither link there are two possible interleavings of date pairs up to exchange of labels. The French version has none.

The check counts 3,024 cyclic order decisions on a nine-position wheel against explicit permutations, 20 small wheel/width comparisons, 100 fresh insertions with a skipped internal day and two equal pairs, and 200 simulated historical runs. These establish correctness for the rule tested. Missing other calendar traditions, spelling variants and an unknown traversal remain substantial limitations.

## Reproduction

Python 3.14.6, lxml 6.1.1 and Z3 command line 5.3.1 were used. Set `CAL105` to a directory with the five HTML files listed in the input manifest, plus `1006203.jpg`, `1006204.jpg`, `1006206.jpg` and `1006207.jpg` from Yale at full size. See [Gémeaux receipt](resultats/05-cercle/image.json) and [other receipts](resultats/04-lectures/inputs.csv). Set `PLACE_91` to the directory containing `GC2a-n.txt`. Run in this directory without Python optimization.

```sh
python3 calendar105.py "$CAL105"
python3 control.py
python3 panels.py
python3 third.py
python3 circle.py
python3 figure.py
```

To reproduce only the logical tests from the archived unit IDs, run `control.py` and `panels.py`. The two audit programs also verify the provenance of the external files listed above. The diagram shows cyclic order with abstract equal spacing.
