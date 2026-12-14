"""Audit of anonymous landmark votes. Exploratory diagnostics, no changes to primary measurements."""
from collections import Counter
import math
import sys

import numpy as np
from data89 import HOME, create, dump, read, table
from frame import OUT
from evaluate89 import inference


def main(out):
    votes={j:(HOME/"votes"/(j+".txt")).read_text().split() for j in "JM"}
    assert all(len(r)==100 and all(len(s)==2 and set(s)<=set("01?") for s in r) for r in votes.values())
    keys=read(OUT/"08-relecture/key.csv")
    points={r["id"]:r for r in read(OUT/"06-mesures/points.csv") if r["variant"]=="base"}
    records=[]
    for k,a,b in zip(keys,*votes.values(),strict=True):
        z=points[k["id"]]
        planted="span" if k["xoff"]!="0" else ("height" if k["yoff"]!="0" else "")
        records.append(dict(**k,pair=z["pair"],J=a,M=b,planted=planted,has_height=int(z["height"]!="")))
    table(out/"review.csv",records)
    flags={m:set()for m in ("span","height")}
    counts=[]
    for t in ("planted","random","challenge"):
        for j,m in enumerate(flags):
            cases=[r for r in records if r["kind"]==t and
                   (r["planted"]==m if t=="planted" else m=="span" or r["has_height"])]
            stat=Counter("".join(r[v][j] for v in "JM")for r in cases)
            counts.append(dict(kind=t,axis=m,total=len(cases),outcomes=dict(stat)))
            if t!="planted":
                flags[m].update(r["pair"]for r in cases if any(r[v][j]!="1" for v in "JM"))
    print(counts)
    raw=[r for r in read(OUT/"07-contrastes/ratios.csv") if r["variant"]=="base"]
    extremes={r["pair"]for r in records if r["kind"]=="challenge"}
    stats={}
    for m,ids in flags.items():
        used=[(r["sheet"],math.log(float(r[m])))for r in raw if r[m]]
        stats[m]=dict(flagged=sorted(ids),unweighted=round(math.exp(np.mean([x[1]for x in used])),5),
                      direct_larger=sum(x[1]>0 for x in used), n_available=len(used))
        for p,excluded in (("flagged_only_removed",ids),("ten_extreme_width_pairs_removed",extremes)):
            rows=[(r["sheet"],math.log(float(r[m])))for r in raw if r[m] and r["pair"]not in excluded]
            stats[m][p]=inference(rows,89491)
        if m=="span":
            # Worst-case directional counts for all missing pairs. No assumption about their size.
            stats[m]["lower_larger_of_163"]=sum(x[1]>0 for x in used)
            stats[m]["upper_larger_of_163"]=sum(x[1]>0 for x in used)+len(raw)-len(used)
    dump(out/"summary.json",dict(inspection=counts,sensitivity=stats))
    print([(m,v["flagged"],v["flagged_only_removed"]["ratio"],v["ten_extreme_width_pairs_removed"]["ratio"])for m,v in stats.items()])


if __name__=="__main__":
    main(create(sys.argv[1]))
