# Study 114 · One missing name and the eclipse of 1415

[Protocol](PROTOCOLE.md) · [Calibration](CALIBRATION.md) · [Report in French](RAPPORT.md)

## Reproduction

Keep the adjacent [study 113](../2026-12-14-cinq-figures/METHODS.md) and its files, the [study 105 extension](../2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv) and the [raw ZL transcription](../../voynich_20261028/data/ZL3b-n.txt) in the repository. Use the same environment and external directory as study 113. Add the first three items in [sources.tsv](sources.tsv), unmodified. The fourth is the HTML page viewed for interpretation, whose checksum is recorded for reference. The last is a dynamic JPL query. Its numerical extract, [jpl114.csv](jpl114.csv), is provided. It contains columns 1, 2 and 5 from the CSV observer table between the `$$SOE` and `$$EOE` markers, in the order of the 19 source events with positive local magnitude from 1395 through 1445. No image is redistributed. The [region identifiers](details.tsv) document the six details read directly from Yale.

```sh
export ASTRO=/path/to/external-data
for script in eclipses ranks compare114
do
    python3 -B "$script.py" || exit 1
done
```

## Three different times

[eclipses.py](eclipses.py) parses [NASA 1301–1400](https://eclipse.gsfc.nasa.gov/SEcat5/SE1301-1400.html) and [1401–1500](https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html). Credit for eclipse predictions goes to Fred Espenak and Jean Meeus. Subtract the tabulated ΔT in seconds from the [dynamical time of greatest eclipse](https://eclipse.gsfc.nasa.gov/SEcat5/SEcatkey.html) to obtain the global time on the UT scale. Nested within a calendar day, these are different times from the local calculation by END and our local peak from Astronomy Engine. The local point is a fixed representative of central [Prague](https://en.wikipedia.org/wiki/Prague), not a historical claim about a location. The source magnitudes determine the selection. The local disc area fraction from Astronomy Engine is not used as a diameter fraction. Where maximum obscuration occurs below the horizon only part of the local interval can be seen. No strong test event has this issue. The angle is the geocentric apparent solar ecliptic longitude of date at the indicated time in all three calculations. No topocentric change of zodiac has been introduced. The published coordinate for 1415 is only given to a tenth of a degree. The extra digits allow comparison of implementations.

## Two different ordinal units

[ranks.py](ranks.py) builds separate maps using the [inventory](https://end.rito.one/solved/data/all_299_figures.json) and the panel labels, then derives the expected order directly from ZL Lz rows on the photographed pages. The inventory counts the unlabelled figure, the inscription map omits it. The central Pisces inscription does not identify another figure. The two missing signs are left unassigned. Each map is checked against the ZL stream at both limits and the centre of all 360 right-open intervals, including the 360° wrap. Source-time longitude at JPL and Astronomy Engine gives identical rank assignments. The independent local times recover all five check labels identified via JPL. The synthetic marker and its two deliberate omissions test the lookup and decision code. This verifies implementation and does not estimate the frequency of intentional marks.

[compare114.py](compare114.py) exports the whole window, including dates outside the lexical test. The three examples in the article had been seen, and three different properties were used to select their drawings. The candidate `ta` is our own post-observation hypothesis. The other five dates form a prediction within material already available, with no guarantee of a pristine holdout. A simple EVA sequence or groups separated by dots or commas is scorable. Editorial notes are stripped. One unclear character anywhere in a reading triggers abstention on that reading, even if a visible portion might suffice. For 1431 the surviving portion contains the candidate. The two clear negative examples survive both index conventions and all three times. They settle the proposed universal marker test. There was no second search for a better substring or a significance test after failure. The result concerns this interpretation of the three objects alone.
