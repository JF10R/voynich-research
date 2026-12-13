"""Check certificates over integers independently of the elimination and folding engines."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from math import gcd
from pathlib import Path
from itertools import product
import json


def exact(rows):
    """Determinant by conventional elimination with true rationals."""
    n=len(rows)
    a=[[Fraction(x) for x in row] for row in rows]
    det=Fraction(1)
    for col in range(n):
        target=next((j for j in range(col,n) if a[j][col]),None)
        if target is None:
            return 0
        if target!=col:
            a[target],a[col]=a[col],a[target]
            det=-det
        pivot=a[col][col]
        det*=pivot
        for j in range(col+1,n):
            if not a[j][col]:
                continue
            z=a[j][col]/pivot
            for k in range(col,n):
                a[j][k]-=z*a[col][k]
    assert det.denominator==1
    return int(det)


def verify_minors(proof,letters,paths):
    assert set(letters)==set("".join(paths.values())) and len(letters)==len(set(letters))
    h=0
    for minor in proof["minors"]:
        u=[paths[name] for name in minor["ids"]]
        assert len(u)==len(letters)+1
        a=[[w.count(c)-u[0].count(c) for c in letters] for w in u[1:]]
        d=exact(a)
        assert d!=0 and d==minor["det"]
        h=gcd(h,d)
    if proof["status"]=="stationary":
        assert h==1
    elif proof["status"]=="movement":
        p=proof["p"]
        w=dict(zip(letters,proof["step"],strict=True))
        assert p>=2 and any(0<x<p for x in w.values())
        assert len({sum(w[c] for c in row)%p for row in paths.values()})==1
    else:
        assert proof["status"]=="unresolved" and h!=1
    return h


def verify_graph(paths,graph):
    """A complete scan of the partial injective transition functions checks existence."""
    tbl={}
    back={}
    for i,s,j in graph["edges"]:
        assert 0<=i<graph["states"] and 0<=j<graph["states"]
        assert tbl.setdefault((i,s),j)==j and back.setdefault((j,s),i)==i
    seen=set()
    visited={0}
    for row in paths:
        state=0
        for char in row:
            nxt=tbl[state,char]
            seen.add((state,char,nxt))
            visited.add(nxt)
            state=nxt
        assert state==graph["end"]
    assert graph.get("start",0)==0
    assert len(visited)==graph["states"] and len(seen)==len(graph["edges"])
    return len(visited)
