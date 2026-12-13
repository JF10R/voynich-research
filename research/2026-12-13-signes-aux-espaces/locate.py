"""Exact known-source search. Python builds comparisons. C++ scans and Python checks witnesses."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import chain, groupby, pairwise
from pathlib import Path
import os
import subprocess
import tempfile

from channels import BASE, mark, take


def binary(tmp):
    exe=tmp/"matches"
    subprocess.run([os.getenv("CXX","c++"),"-std=c++17","-Wall","-Wextra","-Wpedantic",
                    "-O3",str(BASE/"matches.cpp"),"-o",str(exe)],check=True)
    return exe


def same(c,t):
    assert len(c)==len(t)
    d={}
    return all(d.setdefault(k,b)==b for k,b in zip(c,t))


def possible(seq,s,style):
    if style=="free":
        return all(same(q,t) or same(q,t[::-1]) for q,t in zip(seq,take(s,list(map(len,seq)))))
    assert style in ("forward","reverse")
    z=[v for q in seq for v in (q if style=="forward" else q[::-1])]
    return same(z,s)


def equality(seq,start):
    last={}
    pairs=[]
    # Adjacent equal occurrences are the least expensive failures to check first.
    for i,k in enumerate(seq,start):
        if k in last:
            pairs.append((last[k],i))
        last[k]=i
    return sorted(pairs,key=lambda p:p[1]-p[0])


def rules(seq,style):
    n=sum(map(len,seq))
    assert n>0
    if style=="free":
        start=0
        conditions=[]
        for row in seq:
            f=equality(row,start)
            if f:
                conditions.append((f,equality(row[::-1],start)))
            start+=len(row)
        return n,sorted(conditions,key=lambda g:(-len(g[0]),g[0][0][1]-g[0][0][0]))
    assert style in ("forward","reverse")
    s=list(chain.from_iterable(q if style=="forward" else q[::-1] for q in seq))
    c=equality(s,0)
    return n,[(c,c)] if c else []


def write_conditions(f,i,rule):
    n,tests=rule
    print(i,n,len(tests),file=f)
    for a,b in tests:
        assert len(a)==len(b)>0
        print(len(a),*(v for z in (a,b) for p in z for v in p),file=f)


def scan(tmp,exe,queries,books,wanted=None):
    # wanted contains positive locations. Add a one-window mini-document for each
    # requested hit. Its test result at zero proves admission even in a tie.
    docs=dict(books)
    if wanted:
        for label,(key,at) in wanted.items():
            width=sum(map(len,queries[label][0]))
            piece=books[key][at:at+width]
            assert at>=0 and len(piece)==width and ("plant",label) not in docs
            docs["plant",label]=piece
    titles=list(docs)
    ids=list(queries)
    sizes=[]
    with tempfile.TemporaryFile("w+t") as f, tempfile.TemporaryFile("w+t") as out:
        print(len(ids),file=f)
        for i,item in enumerate(ids):
            test=rules(*queries[item])
            sizes.append(test[0])
            write_conditions(f,i,test)
        for j,key in enumerate(titles):
            print(j,docs[key],file=f)
        f.seek(0)
        subprocess.run([str(exe)],stdin=f,stdout=out,check=True)
        out.seek(0)
        seen=set()
        table=defaultdict(dict)
        for row in out:
            i,j,n,hits,a,b=map(int,row.split())
            assert (i,j) not in seen
            seen.add((i,j))
            key=titles[j]
            doc=docs[key]
            w=sizes[i]
            label=ids[i]
            assert n==len(doc)-w+1 and 0<=hits<=n and n>0
            if key[0]=="plant" and label!=key[1]:
                continue
            if hits:
                assert 0<=a<=b<n and b-a+1>=hits
                seq,style=queries[label]
                for u in {a,b}:
                    assert possible(seq,doc[u:u+w],style)
            else:
                assert a==b==-1
            if key[0]=="plant":
                assert n==hits==1
                continue
            table[label][key]=(n,hits,a,b)
        assert len(seen)==sum(len(docs[t])>=n for n in sizes for t in titles)
        return {name: table[name] for name in ids}


def summary(matches):
    accepted=[k for k,v in matches.items() if v[1]]
    if accepted:
        k=accepted[0]
        first="/".join(k)
        start=matches[k][2]
    else:
        first=""
        start=-1
    return dict(books=len(matches),windows=sum(v[0] for v in matches.values()),
                sources=len(accepted),survive=sum(v[1] for v in matches.values()),
                first=first,at=start)


def witness(seq,k):
    return sum(max(0,sum(1 for _ in g)-k+1) for q in seq for _,g in groupby(q))


def crossing(text,k):
    """Vector of cumulative counts of identical k-grams at starts below the index."""
    import numpy as np
    a=np.frombuffer(text.encode("ascii"),dtype=np.uint8)
    h=len(text)-k+1
    if h<1:
        return np.zeros(1,dtype=np.int32)
    result=np.ones(h,dtype=bool)
    for i in range(1,k):
        result &= a[:h]==a[i:i+h]
    return np.concatenate((np.zeros(1,dtype=np.int32),result.cumsum(dtype=np.int32)))


def high(prefix,k,n):
    import numpy as np
    width=n-k+1
    if width<=0:
        return 0,0
    counts=prefix[width:]-prefix[:-width]
    pos=int(np.argmax(counts))
    return int(counts[pos]),pos


def maxima(docs,widths):
    best={}
    for book in sorted(docs):
        text=docs[book]
        for k in (2,3,4):
            a=crossing(text,k)
            for n in sorted(widths):
                if len(text)<n:
                    continue
                v,at=high(a,k,n)
                if (n,k) not in best or v>best[n,k][0]:
                    best[n,k]=v,book,at
    for (n,k),(v,book,at) in best.items():
        s=docs[book][at:at+n]
        assert len(s)==n and v==witness([s],k)
    return best
