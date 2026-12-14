# 116 · Reading two properties in each of four sectors

[Protocol in French](PROTOCOLE.md) · [Control construction](ETALON.md) · [Assumptions after calibration](CALIBRATION.md) · [Post-result audit](AUDIT.md) · [Report](RAPPORT.md)

## Evidence and provenance

[Walters Art Museum, W.73, fol. 8r](https://thedigitalwalters.org/Data/WaltersManuscripts/html/W73/description.html) and the [digitized leaf](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000017_sap.jpg) show two ways of placing qualities in a wheel. The machine-readable strings come from the museum transcription in the lower diagram. Strip quotation punctuation. Split the four descriptions into element and season clauses, preserving the order in the catalogue. Use the four humours without silently amending the last one. A repeated pair in these descriptions prevents them from serving as another positive instance.

The Castilian source consists of four quotes in the apparatus of [Hugo Óscar Bizzarri, *Secreto de los secretos*](https://filosofia.org/aut/001/secreto3.htm), notes 69, 71, 73 and 75. They refer to the short text printed by Agapito Rey, *El libro de los cien capítulos*, pp. 64–65. Select the last quoted string in each note. Lowercase the alphabetic runs without removing diacritics. The resulting sectors contain 149, 125, 111 and 190 words. The same source supplies a diagnostic reduced to the three-word groups around the two adjectives. The text in the main chapters is not substituted for these excerpts. [PhiloBiblon, BETA manid 1420](https://philobiblon.upf.edu/xtf/servlet/org.cdlib.xtf.dynaXML.DynaXML?gobk=http%3A%2F%2Fphilobiblon.upf.edu%2Fxtf%2Fsearch%3Frmode%3Dphilo%26everyone%3Ddespensero%26text-join%3Dand%26browseout%3Dmsed%26sort%3Didno&source=%2Funified%2FDisplay%2F1420BETA.MsEd.xml&style=MsEd.xsl) lists this title at Madrid BNE 6608, ff. 7ra–8vb. Bizzarri gives 7v–8v in note 69. Neither copy was collated. This check is on the cited edition.

[MS 408, scans and details](details.tsv) were used for visual localization. The paragraph spans follow [ZL at f85r2](../../voynich_20261028/data/ZL3b-n.txt#L5224-L5248) and [f86v3](../../voynich_20261028/data/ZL3b-n.txt#L5595-L5635). Sector order in the data files is NESW, where W means west. At f86v3 the file order for Pb is NWES. It must be reordered. All Pb loci share the same numbering in the three files. In the GC alphabet only alphanumeric groups enter equalities. Codes with other symbols including possible significant distinctions are treated as unavailable. In ZL and IT accept only lowercase, unambiguous letter strings. Placements with unresolved groups consume their full positions. The additional one-wildcard statement is confined to IT at f85r2.

## Procedure

For each sector form all unordered pairs at distance one or two and ignore the number of supporting occurrences. Orient each pair in both directions. In the identity model the roots are the full forms. In the agreement model enumerate all common suffixes of length zero to two, keeping at least two characters in each root. Consecutive directed pairs must share the adjoining root and the four edge roots must differ. The agreement model requires two suffixes, each used on two sectors.

Three visible sectors thus give a path of four distinct roots. With two endings in a 2+1 distribution the single ending supplies the last inflection. In the fourth sector the two outer roots with this ending must both be present at the specified distance. Count distinct unordered forecasts before checking the omitted sector. A distinct completed cycle records the ordered edge roots and the ending at every sector. These are text-level solutions. Multiple physical occurrences or multiple boundary decisions do not provide independent evidence.

The two global conventions join or split every comma. IT has no commas in these blocks, so the second calculation is redundant. Each permutation keeps the sector vocabulary with multiplicity and the number of occupied slots. Use 999 draws, a plus-one estimate and a conservative factor of 20 for the global comparisons. The only positive cycle already appears in a global convention. No hit depends exclusively on a mixed segmentation. The post-result check holds line position categories fixed within each sector and reports raw counts separately. There is no inferential claim after the failed calibration.

Two cross-checks avoid dependence on the path search. In small controls enumerate all combinations of directed pairs from physical positions and compare with the main algorithm. For the real panels, build dictionaries of unordered edges separately in each sector, pooling compatible segmentations within a sector. A single pair per sector suffices, so a compatible combination need not use the same boundary vector across different sectors. Enumerate suffix assignments and intersect the vocabularies at each boundary. Verify every implied pair against its sector. With a single wildcard, the unknown root must be present on the other side and its ending must be present in another sector. The other member of the pair must remain legible. All 24 known adjective deletions, in the two Latin sets and the short Spanish set, retained their true answer among the allowed fillings. Neither the unknown nor the stem can introduce an unshared quality into a cycle.

## Reproduction

Python 3.14.6, standard library, no optimization. The [file list](sources.tsv) gives byte hashes and URLs. Put the first two unchanged HTML files in a local directory named by `ROTA` and the third file in the directory named by `PLACE_91`. The JPEG is only for visual checking. No network service is used by the scripts. From this directory in a clean checkout run

```sh
python3 -B controls116.py
python3 -B sectors.py
python3 -B permute116.py
python3 -B audit116.py
git diff --exit-code -- resultats
```

The checkpoint at [the end of the calibration](CALIBRATION.md) rejects predictions by both rules. All reported proposals from the manuscript are diagnostics of ambiguity. A separate checkout and the same external bytes reproduced every result file exactly.
