"""Held-passage calibration for masked order retrieval with rejection.

The discriminator sees only contexts of a query and two candidate forms. It sees
neither source spellings nor gold answers. The actions are conditional on
candidates supplied in advance. No vocabulary, phonetic inventory or fitting.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from io import BytesIO
from itertools import combinations
import re
import sys
import unicodedata
import zipfile

import numpy as np
from data89 import SOURCES, checked, dump, table, digest, create

PINS={
    'latin-library.zip':'bb2005dab0381196a44609e2ac70e323d9c2e89ec84614f8be7ea5323c37a32c',
    'pg61542.txt':'b37a7cab9d342cb0d8432f91fa3c510eaa6240d54954e4bd554f23dffa5269aa',
    'pg69898.txt':'a5e31c4a5013263f405d023d4fd8a3fcdf0c733d379d2ef3b9fc38605f6c629d',
    'pen-test.parquet':'97e799b0973cd79418ad82d35af3d321a33cc047f27d3b2b4b783fa8248d7cd0'
}
DEV=("falcandus","pg61542")
FINAL=("raoul","solinus5","petronius1","gregdecretals3","holberg","pg69898")
BOUNDS={"pg61542":(71,10000),"pg69898":(288,7000)}
N_PERM=399
CAP=160
MASKS=("common","minority","position-common","position-minority","decoy","collision")


def resource(name):
    return checked(SOURCES/name, PINS[name])


def seed(key):
    return int(digest(("blind89/"+key).encode())[:16],16)


@lru_cache(None)
def library():
    return zipfile.ZipFile(BytesIO(resource('latin-library.zip')))


def books(book):
    if book in BOUNDS:
        start,end=BOUNDS[book]
        b="\n".join(resource(book+".txt").decode("utf8").splitlines()[start:end]).encode()
        lang="it"
    else:
        b=library().read("lat_text_latin_library-76229acaf02efd1964ac32009408a90b6f279758/"+book+".txt")
        lang="la"
    s=unicodedata.normalize("NFD",b.decode("utf8").lower().replace("j","i").replace("v","u"))
    w=re.findall("[a-z]+","".join(c for c in s if not unicodedata.combining(c)))
    n=len(w)//2
    return w[:n],w[n:],dict(sha256=digest(b),input=book,reference=n,masked=len(w)-n,language=lang)


def paths(words):
    # Only one order in a word. A separate artificial experiment per pair.
    d=defaultdict(list)
    for w in words:
        if len(w)<=2:
            continue
        for j in range(len(w)-1):
            t=w[j:j+2]
            if t[0]!=t[1] and w.count(t)==1 and t[::-1] not in w:
                d[t].append((w[:j],w[j+2:]))
    return d


def pairs(book,ref,hidden):
    # Balance training counts for the searcher. Before balancing, the positive
    # cases deliberately include an order less frequent in visible plaintext.
    pairs=[]
    for a in sorted(ref,key=lambda s:seed(book+" pair "+s)):
        b=a[::-1]
        if not (1.4*len(ref.get(b,()))<=len(ref[a])<=4*len(ref.get(b,()))):
            continue
        counts=[len(d.get(t,())) for d in (ref,hidden)for t in (a,b)]
        if min(counts)<80:
            continue
        target=(len(hidden[a])*len(hidden[b]))**.5
        similar=[s for s in hidden if s not in (a,b) and len(hidden[s])>=80 and
                 .5*target<=len(hidden[s])<=2*target and
                 (s[0] in a or s[1] in a)]
        if not similar:
            continue
        c=min(similar,key=lambda s:seed(book+" foil "+a+" "+s))
        pairs.append((a,b,c))
    assert len(pairs)>=16, (book,len(pairs))
    return pairs[:16]


def side(x):
    l,r=x
    assert l or r
    return 0 if not l else 1 if not r else 2


def sample(rows,n,key):
    # Sort for invariance to the numbering of the candidates.
    pool=sorted(rows)
    idx=np.random.default_rng(seed(key)).choice(len(pool),n,replace=False)
    return sorted(pool[i]for i in idx)


def features(row):
    l,r=row
    return l[-1:],r[:1],l[-2:],r[:2],(l[-1:],r[:1]),row


def discrepancy(query,reference):
    """Position-stratified permutation rank for context similarity.

    Conditional on the sample sizes at each side, score the weighted sum of
    squared distances of empirical distributions. The permutation provides a
    scale for model selection, not an inferential p-value for tokenized texts.
    """
    m=len(query)
    if min(m,len(reference))<12:
        return (0.,0.)
    scores=np.zeros(N_PERM+1)
    usable=0
    for pos in range(3):
        u=[q for q in query if side(q)==pos]
        v=[q for q in reference if side(q)==pos]
        a,b=len(u),len(v)
        if min(a,b)<4:
            continue
        usable+=a
        n=a+b
        # Pool order and random draws do not depend on which arm is first.
        rng=np.random.default_rng(seed(f"permutations {pos} {a} {b}"))
        r=rng.random((N_PERM,n)).argsort(axis=1)[:,:a]
        idx=np.vstack((np.arange(a),r))
        for f in zip(*(features(q) for q in u+v)):
            codes={t:i for i,t in enumerate(sorted(set(f)))}
            k=len(codes)
            if k in (1,n):
                continue
            code=np.asarray([codes[t]for t in f])
            offset=np.arange(N_PERM+1)[:,None]*k
            mass=np.bincount((code[idx]+offset).ravel(),minlength=k*(N_PERM+1)).reshape(-1,k)
            delta=mass/a-(np.bincount(code)-mass)/b
            scores+=a*b/n*np.einsum("ij,ij->i",delta,delta)
    return float((scores>=scores[0]-1e-10).mean()),usable/m


def decision(q,ref1,ref2):
    assert len(ref1)==len(ref2)
    if not q or not ref1:
        return dict(choice=0,rank1=0.,coverage1=0.,rank2=0.,coverage2=0.)
    result=[discrepancy(q,x)for x in (ref1,ref2)]
    # An incompatible reference must differ where compared. Missing support
    # alone is never enough to discard the rival.
    accept=[a>=.1 and b>=.70 for a,b in result]
    reject=[a<=.01 and b>=.50 for a,b in result]
    choice=1 if accept[0] and reject[1] else 2 if accept[1] and reject[0] else 0
    (p,c),(q,d)=result
    return dict(choice=choice,rank1=p,coverage1=c,rank2=q,coverage2=d)


def assay(q,r,s,key):
    m=min(CAP,len(r),len(s))
    # Same rank scheme for both arms. Interchanging them changes only labels.
    u=sample(r,m,key+" arm")
    v=sample(s,m,key+" arm")
    t=sample(q,min(len(q),CAP),key+" query")
    a=decision(t,u,v)
    b=decision(t,v,u)
    assert (a["choice"],b["choice"]) in [(0,0),(1,2),(2,1)]
    assert (a["rank1"],a["rank2"])==(b["rank2"],b["rank1"])
    return dict(n1=len(r),n2=len(s),balanced=m,nq=len(q),evaluated=len(t),**a)


def experiment(book):
    first,second,meta=books(book)
    ref,hidden=paths(first),paths(second)
    rows=[]
    for num,(a,b,c) in enumerate(pairs(book,ref,hidden),1):
        key=book+"/"+str(num)
        for kind in MASKS:
            actual=c if kind=="decoy" else b if kind.endswith("minority") else a
            q=hidden[actual]
            preferred=""
            if kind.startswith("position"):
                preferred=num%2
                rng=np.random.default_rng(seed(key+" priority "+kind))
                q=[r for r in q if side(r)==preferred or rng.random()<.25]
            true=0 if kind in ("decoy","collision") else 1 if actual==a else 2
            bpool=ref[a] if kind=="collision" else ref[b]
            result=assay(q,ref[a],bpool,key)
            rows.append(dict(book=book,index=num,control=kind,first=a,second=b,
                        hidden=actual if kind!="collision" else "?",preferred=preferred,
                        answer=true,**result,correct=int(result["choice"]==true)))
    return rows,meta


def summaries(rows,books):
    result=[]
    for book in ("all",)+books:
        for kind in MASKS:
            sub=[x for x in rows if x["control"]==kind and book in ("all",x["book"])]
            ok=sum(x["correct"]for x in sub)
            need=dict(decoy=.95,collision=1.).get(kind,.80)
            abstain=sum(x["choice"]==0 for x in sub)
            result.append(dict(book=book,condition=kind,n=len(sub),correct=ok,abstained=abstain,
                               success=ok/len(sub),threshold=need,passed=int(ok/len(sub)>=need)))
    return result


def run(out,books):
    rows=[]
    sources=[]
    for book in books:
        group,ref=experiment(book)
        rows.extend(group)
        sources.append(ref)
    summary=summaries(rows,books)
    dump(out/"decision.json",dict(pass_controls=all(r["passed"]for r in summary if r["book"]=="all"),
            swapped=len(rows),sources=sources))
    table(out/"episodes.csv",rows)
    table(out/"scores.csv",summary)


if __name__=="__main__":
    run(create(sys.argv[2]),{"development":DEV,"held":FINAL}[sys.argv[1]])
