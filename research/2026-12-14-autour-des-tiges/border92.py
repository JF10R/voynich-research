"""Local boundary assay with no complete-word lookup or length feature in the score."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import numpy as np
import csv
import json
import sys

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"2026-12-12-unites-de-lecture"
sys.path.insert(0,str(PREV/"images"))
from across import getlines, words, LATIN, HASH
from successor import raw_data, tokens
from labels import marker


def load(path):
    with path.open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with path.open("x",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def dump(path, obj):
    with path.open("x",encoding="utf8") as f:
        json.dump(obj,f,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)
        f.write("\n")


def groups(keys):
    by=defaultdict(list)
    for i,key in enumerate(keys):
        by[key].append(i)
    return [np.asarray(g,dtype=np.int32) for g in by.values()]


def norm(x):
    return x.lower().replace("j","i").replace("v","u")


def referent_latin():
    raw=LATIN.read_bytes()
    assert sha256(raw).hexdigest()==HASH
    data=json.loads(raw)
    sequences=[[tuple(norm(x)) for x in group] for group in data.values()]
    assert len(sequences)==77 and sum(map(len,sequences))==13967
    return sequences


def text_lines():
    data,pages=raw_data()
    for k,r in data["ZL"].items():
        s=data["IT"].get(k,{})
        if s.get("kind")!="P0" or r["kind"]!="P0":
            continue
        a,cut=tokens(r["raw"],"strict")
        b,other=tokens(s["raw"],"strict")
        if len(a)!=len(b) or cut!=other:
            continue
        whole=[w if w==v else "" for w,v in zip(a,b,strict=True)]
        page=r["page"]
        p=pages[page]
        yield k,page,p["Q"]+p["B"],whole,cut,p


def referent_voynich(style):
    data,pages=raw_data()
    excluded={p["Q"]+p["B"] for p in pages.values() if p.get("I")=="H"}
    seq=[]
    included=set()
    for loc,page,sheet,fields,cut,p in text_lines():
        if sheet in excluded:
            continue
        row=[marker(a,style) if a and i not in cut and i+1 not in cut else ()
             for i,a in enumerate(fields)]
        if any(row):
            seq.append(row)
            included.add(sheet)
    assert not included&excluded and len(excluded)==33
    return seq,sorted(included),sorted(excluded)


class Border:
    def __init__(self,sequences):
        self.inside=Counter()
        self.space=Counter()
        self.lexicon=Counter()
        for seq in sequences:
            prev=None
            for w in seq:
                if w:
                    self.lexicon[w]+=1
                    self.inside.update(zip(w,w[1:]))
                    if prev:
                        self.space[prev,w[0]]+=1
                prev=w[-1] if w else None
        self.N=sum(self.inside.values())
        self.M=sum(self.space.values())
        assert self.M*self.N
        self.meta=dict(words=sum(self.lexicon.values()),types=len(self.lexicon),
                       pairs_inside=self.N,pairs_space=self.M)

    @lru_cache(None)
    def score(self,a,b):
        i=self.inside[a,b]
        s=self.space[a,b]
        return float(Fraction((2*i+1)*self.M,2*((i+1)*self.M+s*self.N)))

    def has_word(self,l,r):
        return int(tuple(l)+tuple(r) in self.lexicon)

    def table(self):
        return [dict(left=a,right=b,I=self.inside[a,b],S=self.space[a,b],T=self.score(a,b))
                for a,b in sorted(set(self.inside)|set(self.space))]


def auc(i,s):
    if not len(i) or not len(s):
        return None
    pos=np.asarray(i)
    neg=np.sort(s)
    a=np.searchsorted(neg,pos,side="left")
    b=np.searchsorted(neg,pos,side="right")
    return float(np.mean(a+b)/(2*len(neg)))


def contrast(i,s):
    return dict(nI=len(i),nS=len(s),auc=auc(i,s),
                sensitivity=float(np.mean(np.asarray(i)>.5)) if len(i) else None,
                false_positive=float(np.mean(np.asarray(s)>.5)) if len(s) else None)


def weighted_bootstrap(data,B,seed):
    """Percentiles based on resampled views. Reuse all within and across view pairs."""
    rng=np.random.default_rng(seed)
    lookup=defaultdict(lambda:{"I":[],"S":[]})
    for r in data:
        lookup[r["scan"]][r["kind"]].append(r["T"])
    groups_=list(lookup.values())
    n=len(groups_)
    npos=np.array([len(q["I"]) for q in groups_])
    nneg=np.array([len(q["S"]) for q in groups_])
    mat=np.zeros((n,n))
    for j,q in enumerate(groups_):
        for k,r in enumerate(groups_):
            a,b=q["I"],r["S"]
            if a and b:
                mat[j,k]=auc(a,b)*len(a)*len(b)
    if not n or not npos.sum() or not nneg.sum():
        return None
    weights=rng.multinomial(n,np.ones(n)/n,size=B)
    total=(weights@npos)*(weights@nneg)
    ok=total>0
    correct=np.sum((weights@mat)*weights,axis=1)
    values=correct[ok]/total[ok]
    assert abs(mat.sum()/(npos.sum()*nneg.sum())-auc(
        [x["T"] for x in data if x["kind"]=="I"],[x["T"] for x in data if x["kind"]=="S"]))<1e-10
    return dict(views=n,draws=B,valid=int(ok.sum()),lower=float(np.quantile(values,.025)),
                higher=float(np.quantile(values,.975)))


def partners(model,rows,keys,B,seed):
    """All permutations preserve the multiset of left and right contexts within a stratum."""
    assert len(rows)==len(keys)
    rng=np.random.default_rng(seed)
    g=[ix for ix in groups(keys) if len(ix)>1]
    n=sum(map(len,g))
    if not n:
        return dict(n=0)
    sims=np.zeros(B)
    observed=0.
    expected=0.
    for ix in g:
        q=[rows[k] for k in ix]
        m=len(q)
        t=np.array([[model.score(u["a"],v["b"]) for v in q] for u in q])
        assert all(abs(t[j,j]-r["T"])<1e-13 for j,r in enumerate(q))
        observed+=np.trace(t)
        expected+=t.sum()/m
        for a in range(0,B,1000):
            end=min(a+1000,B)
            p=rng.permuted(np.tile(np.arange(m),(end-a,1)),axis=1)
            sims[a:end]+=t[np.arange(m),p].sum(1)
    return dict(n=n,strata=len(g),draws=B,actual=float(observed/n),expected=float(expected/n),
                gain=float((observed-expected)/n),p=float((1+(sims>=observed-1.e-10).sum())/(B+1)))
