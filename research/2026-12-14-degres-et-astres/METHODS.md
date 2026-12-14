# Study 110 · Inferring a planetary ruler from a repeated label

Initial [scope](PROTOCOLE.md), [comparison rules](DISPOSITIONS.md) and [later checks](VERIFICATIONS.md) are in French. The relevant repetitions and their geometry were already known to the project. The contradictions are conditional statements. There was no new blind evaluation of the manuscript, no power claim on the historical prevalence of any model and no assignment of meaning based solely on compatibility.

## Inputs and execution

Python 3.14.6 with its standard library, assertions on. From this directory in a clean copy, run

```sh
set -e
for x in sources110 calibrate compare110 witness110 audit110
do
    python3 -B "$x.py"
done
```

All computational inputs are tracked. `sources110.py` checks both main transcriptions and the SHA-256 of [study 105's alignment](../2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv). That file holds the previously downloaded [GC transcription and source line references](../2026-12-14-calendrier-syllabique/resultats/04-lectures/inputs.csv). The previous [alignment script](../2026-12-14-calendrier-syllabique/third.py) can be used to verify it separately. GC has different symbol IDs. Equality requires the same full literal reading at both sites within each transcription, without converting GC. ZL and IT must also agree with each other. A full stop marks a firm separator. Only lowercase ASCII fields are eligible in ZL and IT, alphanumerics in GC. A class used once cannot constrain a reading when synonyms are unrestricted.

The geometric units are the 29 `@Lz` blocks of ZL. They represent ten signs, including the split Aries and Taurus panels, one central label in Pisces, and the gap after `f72r2.19` explicitly described by ZL. A “sign” in the output means one zodiac sign. A label and a figure need not be in a one-to-one relationship. [The working table](resultats/01-tables/blocks.csv) gives every slot, including the gap. A moved gap retains the same slot ID for bookkeeping.

Historical rules and hyperlinks are in [the plan](PROTOCOLE.md). The planetary IDs S J M O V H L are Saturn, Jupiter, Mars, Sun, Venus, Mercury and Moon. `Egypt` and `Ptolemy` use the two online tabulations in book I of the *Tetrabiblos* as displayed. `LibraM` manually changes the final six positions of Libra in the second table. It is a sensitivity analysis. `faces` starts with Mars and advances through the seven IDs every ten degrees, without resetting. `one` resets to the domicile ruler of each sign and advances one ID each degree. These last two procedures can be checked by formula. This is a comparison against historical conventions. The intended source of any manuscript passage remains unknown.

The Yale regions cited in the report were inspected as photographic evidence. Full source digests for 1006203, 1006206 and 1006207 appear in [this file](../2026-12-14-calendrier-syllabique/resultats/05-cercle/image.json) and [the image inventory](../2026-12-14-calendrier-syllabique/resultats/04-lectures/inputs.csv). Additional region hashes below cover the JPEG returned by Yale, which can change with server encoding.

| Region of image 1006203 | SHA-256 |
|---|---|
| [Taurus](https://collections.library.yale.edu/iiif/2/1006203/3050,1270,720,800/full/0/default.jpg) | `022907c7b35c86859694fe2006a7f197ac7e0932a066b83f7e6a9a58a046a26b` |
| [Gemini](https://collections.library.yale.edu/iiif/2/1006203/5420,645,690,812/full/0/default.jpg) | `e31bea811976551dbec8552a81b01ff4a93fb7e8aa254f470c8f7656b78d3bf4` |
| [Gap sector](https://collections.library.yale.edu/iiif/2/1006203/4080,770,780,1160/full/0/default.jpg) | `adaf6f07be9a156462719ea185bff098ab67626702e4c22bc891d02755b99860` |

## Complete search

Give each recurring label one planet, allowing arbitrarily many labels per planet. For a sign with b blocks, fix the first block as the origin in block order and enumerate all 30 starts and all (b−1)! orders of the other blocks. Every cyclic concatenation has such a representation. Within each block allow any rotation and either direction. Even short rows are granted those freedoms. For the sliding comparison, allow the missing inscription anywhere in its 16-position block with the other fifteen in their original cyclic order. A fixed start and the set of positions used by one block do not depend on the local rotation. Thus identical local value vectors can be collapsed for a given start. Keep a witness for each unique vector.

`layout.py` uses bit sets of local value rows, with one mask per slot and value. Intersect these masks within each block for every recurring label and possible value. A branch fixes one label value. Remove local rows now impossible, remove starts with no surviving rows, discard paths requiring unavailable starts, and trim rows that occur in no remaining path. Trim alternatives that have lost every supporting row within even one required block. Iterate to a fixed point. If every required value has been fixed and a path remains in each sign, any remaining row for that path in each block supplies a witness. Otherwise search all alternatives for an unresolved label. The order heuristic prioritizes labels on several blocks of the same sign, then small domains. This solver was optimized after two incomplete runs of the synthetic trials. The observations were still unopened at the time of those optimizations. The seeds, gates and solution space were held constant.

`capacities.py` implements a second, weaker question independently. Without order each recurring code consumes its multiplicity in each sign from a common choice of planet. Nonrecurring or unreadable positions use the remaining capacities in arbitrary order. `compare110.py` searches subsets by cardinality up to three, then uses deletion if needed. Each reported rejection here already has a single-class certificate. A single deletion outside an impossible subset cannot restore feasibility. For accepted ordered cases each domain is computed by pinning each possible value separately and testing for a full witness. Under `free` the output explicitly gives only an example assignment.

## Test coverage

`calibrate.py` compares 1,080 toy boards to exhaustive Cartesian enumeration including sliding. Another 480 toy cases check the unordered problem. The five rule tables each have 100 fresh trials in each of three regimes. In the dense trials, randomly permuted ID pools allow eight spellings of each value. In sparse trials only the multiplicities of recurrent classes agree with the chosen real transcription regime. The simulator randomly places repeated codes on matching planet slots. Other slots impose no equality. Sampling an available planet before sampling its positions is a design choice. We did not match the manuscript's exact allocation of repeats to rings. Controls retain the stated gap. An exact planted assignment is checked, then each alternative is challenged by excluding the truth. The sparse tests separately compute all admissible values. The deliberately impossible examples require one more occurrence within a sign than any one planet could cover. Shuffles are feasibility baselines with no claimed exchangeability or calibrated historical null model.

`witness110.py` computes the minimum repair for faces by minimizing losses of occurrences separately in each label class, then testing all Cartesian combinations of these minimal repairs for joint attainability. The separate phase check changes the starting offset and reverses progress through the astrological cycle or through blocks of three. Sign ranks stay those of the fixed Aries-to-Pisces array. It also enumerates all placements locally in Gemini and Cancer. The nonunit strides only check local compatibility. Counting all fifteen labels without a gap as a contiguous block frees a separate sixteenth location elsewhere. The two proposed Cancer lists follow [the earlier inventory](../2026-11-18-sept-astres/sources/SOURCES.md). These historical proposed matches are conjectures.

`audit110.py` imports no solver. It rebuilds the Gemini sequences independently by cumulative endpoints, counts matches by assigning loci to degrees in the opposite direction, derives the face lower bounds from intersections, checks the five saved full witnesses and enumerates the Cancer comparisons. Assertions verify the reported endpoint conflicts even when the degree range straddles 30→1. These are independent calculations within one project, without an external palaeographic audit.
