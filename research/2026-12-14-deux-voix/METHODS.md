# Study 112 · Distinguishing the roles of alternating markers

The [question](PROTOCOLE.md), [implementation choices](DECISIONS.md) and [calibration decision](TEMOINS.md) were recorded before the corresponding scores. The passages, colours and photographs had already been seen. The experiment tests cross-bifolio prediction under the selected representation. It does not validate a decipherment.

## Replay

Python 3.14.6, NumPy 2.4.6, assertions enabled. Set `YALE` to the directory containing [the two pinned archives](../2026-12-14-gestes-du-scribe/sources.csv) called `allen-glyph-map.zip` and `latin-library.zip`. Run from this directory.

```sh
set -e
for x in known112 locate112 transfer112 audit112
do
    python3 -B "$x.py"
done
```

For a replay from the stored associations, run the last two scripts. The last script checks the observed cohort and all its rational decisions, including the 64 directions per analysis, with the standard library. No parameter is fitted on the controls.

## Sources and limitations

- The Latin Library via [CLTK revision 76229ac](https://github.com/cltk/lat_text_latin_library/tree/76229acaf02efd1964ac32009408a90b6f279758). [Alcuin, Disputatio](https://www.thelatinlibrary.com/alcuin/rhetorica.shtml), `alcuin/rhetorica.txt`. Read bracketed chapter numbers, then pair consecutive K and A after removing those speaker labels. Six blocks use the chapter of the first part. Ignore orphan turns and turns shorter than four groups. [Aquinas, Summa, example](https://www.thelatinlibrary.com/aquinas/q1.2.shtml), 80 available `aquinas/q1.*.txt` files. Blocks of articles are split on ARTICULUS headings. Require one line for each of the two selected openings within an article and preserve their order. Full blocks keep entire numbered questions together, ordered by number among available files. The 120-pair diagnostic uses six fixed runs of 20 and may split a question. In these constructed controls position is reversed on alternate pairs. No medieval colour annotation is implied. Trial flips use separate deterministic seeds per control. Distinct roles can survive formula deletion through stereotyped follow-up phrases, as seen in Thomas.
- [Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046), Yale University Library. Colours come from [study 111](../2026-12-14-rouge-et-lune/INVENTAIRE.md). The detail for f103v has SHA-256 `21015ccef10475a4605be6b796ada25d336a9f99bd8cdd5eb48a827061d8748e`. [ZL 3b and IT 2a](../../voynich_20261028/data) supply printed group sequences. There is a gap at f106r.29 in IT. That line is not selected by a star comment. No other number differs in these 23 lists. Identity of numbering does not guarantee agreement about boundaries. The default association is to the line after each ZL comment, plus f107v.45 confirmed on the image. This selects 322 P0 and one Pr locus. The `<%>` test respects each edition separately. Hands are IVTFF header codes with inline updates. A real change in the assigned hand from 2 to 3 at f115r.13 in the data excludes a pair across those codes.
- The vertical sensitivity test uses [Ryan Allen's glyph map](https://ryanallen.com/voynich/glyph-map.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), including the Voynichese Project boxes and ZL placements. See the [full contributor notice](../2026-12-14-gestes-du-scribe/SOURCES.md). We adapted coordinates by taking the median of the three individual bounding-box midpoints and comparing the resulting line heights to our centre estimates. The resulting coordinates remain under CC BY 4.0. For 308 of 323 assigned loci, three initial boxes are available. For 237 centres, the associated line is uniquely closest among lines with this information. A nearest-line mismatch may reflect a sloping line, the layout or a mapping error. Neither reading uses geometry to shift the selected line. Around f104r.2, for example, alignment with a star does not guarantee a paragraph opening. The optional checks mostly overlap. Their sample sizes differ and their outcomes are dependent.

## Decision rule

A pair vector is the difference between opening features at the red and the pale star. Four whole words and their one- and two-character prefixes and suffixes are counted, once indexed by position and once pooled. No external alphabet order is used. On each of six physical bifolios, average the vectors. The test statistic is the mean of the 15 dot products between different bifolios. Enumerate all 64 ways of multiplying each bifolio mean by +1 or −1. A large statistic means agreement in which forms favour each colour. Flipping every sign at once preserves it. The resulting tail count is conditional on exchangeability of the signs of the six bifolio effects. These are fixed pages with strong layout constraints and no random colour assignment. The test is a conditional diagnostic.

Assign each pair by comparing its two openings to the average over the other five bifolios. A positive dot product of the difference with that average is correct, zero receives half credit. The threshold is at most 5% of sign assignments reaching the observed statistic and strictly over 60% accuracy in each order. All comparisons are exact integer operations using separate least common multiples for the two denominators. `audit112.py` repeats them with rational numbers and independent feature extraction. The rank control replaces red and pale by first and second in every pair. The more elementary constant baselines need no text at all. Neither baseline has to identify the rarer order.
