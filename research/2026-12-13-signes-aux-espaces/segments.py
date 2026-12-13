"""Consecutive J packets in both physical partitions. No source search here."""
from __future__ import annotations

from itertools import pairwise
from channels import joint, clean, packets, plans, select, PLANS


def valid(l):
    return clean(l) and len(l.words)>=2


def by_run(split, parallel=None):
    for kind,lst in zip(("fit","test"),split,strict=True):
        current=[]
        prev=None
        for l in lst:
            idx=int(l.loc.split(".")[-1])
            aligned=True
            if parallel is not None:
                other=parallel.get((kind,l.loc))
                aligned=(other is not None and other.hand==l.hand and valid(other) and valid(l)
                         and joint(l.words)==joint(other.words))
            if not valid(l) or not aligned or prev!=(l.page,l.hand,idx-1):
                if current:
                    yield kind,current
                current=[]
                prev=None
            if valid(l) and aligned:
                current.append(l)
                prev=(l.page,l.hand,idx)
        if current:
            yield kind,current


def segments():
    split={t:plans(t) for t in ("ZL","IT")}
    series={}
    stats=[]
    for p in (*PLANS,"joint-A","joint-B"):
        tr,g=p.split("-")
        src=select(g,split[tr if tr!="joint" else "ZL"])
        both=None
        if tr=="joint":
            its=select(g,split["IT"])
            both={(kind,l.loc):l for kind,part in zip(("fit","test"),its) for l in part}
            followers={(a.loc,b.loc) for part in its for a,b in pairwise(part)}
        runs=list(by_run(src,both))
        lengths=[sum(len(l.words)-1 for l in run) for kind,run in runs]
        longest=max(lengths)
        for n,(kind,run) in zip(lengths,runs,strict=True):
            assert len({(l.hand,l.sheet,l.page,l.group) for l in run})==1
            if tr=="joint":
                assert all((a.loc,b.loc) in followers for a,b in pairwise(run))
            stats.append(dict(plan=p,phase=kind,hand=run[0].hand,sheet=run[0].sheet,
                              first=run[0].loc,last=run[-1].loc,lines=len(run),n=n,
                              kept=int(n==longest)))
            if n==longest:
                series[p+"_"+run[0].loc]=packets(run,"J")
    return series,stats
