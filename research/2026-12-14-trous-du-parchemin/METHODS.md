# 94 · Distinguishing the photographed substrate from the writing surface

[Input list](resultats/02-observe/sources.csv) and [Yale comparison](aperture94.py). The centres (684, 2048) and (2118, 2083) and the expected underleaves were known in advance. Compute high-pass luminance at fixed disk pixels, normalized correlation under translations of up to 175 px in either direction, then an extended search of the expected source. Require the expected page first, correlation ≥0.80, lead ≥0.10 over a well-separated alternative, agreement to four pixels under two variants and the full-face check. Local competing peaks and the best remote peak on the same full page have different search domains. The controls transform real ink patches, vary noise and JPEG coding, then remove the correct source.

[Second acquisition](second94.py) fits an affine transform by keypoints outside the aperture and compares an inner disk with a surrounding annulus and same-face controls. [Tiles](resultats/03-voyager/tiles.csv) and [registration](resultats/03-voyager/locations.csv) are separate evidence. The manuscript was already familiar. Visual inspection of tears on f89 and f99 was descriptive only.

See the [offline reproduction guide](../2026-12-14-alphabet-de-ligne/REPRODUCTION.md) for input layout, versions and commands.
