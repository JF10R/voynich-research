"""Pinned inputs, packet geometry and two precise readout channels. No key search here."""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise, product
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
PRIOR = BASE.parent / "2026-12-12-initiales-masquees"
REFERENCE = Path(os.getenv("VOYNICH_REFS", ROOT.parent / "sources-voynich-2026-12-12"))
MORE = Path(os.getenv("VOYNICH_MORE", ROOT.parent / "sources-unites-2026-12-12"))
FRESH = Path(os.getenv("VOYNICH_NEW", ROOT.parent / "sources-voynich-2026-12-13"))
sys.path.insert(0, str(PRIOR / "src"))

from boundary import clean
from corpus import read_ivt, read_pin, printable, to_units, Line, digest
from clear import normaliser, LETTRES, books
from holdout import edition, VPL
from recipes import recipes, flatten
from simulate import sim_data, generator_module

SPLIT = PRIOR / "resultats/01-inventaire/split.json"
MANIFEST = PRIOR / "resultats/31-bibliotheque/sources.csv"
PLANS = ("ZL-A", "ZL-B", "IT-A", "IT-B")
PAIRS = ("kt", "ds", "CS")
BITS = {x: (k, b) for k, pair in enumerate(PAIRS) for b, x in enumerate(pair)}
VOWELS = frozenset("aeiou")
V_RULES = tuple(product(range(4), "LR", range(5)))
PIN = {
    SPLIT: "95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12",
    MANIFEST: "5d2276b066b4361170a3e54aeaa7281d8cf87855d6d53ace19371d67098fccd8",
    PRIOR / "src/corpus.py": "8fa29f2d4c022b0937a698dfa29c65c58ebbd65f37de77599d957f0e60d13988",
    PRIOR / "src/key_search.cpp": "597b7ad1dcc8fc894e3bf42e3fe2378bff3fc8ff80bf234e57d9ab3827ced078",
    FRESH / "pg71218.txt": "1ddfc7c4a1eca519fefa3ce3c7dfb699121dfe425ee78006e47f32ae3883db7a",
    FRESH / "pg61541.txt": "4fb4fb31d6538fec1db33b1e9b3af3e2ef5d1cbc3a296d3a78402ebf26f7ff0a",
    MORE / "latin-library.zip": "bb2005dab0381196a44609e2ac70e323d9c2e89ec84614f8be7ea5323c37a32c",
}
LAT = {
    "albertanus": ("albertanus/albertanus.liberconsol.txt",
                   "f522132ff5c74275cb9d40ebd6068e2aaa8f6e9aa216501111a0cb68d237e3da"),
    "petrarca": ("petrarchmedicus.txt",
                 "0228b4306e1bb5334bcc39b5f0ddc47220e60011e23f5076d7fc0e8bc84db6f7"),
}
AUTHORS = {"latin": ("albertanus", "petrarca"), "italien": ("dante", "graf")}


def check_pin(path):
    data = path.read_bytes()
    if digest(data) != PIN[path]:
        raise ValueError(f"Unexpected digest of {path.name}")
    return data


def mark(obj):
    return sha256(json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def save(path, obj):
    with Path(path).open("x", encoding="utf8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False)
        f.write("\n")


def rows(path, data):
    data = list(data)
    with Path(path).open("x", encoding="utf8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(data)


def read_csv(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def results(path):
    out = Path(path)
    out.mkdir(exist_ok=False, parents=True)
    return out


def control_texts():
    out = {}
    with zipfile.ZipFile(MORE / "latin-library.zip") as z:
        for name, (suffix, h) in LAT.items():
            p, = [i for i in z.namelist() if i.endswith("/" + suffix)]
            data = z.read(p)
            assert digest(data) == h
            out[name] = normaliser(data.decode("utf-8-sig"))
    d = check_pin(FRESH / "pg71218.txt").decode("utf-8-sig").splitlines()
    g = check_pin(FRESH / "pg61541.txt").decode("utf-8-sig").splitlines()
    assert d[554].startswith("In quella parte") and "benedictus" in d[2659]
    assert g[284] == "CAPITOLO I." and g[9446] == "INDICE"
    out["dante"] = normaliser(re.sub(r"\[[^\]]*\]", "", "\n".join(d[554:2660])))
    out["graf"] = normaliser("\n".join(g[284:9446]))
    return out


def reference_texts():
    original = books(REFERENCE)
    original.update({k + ":medieval": flatten(v) for k, v in recipes(REFERENCE).items()})
    all_text = {("original", k): "".join(v) for k, v in original.items()}
    for tag in VPL:
        for k, t, *_ in edition(REFERENCE, tag):
            all_text[tag, k] = t
    required = {(r["source"], r["book"]): r["normalized_sha256"] for r in read_csv(MANIFEST)}
    assert len(all_text) == 190
    assert {k: digest(v.encode()) for k, v in all_text.items()} == required
    return all_text


def plans(tr="ZL", policy="strict"):
    check_pin(PRIOR / "src/corpus.py")
    raw, _ = read_ivt(tr, REFERENCE, policy)
    p = json.loads(check_pin(SPLIT))
    assert set(p["fit"]).isdisjoint(p["test"])
    assert all(l.sheet in p["fit"] + p["test"] for l in raw)
    assert all(p["folio_to_sheet"][l.folio] == l.sheet for l in raw)
    return tuple([l for l in raw if l.sheet in p[part]] for part in ("fit", "test"))


def select(group, split):
    return tuple([l for l in phase if l.group == group] for phase in split)


def imitation(split, seed):
    return sim_data(*split, seed, generator_module())[:2]


def timm():
    data = read_pin(ROOT / "voynich_phase6/data/timm_generated_text.txt").decode()
    src = [row.split() for row in data.splitlines() if row.strip() and not row.startswith("#")]
    out = ([], [])
    for i, row in enumerate(src):
        p = "t" + str(i // 29)
        out[int(i // 29 % 3 == 0)].append(Line(p + "." + str(i + 1), p, p, "X", "?", "?",
            "L", i % 29 == 0, tuple(to_units(w, "ZL") for w in row)))
    return out


def joint(ws):
    return tuple(a[-1] + "|" + b[0] for a, b in pairwise(ws))


def jrows(lines):
    return [(l.loc, l.hand, l.words) for l in lines if clean(l) and len(l.words) >= 2]


def bits(ws):
    return tuple(x for w in ws for x in w if x in BITS)


def vrows(lines, combined):
    out = []
    before = None
    for l in lines:
        if not clean(l):
            before = None
            continue
        place = int(l.loc.split(".")[-1])
        continuation = combined and before == (l.page, l.hand, place - 1)
        if not continuation:
            out.append(([l.loc], l.hand, list(l.words)))
        else:
            out[-1][0].append(l.loc)
            out[-1][2].extend(l.words)
        before = (l.page, l.hand, place)
    return [("+".join(v), h, tuple(ws)) for v, h, ws in out]


def bit(sign, pol):
    k, b = BITS[sign]
    return b ^ ((pol >> k) & 1)


def vcode(seq, rule):
    pol, side, shift = rule
    v = (seq if side == "L" else seq[::-1])[shift:]
    return tuple(sum(bit(v[i+j], pol) << (4-j) for j in range(5))
                 for i in range(0, len(v)-4, 5))


def rule_id(rule):
    return "".join(map(str, rule))


def packets(lines, mode):
    if mode == "J":
        return jrows(lines)
    assert mode in ("V", "R")
    return vrows(lines, mode == "R")


def symbols(data, rule=None):
    if rule is None:
        return [joint(q) for _, _, q in data]
    return [vcode(bits(q), rule) for _, _, q in data]


def statistics(seq):
    count = Counter(x for q in seq for x in q)
    return dict(n=count.total(), types=len(count), singletons=sum(x == 1 for x in count.values()),
                transitions=sum(max(0, len(q)-1) for q in seq), packets=sum(bool(q) for q in seq),
                fifths=sum(max(0, len(q)-4) for q in seq),
                top=max(count.values(), default=0), stream_sha256=mark(seq))


def lengths(data, rule=None):
    if rule is None:
        return [len(q)-1 for _, _, q in data]
    return [max(0, (len(bits(q))-rule[2])//5) for _, _, q in data]


def eligible(data):
    for rule in [None] if data[0] == "J" else [V_RULES[4], V_RULES[0]]:
        if any(sum(max(0, n-4) for n in lengths(part, rule)) < floor
               for part, floor in zip(data[1], (250, 200), strict=True)):
            return False
    return True


def counts_v(rows):
    c = Counter(x for row in rows for x in row)
    return [c[i] for i in range(32)]


def errors(hist, capacity=22):
    assert len(hist) == 32 and 0 <= capacity <= 32
    return sum(sorted(hist)[:32-capacity])


def recover_rule(data):
    return min(V_RULES, key=lambda rule: errors(counts_v(symbols(data, rule))))


def take(text, pattern):
    at = 0
    result = []
    for n in pattern:
        assert n >= 0 and at+n <= len(text)
        result.append(text[at:at+n])
        at += n
    return result


def verify_groups(ws):
    # Require that expansion and parsing under the locked compound convention round-trip.
    return tuple(to_units(printable(w, "ZL"), "ZL") for w in ws) == tuple(ws)
