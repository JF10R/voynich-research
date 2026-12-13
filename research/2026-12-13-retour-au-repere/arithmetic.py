"""Differences of path counts, exact minors and finite-field recovery. Standard library only."""
from __future__ import annotations

from collections import Counter
from functools import reduce
from itertools import chain
from math import gcd
from random import Random


def counts(words,alphabet):
    out=[]
    for s in words:
        c=Counter(s)
        out.append([c[x] for x in alphabet])
    return out


def differences(vectors):
    base=vectors[0]
    return [[x-y for x,y in zip(v,base)] for v in vectors[1:]]


def basis(a,p,reduced=False,complete=False):
    """Echelon over a small prime. Each pivot retains its input index, never a key value."""
    d=len(a[0])
    pivots={}
    picked=[]
    for i,row in enumerate(a):
        w=[x%p for x in row]
        for k in range(d):
            if not w[k]:
                continue
            if k not in pivots:
                inv=pow(w[k],-1,p)
                pivots[k]=[x*inv%p for x in w]
                picked.append(i)
                break
            c=w[k]
            b=pivots[k]
            for j in range(k,d):
                w[j]=(w[j]-c*b[j])%p
        if len(pivots)==d:
            break
    if not reduced:
        return picked
    kernel=[]
    for f in range(d):
        if f in pivots:
            continue
        v=[0]*d
        v[f]=1
        for k in sorted(pivots,reverse=True):
            v[k]=(-sum(x*y for x,y in zip(pivots[k],v)))%p
        kernel.append(normalize(v,p))
    return kernel


def normalize(v,p):
    inv=pow(next(x for x in v if x%p),-1,p)
    return [int(x*inv%p) for x in v]


def solve(words,alphabet,primes=(2,3,5)):
    a=differences(counts(words,alphabet))
    assert a
    candidates={}
    for p in primes:
        ker=basis(a,p,True)
        candidates[p]=ker
        for v in ker:
            assert all(sum(x*y for x,y in zip(row,v))%p==0 for row in a)
    if sum(map(len,candidates.values()))!=1:
        return candidates,None
    p=next(p for p in primes if candidates[p])
    step=dict(zip(alphabet,candidates[p][0],strict=True))
    end=sum(step[c] for c in words[0])%p
    return candidates,(p,step,end)


def determinant(m):
    """Exact fraction-free elimination."""
    n=len(m)
    assert all(len(r)==n for r in m)
    a=[row[:] for row in m]
    sign=1
    denom=1
    for k in range(n-1):
        if not a[k][k]:
            h=next((j for j in range(k+1,n) if a[j][k]),None)
            if h is None:
                return 0
            a[k],a[h]=a[h],a[k]
            sign=-sign
        b=a[k]
        for i in range(k+1,n):
            t=a[i]
            for j in range(k+1,n):
                t[j],r=divmod(b[k]*t[j]-b[j]*t[k],denom)
                assert not r
            t[k]=0
        denom=b[k]
    return 1 if not n else sign*a[-1][-1]


def prime_choices(g):
    for p in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97):
        if not g or g%p==0:
            return p
    return 1000003


def certify(names,values,alphabet,seed=11031):
    """When gcd of a few full minors is one, no movement is possible in any abelian group.

    Never use an unsuccessful search for minors as evidence for a moving pointer.
    A positive case needs a separate explicit movement on every observed path.
    """
    d=len(alphabet)
    assert d>0 and len(values)==len(names) and len(names)>0 and len(set(names))==len(names)
    rng=Random(seed)
    trials=[]
    order=list(range(len(names)))
    g=0
    for trial in range(20):
        if trial:
            rng.shuffle(order)
        v=values[order[0]]
        p=prime_choices(g)
        if trial==1 and p==2:
            p=1000003
        if p==1000003 and trial>1:
            p=1000033 if trial%2==0 else p
        # Stop computing differences as soon as a full basis is found.
        if len(values)<2:
            break
        a=([a-b for a,b in zip(values[i],v)] for i in order[1:])
        pick=online_basis(a,d,p)
        if len(pick)<d:
            if p<1000:
                diff=differences(values)
                ker=basis(diff,p,True)
                assert ker
                for h in ker:
                    assert all(sum(a*b for a,b in zip(row,h))%p==0 for row in diff)
                return dict(status="movement",p=p,dimension=len(ker),step=ker[0],minors=trials)
            continue
        locs=[order[0]]+[order[i+1] for i in pick]
        det=determinant(differences([values[i] for i in locs]))
        assert det%p
        trials.append(dict(ids=[names[i] for i in locs],det=det))
        g=gcd(g,det)
        if g==1:
            return dict(status="stationary",minors=trials)
    return dict(status="unresolved",minors=trials)


def online_basis(a,d,p):
    pivots={}
    picked=[]
    for i,row in enumerate(a):
        w=[x%p for x in row]
        for k in range(d):
            if not w[k]:
                continue
            if k not in pivots:
                inv=pow(w[k],-1,p)
                pivots[k]=[x*inv%p for x in w]
                picked.append(i)
                break
            c=w[k]
            b=pivots[k]
            for j in range(k,d):
                w[j]=(w[j]-c*b[j])%p
        if len(pivots)==d:
            break
    return picked
