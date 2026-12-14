"""Estimate local x-height and baseline from other low bodies, without using the target's lower marks."""
import csv
import sys
import zipfile
from io import TextIOWrapper, BytesIO
from collections import defaultdict
from itertools import combinations

import numpy as np
from data89 import SOURCES, checked, register, create, dump, read, table, HOME
from sample import PAT

DATA = HOME / "resultats/02-inventaire"


def low_bodies(sites):
    out = defaultdict(list)
    needed = {r["id"].rsplit(".w", 1)[0] for r in sites}
    reg = register()[1]
    with zipfile.ZipFile(BytesIO(checked(SOURCES/"allen-glyph-map.zip"))) as z:
        for r in csv.DictReader(TextIOWrapper(z.open("glyph-map/letters.tsv")), delimiter="\t"):
            line = r["word_id"].rsplit(".w", 1)[0]
            if line not in needed or r["eva"] not in "oeaich" or len(r["eva"]) != 1:
                continue
            idx = int(r["letter"]) - 1
            if any(m.start() <= idx < m.end() for m in PAT.finditer(reg[r["word_id"]]["eva"])):
                continue
            a, b, c, d = map(int, (r["x0"],r["y0"],r["x1"],r["y1"]))
            if 10 <= d-b <= 45 and 5 <= c-a <= 63:
                out[line].append(((a+c-1)/2, d-1, d-b, r["image"], r["word_id"], idx+1))
    return out


def anchor(site, refs):
    x = (int(site["gx0"]) + int(site["gx1"]) - 1) / 2
    top = int(site["gy0"])
    key = site["id"].rsplit(".w",1)[0]
    neighbours = sorted(((a-x,b,h,w,i) for a,b,h,p,w,i in refs[key] if p==site["image"]
                         and abs(a-x)<650), key=lambda q:abs(q[0]))[:14]
    label = dict(id=site["id"], cx=x, top=top)
    if len(neighbours)<3:
        return dict(**label,n=len(neighbours),height="",slope="",base="",err="",extrap="",used="")
    # Use median pairwise slopes for the baseline. Give each retained body equal weight.
    def fit(obs):
        s = [(b-d)/(a-c) for (a,b,*_), (c,d,*_) in combinations(obs,2) if abs(a-c)>=60]
        slope = float(np.clip(np.median(s),-.18,.18)) if s else 0.
        base = float(np.median([b-a*slope for a,b,*_ in obs]))
        return slope, base
    slope,base = fit(neighbours)
    good = [q for q in neighbours if abs(q[1]-base-slope*q[0])<=15]
    if len(good)>=3:
        neighbours = good
        slope,base = fit(neighbours)
    h = float(np.median([q[2] for q in neighbours]))
    err = float(np.median([abs(b-a*slope-base) for a,b,*_ in neighbours]))
    extra = max(min(a for a,*_ in neighbours),-max(a for a,*_ in neighbours),0)
    return dict(**label,n=len(neighbours),height=h,slope=round(slope,7),base=round(base,3),
                err=round(err,3),extrap=extra,used=" ".join(f"{q[3]}:{q[4]}" for q in neighbours))


def main(out):
    sites = read(DATA/"sites.csv")
    refs = low_bodies(sites)
    anchors = [anchor(s, refs) for s in sites]
    table(out/"anchors.csv",anchors)
    summary = {}
    for tag in ("pilot","pair","rephoto"):
        rs = [a for s,a in zip(sites,anchors) if tag in s["purpose"]]
        summary[tag] = dict(total=len(rs), too_few=sum(r["n"]<3 for r in rs))
    dump(out/"counts.json",summary)
    print(summary)


if __name__ == "__main__":
    main(create(sys.argv[1]))
