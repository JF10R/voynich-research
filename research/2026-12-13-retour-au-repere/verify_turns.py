"""Independent signed-certificate checker, standard library. No solver code loaded.

Run in the study tree. The paths inside sens/ suffice for the numerical proof.
Use audit.py separately to verify their origin in the two IVTFF files.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
from math import gcd,prod
from functools import lru_cache
from time import monotonic
import argparse
import csv
import json


def value(seq,n,mask):
    # Forward composition instead of a weighted sum over suffixes.
    b=[0]*n
    for i in seq:
        if mask & (1<<i):
            b=[-v for v in b]
        b[i]+=1
    return b


def det_mod(a,p):
    """Return determinant mod p. Modular reduction on every row."""
    d=1
    u=[v[:] for v in a]
    for j in range(len(u)):
        k=next((k for k in range(j,len(u)) if u[k][j]%p),None)
        if k is None:
            return 0
        if k!=j:
            u[j],u[k]=u[k],u[j]
            d=-d
        d=d*u[j][j]%p
        b=u[j][j]
        tail=u[j][j+1:]
        inv=pow(b,-1,p)
        for k in range(j+1,len(u)):
            if u[k][j]:
                scale=(u[k][j]*inv)%p
                z=u[k]
                z[j+1:]=[(x-scale*y)%p for x,y in zip(z[j+1:],tail)]
    return d%p


def exact(a,v):
    # The expansion or Hadamard bound is at most the product of the row 1-norms.
    # Requiring the product of moduli to exceed bound+abs(v) proves exact equality.
    limit=abs(v)+prod(sum(map(abs,row)) for row in a)
    modulus=1
    for p in (2147483647,1000000007,1000000009,998244353,1000003):
        assert det_mod(a,p)==v%p
        modulus*=p
        if modulus>limit:
            return
    raise ValueError("Insufficient product of primes")


def check_file(doc,src,reverse):
    letters=doc["core"]
    d=len(letters)
    assert len(set(letters))==d
    ids=doc["order"]
    assert sorted(ids)==sorted(doc["paths"])
    paths=[[letters.index(x) for x in doc["paths"][i]] for i in ids]
    if reverse:
        paths=[w[::-1] for w in paths]
    active=set(letters)
    for step in doc["extend"]:
        assert [x for x in step["word"] if x not in active]==[step["add"]]
        active.add(step["add"])
    assert not doc["unresolved"]
    count=minors=0
    with src.open() as f:
        for row in csv.DictReader(f):
            i=int(row["mask"])
            assert i==count
            assert row["status"]=="stationary" and int(row["three_states"])==0
            count+=1
            coeff={}
            g=0
            for clause in row["proof"].split():
                v,h=clause.split(":")
                indices=list(bytes.fromhex(h))
                assert len(indices)==d+1 and len(set(indices))==d+1
                for j in indices:
                    if j not in coeff:
                        coeff[j]=value(paths[j],d,i)
                b=coeff[indices[0]]
                a=[[x-y for x,y in zip(coeff[j],b)] for j in indices[1:]]
                exact(a,int(v))
                g=gcd(g,int(v))
                minors+=1
            assert g==1
        assert count==1<<d
    return dict(masks=count,minors=minors,base=d,forced=len(active))


def verify(folder):
    if not __debug__:
        raise RuntimeError("Assertions required")
    for p in (2147483647,1000000007,1000000009,998244353,1000003):
        assert all(p%i for i in range(2,int(p**.5)+1))
    summary={}
    for group in "AB":
        doc=json.loads((folder/(group+".json")).read_text())
        assert doc["group"]==group
        for orientation in ("forward","reversed"):
            key=group+"-"+orientation
            stats=check_file(doc,folder/(key+".csv"),orientation=="reversed")
            print(key,stats,flush=True)
            summary[key]=stats
    return summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path,nargs="?",default=Path(__file__).parent/"sens")
    verify(p.parse_args().folder)
