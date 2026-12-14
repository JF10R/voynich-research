"""Post hoc audit. Allow unrestricted choice over all pre-existing four-item windows.
Enumerate the group action rather than pretending that 124928 scores are independent."""
from collections import Counter
from itertools import permutations
import argparse
import csv
from fractions import Fraction
import json
from math import lcm
from pathlib import Path
import numpy as np
from controls90 import save
from match90 import PLANTS, galleries, read
from predict90 import blocks, randomizations, require_all


def exact_maps(rows):
    _, desc = randomizations(rows, 1)
    sheets = blocks(rows)
    maps = np.arange(len(rows), dtype=np.int16)[None, :]
    for d in desc:
        batch = [sheets[k] for k in d["sheets"].split()]
        options = list(permutations(batch))
        expanded = np.repeat(maps, len(options), axis=0)
        expanded[:, np.ravel(batch)] = np.tile(np.reshape(options, (len(options), -1)), (len(maps), 1))
        maps = expanded
    assert np.all(maps[0] == np.arange(len(rows)))
    assert np.all(np.sort(maps, axis=1) == maps[0])
    return maps


def solve(cache, report, out):
    rr, query1 = read("yale", cache, ["search"])
    vv, query2 = read("yale", cache, ["held"])
    visible = galleries(query1, PLANTS, cache, "cls")
    held = galleries(query2, PLANTS, cache, "cls")
    require_all(visible)
    require_all(held)
    mapping = exact_maps(rr)
    assert len(mapping)==248832
    checks = {}
    with (report/"observed.csv").open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            a,b = int(row["a"]),int(row["b"])
            assert rr[a]["label"]==row["r1"] and rr[b]["label"]==row["r2"]
            assert vv[a]["label"]==row["v1"] and vv[b]["label"]==row["v2"]
            z = [int(row[x]) for x in ("rank1","rank2","rank3","rank4")]
            tag,i = row["book"],int(row["start"])
            r,s = visible[tag].ranks,held[tag].ranks
            assert z==[r[a,i],s[a,i+1],r[b,i+2],s[b,i+3]]
            checks.setdefault((a,b),[]).append(row["order"])
    assert len(checks)==64
    base = lcm(*(len(g.rows) for g in visible.values()))
    assert base < 2**62
    small = np.full(len(mapping), base, dtype=np.int64)
    total = np.zeros(len(mapping), dtype=np.int32)
    original, audit = [], []
    for (a,b),orders in checks.items():
        # Only a few alternative pairs are feasible per quire. Use a small lookup table.
        idx = mapping[:,a].astype(np.int32)*len(rr)+mapping[:,b]
        pairs = np.unique(idx)
        minima = np.full(len(rr)**2, base, dtype=np.int64)
        counts = np.zeros(len(rr)**2, dtype=np.int32)
        nvis = 0
        for name, g in visible.items():
            assert g.rows==held[name].rows and np.array_equal(g.starts, held[name].starts)
            n = len(g.rows)
            st = g.starts
            ra, rb = g.ranks[a,st],g.ranks[b,st+2]
            initial = np.maximum(ra,rb)
            nvis += int(np.sum(10*initial<=n))
            h = held[name].ranks
            for key in pairs:
                u,v = divmod(key, len(rr))
                rx,ry = h[u,st+1], h[v,st+3]
                worst = np.maximum(initial, np.maximum(rx,ry))
                minima[key] = min(minima[key], int(worst.min())*(base//n))
                hits = np.flatnonzero(10*worst<=n)
                counts[key] += len(hits)
                if key==idx[0]:
                    for k in hits:
                        labels = [r["item"] for r in g.rows[st[k]:st[k]+4]]
                        original.append(dict(order=" ".join(orders),one=rr[a]["item"],
                           two=vv[a]["item"],three=rr[b]["item"],four=vv[b]["item"],
                           leaves=rr[a]["label"]+" "+rr[b]["label"],book=name,candidates=" ".join(labels),
                           rank1=ra[k],rank2=rx[k],rank3=rb[k],rank4=ry[k],size=n,
                           worst=str(Fraction(int(worst[k]),n))))
        total += counts[idx]
        small = np.minimum(small, minima[idx])
        audit.append(dict(first=rr[a]["label"],third=rr[b]["label"],order=" ".join(orders),
                          visible=nvis,all_four=counts[idx[0]],best=str(Fraction(int(minima[idx[0]]),base)),
                          distinct_replacements=len(pairs)))
    assert total[0]==len(original)
    out.mkdir(exist_ok=True, parents=True)
    if original:
        original.sort(key=lambda r: Fraction(r["worst"]))
        save(out/"hits.csv", [dict(id=f"S{i+1:02}",**r) for i,r in enumerate(original)])
    save(out/"overview.csv", audit)
    hist = {int(k):int(v) for k,v in sorted(Counter(total).items())}
    res = dict(scope="retrospective",windows=sum(len(g.starts) for g in visible.values()),
               pairs=len(checks),group_size=len(mapping),visible=sum(x["visible"] for x in audit),
               both=int(total[0]),mean=float(total.mean()),at_least=int((total>=total[0]).sum()),
               tail=float((total>=total[0]).mean()),hist=hist,
               minimum=str(Fraction(int(small[0]),base)),as_good=int((small<=small[0]).sum()),
               tail_minimum=float((small<=small[0]).mean()))
    with (out/"test.json").open("x",encoding="utf8") as f:
        json.dump(res, f, indent=2)
        f.write("\n")
    print(res)


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    for arg in ("cache","report","out"):
        p.add_argument(arg,type=Path)
    args=p.parse_args()
    solve(args.cache,args.report,args.out)
