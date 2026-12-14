"""Read-only cross-check of published counts with the standard library. No images needed."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from math import comb, exp, isclose, log
from statistics import mean, median

from sources89 import ROOT, rows


def table(path):
    return rows("resultats/" + path + ".csv")


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf8"))


def fingerprints():
    root = ROOT / "resultats"
    actual = {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest()
              for p in root.rglob("*") if p.is_file()}
    assert len(actual) == 75 and actual == read("REPLAY.json")["outputs"]
    manifest = {r["file"]: r for r in rows("sources.csv")}
    pages = table("02-inventaire/pages")
    assert len(manifest) == 106 and len(pages) == 96
    for row in pages:
        pub = manifest[row["file"]]
        assert (row["sha256"], row["url"]) == (pub["sha256"], pub["url"])
    regions = {r["url"] for r in rows("regions.csv")}
    examples = rows("exemples.csv")
    assert len(examples) == 20 and len(regions) == 18
    used = set()
    for row in examples:
        box = ",".join(row[k] for k in ("x", "y", "width", "height"))
        url = manifest[row["oid"] + ".jpg"]["url"]
        used.add(url.replace("/full/full/", "/" + box + "/full/"))
    assert used == regions
    for ed, name in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        source = ROOT.parents[1] / f"voynich_20261028/data/{name}.txt"
        lines = source.read_text(encoding="latin-1").splitlines()
        for r in examples:
            line = lines[int(r[ed + "_line"]) - 1]
            assert line.startswith("<" + r["locus"] + ",")
            assert r["selection"].replace(" · ", ".") in line
    print("75 output hashes, 106 manifest entries, 20 loci in both editions, 18 URLs")


def geometry():
    drawings = table("01-evaluation/drawings")
    assert len({r["drawing"] for r in drawings}) == len(drawings) == 78
    assert Counter(r["first"] for r in drawings) == {"bar": 39, "stem": 39}
    for r in drawings:
        for k in ("gap_visible", "bar_visible", "order_positive", "order_positive_reversed",
                  "equal_lift", "equal_order", "mono_correct_of_two"):
            assert r[k] == "1"
    pairs = table("02-inventaire/pairs")
    ids = [r[k] for r in pairs for k in ("left", "right")]
    assert len(pairs) == 163 and len(set(ids)) == 326
    sites = {r["id"]: r for r in table("02-inventaire/sites") if r["purpose"] == "pair"}
    pts = {r["id"]: r for r in table("06-mesures/points") if r["variant"] == "base"}
    ratios = {r["pair"]: r for r in table("07-contrastes/ratios") if r["variant"] == "base"}
    assert set(ids) == set(sites) == set(pts) and len(ratios) == 163
    agreements = Counter()
    for p in pairs:
        x, y = sites[p["left"]], sites[p["right"]]
        assert x["inserted"] == "1" and y["inserted"] == "0"
        r = ratios[p["pair"]]
        for k in ("page", "hand", "sheet", "type", "prefix", "first"):
            assert x[k] == y[k] == p[k]
        assert int(r["same_suffix"]) == (x["suffix"] == y["suffix"])
        assert int(r["both_it"]) == (x["it_same_position"] == y["it_same_position"] == "1")
        for z in (x, y):
            bar = pts[z["id"]]["bar"]
            if bar and (float(bar) >= .32) == bool(int(z["inserted"])):
                agreements[z["inserted"]] += 1
    assert agreements == {"1": 145, "0": 130}, agreements
    estimates = table("07-contrastes/estimates")
    for k, n, m in (("span", 139, 38), ("height", 119, 36)):
        grouped = defaultdict(list)
        for r in ratios.values():
            a, b = (pts[r[c]][k] for c in ("left", "right"))
            if not (a and b):
                assert not r[k]
                continue
            value = float(a) / float(b)
            assert abs(float(r[k]) - value) < .00001
            grouped[r["sheet"]].append(log(value))
        assert len(grouped) == m and sum(map(len, grouped.values())) == n
        estimate = exp(mean(mean(g) for g in grouped.values()))
        reported, = [r for r in estimates if (r["measure"], r["window"], r["subset"]) == (k, "base", "all")]
        assert abs(estimate - float(reported["ratio"])) < .000001
        print(f"{k}  {n} pairs on {m} sheets, ratio {estimate:.6f}")
    widths = [r for r in ratios.values() if r["span"]]
    assert sum(float(r["span"]) > 1 for r in widths) == 92
    restricted = [r for r in widths if r["same_suffix"] == r["both_it"] == "1"]
    assert len(restricted) == 10 and len({r["sheet"] for r in restricted}) == 9
    assert sum(float(r["span"]) > 1 for r in restricted) == 2
    print("Span increased in 92/139 pairs, 2/10 with both filters (post hoc)")
    footprint = [r for r in table("11-espace/width") if r["plan"] == "all"]
    assert len(footprint) == 85
    widths = defaultdict(lambda: [[], []])
    for r in footprint:
        # Retain the position and identity of the tall letter.
        trip, = [a for a in ("cth", "ckh", "tch", "kch") if a in r["eva"]]
        pre, post = r["eva"].split(trip)
        shape = "t" if "t" in trip else "k"
        assert int(r["inserted"]) == trip.startswith("c")
        key = (r["sheet"], r["page"], r["hand"], pre, shape, post)
        widths[key][int(r["inserted"])].append(int(r["width"]))
    assert len(widths) == 36 and all(a and b for a, b in widths.values())
    assert sum(median(b) < median(a) for a, b in widths.values()) == 27
    by_sheet = defaultdict(list)
    for key, (a, b) in widths.items():
        by_sheet[key[0]].append(log(median(b) / median(a)))
    assert len(by_sheet) == 25
    assert abs(exp(mean(map(mean, by_sheet.values()))) - 0.931501) < .000001


def distribution(records):
    # Recompute the conditional distribution with rational probabilities.
    groups = defaultdict(list)
    for r in records:
        groups[r["gid"]].append((int(r["t"]), int(r["crossed"])))
    mass = {0: Fraction(1)}
    for g in groups.values():
        n = len(g)
        t = sum(a for a, _ in g)
        c = sum(b for _, b in g)
        assert 0 < t < n and 0 < c < n
        nxt = defaultdict(Fraction)
        for i in range(max(0, t + c - n), min(t, c) + 1):
            p = Fraction(comb(c, i) * comb(n - c, t - i), comb(n, t))
            for k, v in mass.items():
                nxt[k + i] += p * v
        mass = nxt
    assert sum(mass.values()) == 1
    return mass


def policy():
    contrasts = table("17-politique/results")
    assert len(contrasts) == 16
    for result in contrasts:
        order = result["order"]
        key = "-".join(result[k] for k in ("edition", "order", "sample"))
        records = table("17-politique/" + key)
        assert len({r["word"] for r in records}) == len(records) == int(result["words"])
        for r in records:
            tall = "t" if r["t"] == "1" else "k"
            joint = tall.upper() if r["crossed"] == "1" else tall + "C" if order == "front" else "C" + tall
            assert r["units"] == r["pre"] + joint + r["post"]
        observed = sum(r["crossed"] == r["t"] == "1" for r in records)
        assert observed == int(result["observed"])
        prob = distribution(records)
        expected = sum(i * p for i, p in prob.items())
        def tail(x):
            return min(1, 2 * sum(v for k, v in prob.items() if k >= x),
                       2 * sum(v for k, v in prob.items() if k <= x))
        rejection = [k for k in prob if tail(k) <= Fraction(1, 80)]
        def power(odds):
            alt = {k: v * odds**k for k, v in prob.items()}
            return sum(alt[i] for i in rejection) / sum(alt.values())
        for field, value in (("expected", expected), ("p", tail(observed)), ("p4", min(1, 4 * tail(observed))),
                             ("size", power(1)), ("power_four", power(4)), ("power_quarter", power(Fraction(1, 4)))):
            assert isclose(float(result[field]), float(value), rel_tol=1e-12), (key, field)
        if order == "front" and result["sample"] == "all":
            for pos in table("23-limites/by_position"):
                if pos["edition"] != result["edition"]:
                    continue
                subset = [x for x in records if pos["position"] == "all" or
                          bool(x["pre"]) == (pos["position"] == "prefix")]
                for typ, code in (("t", "1"), ("k", "0")):
                    ss = [x for x in subset if x["t"] == code]
                    assert len(ss) == int(pos[typ + "_total"])
                    assert sum(int(x["crossed"]) for x in ss) == int(pos[typ + "_overlap"])
            print(f"{key}  observed {observed}, expected {float(expected):.4f}, adjusted p {result['p4']}")
    print("16 conditional distributions, both power directions and position totals checked")


def reading():
    tests = table("20-ordre/episodes")
    assert len(tests) == 576
    for s in table("20-ordre/scores"):
        group = [r for r in tests if r["control"] == s["condition"] and s["book"] in ("all", r["book"])]
        assert len(group) == int(s["n"])
        assert sum(x["choice"] == x["answer"] for x in group) == int(s["correct"])
        assert sum(x["choice"] == "0" for x in group) == int(s["abstained"])
        assert int(s["passed"]) == (int(s["correct"]) / len(group) >= float(s["threshold"]))
    history = table("22-arbitrage/alignment")
    decisions = {r["mark"]: r["decision"] for r in table("21-historique/decisions")}
    for s in table("22-arbitrage/scores"):
        c = Counter(x["status"] for x in history if x["mark"] == s["mark"])
        scored = sum(c.values()) - c["unaligned"]
        sufficient = scored >= 12 and 2 * scored >= sum(c.values()) and max(c["direct"], c["reverse"]) * 4 >= 3 * scored
        assert sufficient == (s["mark"] == "ꝰ") == (s["reading"] != "?")
        assert s["proposal"] == decisions[s["mark"]] and s["success"] == "0"
    star = table("23-limites/roundtrip")
    assert len(star) == 43 and len({s["location"] for s in star}) == 41
    for s in star:
        for key in ("I", "II"):
            units = s["table_" + key].split()
            assert "".join(units) == s["eva"] and len(units) == int(s["len_" + key])
    assert sum(s["table_I"] != s["table_II"] for s in star) == 4
    print("576 order trials, 1/4 assessable historical marks, 0 validated, 43 star strings, 4 split differences")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    fingerprints()
    geometry()
    policy()
    reading()
