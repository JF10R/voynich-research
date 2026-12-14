"""Signed precedence over first occurrences, centred under fixed-multiset shuffling."""
from pathlib import Path
import sys,re,json,random,hashlib,itertools,csv,math,os
from collections import Counter,defaultdict
from fractions import Fraction
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'resultats'
LEN=16
TOL=1e-10
RUNS=re.compile('cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|.')
if not __debug__:
    raise RuntimeError('Assertions required')


def digest(x):
    return hashlib.sha256(x).hexdigest()


def table(path):
    with open(path,encoding='utf8') as f:
        return list(csv.DictReader(f))


def load(f):
    return json.loads(f.read_text(encoding='utf8'))


def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')


def save(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def vector(seq,centred=True):
    # pairs are indexed by arbitrary ID, never by a decipherment
    seen=Counter(seq)
    data={}
    for x,y in itertools.combinations(seen,2):
        z=2*seen[y]/(seen[x]+seen[y]) if centred else 1
        if x<y:
            data[x,y]=z
        else:
            data[y,x]=-z
    return data


def dot(a,b):
    if len(a)>len(b):
        a,b=b,a
    return math.fsum(t*b.get(k,0.) for k,t in a.items())


def average(values):
    out=defaultdict(float)
    n=len(values)
    assert n
    for v in values:
        for k,t in v.items():
            out[k]+=t
    return {k:t/n for k,t in out.items()}


def difference(a,b):
    d=a.copy()
    for k,t in b.items():
        d[k]=d.get(k,0.)-t
    return d


def pair(a,b):
    assert len(a)==len(b)==LEN
    return difference(vector(a),vector(b))


def tail(x,seed):
    # To match or exceed the observed sum, the subset of flipped
    # projections must sum to at most zero (up to numerical ties).
    n=len(x)
    def sums(seq):
        v=[0.]
        for t in seq:
            v.extend([s+t for s in v])
        return np.asarray(v)
    if n<=18:
        a=sums(x[:n//2])
        b=np.sort(sums(x[n//2:]))
        hit=int(np.searchsorted(b,TOL/2-a,side='right').sum())
        trials=2**n
    else:
        rng=np.random.default_rng(seed)
        hit=1
        trials=100000
        for i in range(0,trials-1,10000):
            chosen=rng.integers(2,size=(min(10000,trials-1-i),n),dtype=np.int8)
            hit+=int(np.count_nonzero(chosen@np.array(x)<=TOL/2))
    return hit,trials


def test(train,held,seed):
    assert not set(train)&set(held)
    mean=average(list(train.values()))
    score={k:dot(mean,v) for k,v in held.items()}
    pr=list(score.values())
    assert pr
    pos=sum(t>TOL for t in pr)
    hit,n=tail(pr,seed)
    remain=math.fsum(pr)-max(pr)
    size=len(train)>=10 and len(pr)>=10
    ok=size and pos*3>=2*len(pr) and remain>TOL and hit*100<=n and math.fsum(pr)>TOL
    obs=dict(fit=len(train),held=len(pr),positive=pos,hit=hit,draws=n,
             mean=f'{math.fsum(pr)/len(pr):.9g}',weakest_sum=f'{remain:.9g}',
             tail=f'{hit/n:.10g}',usable=int(size),pass_order=int(ok))
    return obs,mean,score


def check():
    groups=tot=0
    for n in range(1,9):
        dist=defaultdict(Counter)
        for w in itertools.product('abc',repeat=n):
            v=vector(w)
            q=dist[tuple(sorted(w))]
            for x,y in itertools.combinations(sorted(set(w)),2):
                ax=w.count(x)
                ay=w.count(y)
                z=Fraction(1 if w.index(x)<w.index(y) else -1)-Fraction(ax-ay,ax+ay)
                assert abs(v[x,y]-float(z))<1e-14
                q[x,y]+=z
            tot+=1
        for q in dist.values():
            assert all(x==0 for x in q.values())
            groups+=1
    signs=0
    for n in range(1,7):
        for v in itertools.product([-1,0,1],repeat=n):
            k=sum(sum(a*b for a,b in zip(v,s))>=sum(v) for s in itertools.product([-1,1],repeat=n))
            assert tail(v,109)==(k,2**n)
            signs+=1
    assert tail([0]*20,109)==(100000,100000)
    assert vector('abac')=={('a','b'):2/3,('a','c'):2/3,('b','c'):1}
    return dict(words=tot,compositions=groups,sign_checks=signs)


if __name__=='__main__':
    counts=check()
    print(counts)
    dump(OUT/'01-temoins/math.json',counts)
