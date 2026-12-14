# Study 113 · Checking the lunar reading of five zodiac figures

The [source](https://end.rito.one/solved/sky.html), the ordered figures, the ten reported dates and angles and the proposed pair were available ahead of time. This is a retrospective audit. The [protocol](PROTOCOLE.md), [numerical choices](CALCUL.md) and [calibration decision](TEMOINS.md) preceded the corresponding tests. [The lexical comparison](CONTRECHAMP.md) was added afterwards. Some photographic assignments are uncertain. The two extra readers of the details were AI agents, unaware of the desired answers, with unmasked images. This is no substitute for a physical examination or an external transcription.

## Replay

Tested with Python 3.14.6 and NumPy 2.4.6. Place the first four files listed in [sources.tsv](sources.tsv) in a separate directory pointed to by `ASTRO`. For the first file use the unmodified pure Python wheel from the linked PyPI release, with the exact filename in the table, without unpacking it. The scripts verify the digest before importing it. The other three files are the unmodified HTML tables and the JSON inventory. Keep adjacent studies 105 and 110 in place. Their input tables are verified by SHA-256. No network access is needed during the run.

```sh
export ASTRO=/path/to/external-data
for s in ephemeris bench113 test113 audit113
do
    python3 -B "$s.py" || exit 1
done
```

[claims.csv](claims.csv) records the ten numerical claims. [horizons.csv](horizons.csv) preserves the 24 numerical reference pairs from the two JPL Horizons observer tables requested in the last two lines of [sources.tsv](sources.tsv). Dynamic response headers change, so those entries have no body hash. To check the extract, match the UTC-like UT Julian dates between the `$$SOE` and `$$EOE` delimiters and read the observer ecliptic longitude of date in degrees for each target (10 Sun, 301 Moon, 500@399 geocentre, quantity 31). See the [Horizons instructions](https://ssd.jpl.nasa.gov/horizons/manual.html). Only the reference extract is read in replay. [details.tsv](details.tsv) identifies the images viewed separately, which are not redistributed. Source attribution for phase tables follows the [AstroPixels catalogue](https://astropixels.com/ephemeris/phasescat/phases1401.html).

## What is recovered

- [ephemeris.py](ephemeris.py) uses civil Julian dates in UT throughout and checks 9,895 principal phases and 24 reference pairs. Reported digits distinguish program outputs. They do not imply this precision in historical observing times.
- [bench113.py](bench113.py) computes a 200 × 5 × 30 grid of solar longitude crossing times and lunar phases in the five signs used for calibration. For each eligible year the external phase dates define the true ranks. The solar mapping is shared and separately tested against JPL. Only the visible ranks are used to minimize the maximum circular error over the 200 candidate years. The year column `all5` in the case file indicates success when all five ranks are revealed. In particular, the high accuracy of hidden ranks does not transfer to exact recovery of the year. Zodiac lengths here are fixed in angle, not in elapsed time.
- [test113.py](test113.py) matches each inventory entry to the three transcriptions, checks the slot edges and midpoints, and scans all ordered choices. Year bit masks for a slot contain a one if it matches the corresponding phase in the year, or in both years when a recurrence is requested. The threshold is always below 90°, so the same slot cannot simultaneously be new and full. Union within each role followed by intersection across roles implements choice among the five slots. The two Cancer slots belong to separate rings. The two-year comparison holds the selected roles fixed for both years. Displacements move just one ordinal by one place at a time. No reader, scribe or origin has been inferred.
- [audit113.py](audit113.py) rereads stored phases as integer ten-millionths of a degree, makes separate Boolean tables for each ordered pair of roles and ORs them by broadcasting over the remaining coordinates. It checks all ten counts of both years and placements without the year masks or the phase library. The two programs share the input grid. No simulated error bars are needed for these finite counts. The assumed exchangeability of positions within the specified rings remains a modelling choice.

The main claims in [the report](RAPPORT.md) depend on the literal published order. The angle of an inscription around a painted circle, its ordinal in the transcription, and its putative calendar degree are different quantities. The analysis does not constrain a scheme that selects only an unspecified subset of the entries or assigns a different unannounced phase to every event.
