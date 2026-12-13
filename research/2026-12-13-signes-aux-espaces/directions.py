"""Separate per-packet reversals with a single key. Vector filters followed by exact 2-SAT."""
from __future__ import annotations

import argparse
from collections import defaultdict,Counter
from itertools import chain,product
from pathlib import Path
from random import Random
import json
import numpy as np

from channels import BASE, PLANS, lengths, mark, read_csv, reference_texts, results, rows, save, symbols
from locate import possible
from calibrate_lookup import make, STYLES
from fixtures import masks
from segments import segments


def oriented(seq,text):
    # Each distinct code has at most two possible letters, by intersecting
    # its forward and reflected choices. Represent that choice with one bit.
    assert sum(map(len,seq))==len(text)
    start=0
    domains={}
    positions=[]
    for i,q in enumerate(seq):
        for j,k in enumerate(q):
            pair=(text[start+j],text[start+len(q)-1-j])
            if k not in domains:
                domains[k]=set(pair)
            else:
                domains[k].intersection_update(pair)
            if not domains[k]:
                return None
            positions.append((i,k,pair))
        start+=len(q)
    ids={k:i+len(seq) for i,k in enumerate(domains)}
    choice={k:sorted(v) for k,v in domains.items()}
    n=2*(len(seq)+len(domains))
    g=[[] for _ in range(n)]
    r=[[] for _ in range(n)]

    def imply(a,b):
        g[a].append(b)
        r[b].append(a)
        g[b^1].append(a^1)
        r[a^1].append(b^1)

    for i,k,p in positions:
        for bit,c in enumerate(p):
            a=2*i+bit
            if c not in choice[k]:
                imply(a,a^1)
            else:
                imply(a,2*ids[k]+choice[k].index(c))
    # Kosaraju with iterative searches. Literal 2*i+b means the variable i has bit b.
    seen=set()
    post=[]
    for s in range(n):
        stack=[s]
        while stack:
            v=stack.pop()
            if v<0:
                post.append(~v)
            elif v not in seen:
                seen.add(v)
                stack.append(~v)
                stack.extend(g[v])
    component=[-1]*n
    for i,s in enumerate(reversed(post)):
        if component[s]>=0:
            continue
        stack=[s]
        while stack:
            v=stack.pop()
            if component[v]<0:
                component[v]=i
                stack.extend(r[v])
    if any(a==b for a,b in zip(component[::2],component[1::2])):
        return None
    bits=[int(b>a) for a,b in zip(component[::2],component[1::2])]
    assert all(bits[ids[k]]<len(choice[k]) and choice[k][bits[ids[k]]]==p[bits[i]]
               for i,k,p in positions)
    return bits[:len(seq)]


def necessary(seq):
    pt=defaultdict(list)
    pos=0
    for q in seq:
        for j,z in enumerate(q):
            pt[z].append((pos+j,pos+len(q)-1-j))
        pos+=len(q)
    # Singletons and repetitions across two mirror cells create no intersection constraint.
    tests=[]
    for p in pt.values():
        group=sorted({tuple(sorted(a)) for a in p},key=lambda x:(x[0]!=x[1],x))
        if len(group)>1:
            tests.append(group)
    return sorted(tests,key=lambda q:(-sum(a==b for a,b in q),-len(q)))


def shortlist(text,width,tests):
    data=np.frombuffer(text.encode("ascii"),dtype=np.uint8)
    size=len(text)-width+1
    assert size>0
    active=None
    for group in tests:
        x,y=group[0]
        for j,(a,b) in enumerate(group[1:]):
            if j==0 and active is None:
                p=data[x:x+size]
                q=data[y:y+size]
                m=data[a:a+size]
                n=data[b:b+size]
                yes=(p==m) | (p==n)
                alt=(q==m) | (q==n)
                mask=yes | alt
                active=np.flatnonzero(mask)
                yes=yes[active]
                alt=alt[active]
            else:
                if active is not None and len(active)<4:
                    # The scalar solver repeats every test for the remaining candidates.
                    return active
                p=data[active+x]; q=data[active+y]
                m=data[active+a]; n=data[active+b]
                good=(p==m) | (p==n)
                other=(q==m) | (q==n)
                if j:
                    good &= yes
                    other &= alt
                mask=good | other
                active=active[mask]
                yes=good[mask]
                alt=other[mask]
    return range(size) if active is None else active


def direct(seq,t):
    for flags in product((0,1),repeat=len(seq)):
        if possible([r[::-1] if f else r for r,f in zip(seq,flags)],t,"forward"):
            return True
    return False


def check(books,known):
    rng=Random(71189)
    trials=pos=0
    for _ in range(56):
        seq=[tuple(rng.choices(range(rng.randint(1,7)),k=rng.randint(0,5)))
             for _ in range(rng.randint(1,7))]
        w=sum(map(len,seq))
        if w==0:
            seq=[(1,)]
            w=1
        text="".join(rng.choices("abac",k=w+37))
        active=set(shortlist(text,w,necessary(seq)))
        for i in range(len(text)-w+1):
            t=text[i:i+w]
            truth=direct(seq,t)
            pos+=truth
            assert (oriented(seq,t) is not None)==truth
            assert not truth or i in active
            trials+=1
    rng=Random(13122671)
    data=masks()
    runs,_=segments()
    hits=0
    for r in read_csv(known/"plants.csv"):
        mode,p=r["mode"],r["plan"]
        sample=runs[p] if mode=="J" else list(chain.from_iterable(data[mode,p]))
        z=r["rule"]
        rule=None if mode=="J" else (int(z[0]),z[1],int(z[2]))
        at,n=int(r["index"]),int(r["n"])
        doc=books["original",r["source"]]
        t=doc[at:at+n]
        seq,h,b=make(sample,rule,t,r["style"],rng)
        assert h==r["key_hash"] and b==r["carrier_hash"]
        mix=list(chain.from_iterable(seq))
        rng.shuffle(mix)
        assert oriented(seq,t) is not None
        assert 8 in shortlist(doc[at-8:at+n+8],n,necessary(seq))
        hits+=1
    assert hits==84
    return dict(plants=hits,brute=trials,positive=pos)


def run(out,earlier,target,known):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    books=reference_texts()
    save(out/"controls.json",check(books,known))
    eligible=defaultdict(dict)
    for row in read_csv(earlier/"nonempty.csv"):
        if row["style"]=="free":
            eligible[row["label"]][row["src"],row["book"]]=int(row["survive"])
    records=[]
    for r in read_csv(earlier/"matches.csv"):
        if r["style"]!="free" or not int(r["survive"]):
            continue
        name=r["label"]
        base=target if r["scope"]=="aggregate" else earlier
        seq=json.loads((base/"proofs"/(name+".json")).read_text())["sequences"]
        width=sum(map(len,seq))
        assert width==int(r["n"])
        tests=necessary(seq)
        total=calls=confirmed=0
        successes=[]
        for book,free in sorted(eligible[name].items()):
            text=books[book]
            total+=len(text)-width+1
            candidates=shortlist(text,width,tests)
            calls+=len(candidates)
            good=0
            for raw in candidates:
                i=int(raw)
                t=text[i:i+width]
                bits=oriented(seq,t)
                if bits is None:
                    continue
                good+=1
                if len(seq)<=4:
                    assert direct(seq,t)
                if not successes:
                    successes.append(dict(src="/".join(book),at=i,flips="".join(map(str,bits))))
            assert good<=free
            confirmed+=good
        assert sum(eligible[name].values())==int(r["survive"])
        chosen=successes[0] if successes else dict(src="",at=-1,flips="")
        records.append(dict(label=name,n=width,free=int(r["survive"]),windows=int(r["windows"]),
                            considered=total,after_filter=calls,same_table=confirmed,**chosen))
        print(name,calls,confirmed,flush=True)
    rows(out/"mixed.csv",records)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--earlier",type=Path,default=BASE/"extraits")
    p.add_argument("--target",type=Path,default=BASE/"manuscrit")
    p.add_argument("--known",type=Path,default=BASE/"localisation")
    run(**vars(p.parse_args()))
