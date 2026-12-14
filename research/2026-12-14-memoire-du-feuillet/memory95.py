"""Directional prediction for two archived copy models. Do not refit."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from statistics import mean
from hashlib import sha256
import sys
import json
import re
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SCRIPTS=HERE.parent/"2026-12-19-fabrication"
sys.path[:0]=[str(HERE.parent/"2026-12-14-place-du-mot"),str(SCRIPTS)]
from cases91 import raw_data,save,dump,load
saved=sys.argv
sys.argv=[sys.argv[0]]
import fabriquer4 as F
sys.argv=saved
SPECS={"A":"6_A","B":"4b"}
N=400


@lru_cache(None)
def design(group,version="ZL"):
    p=ROOT/"voynich_20261028/data"/{"ZL":"ZL3b-n.txt","IT":"IT2a-n.txt"}[version]
    names=re.findall(r"^<(f\w+)>\s+<!",p.read_text(encoding="latin-1"),re.M)
    metadata=raw_data()[1]
    out=[]
    for name,page in zip(names,F.D.lire(p),strict=True):
        if page["langue"]!=group:
            continue
        rows=[(i+1,par,[w for w in words if w]) for i,(par,words) in enumerate(page["lignes"]) if any(words)]
        if not rows:
            continue
        prop=metadata[name]
        ok=[i for i,(_,par,v) in enumerate(rows) if not par and len(v)>2]
        use=ok[:3]+ok[-3:] if len(ok)>=6 else []
        out.append(dict(page=name,sheet=prop["Q"]+prop["B"],hand=prop.get("H","?"),
                   section=prop["I"],slots=use,raw=[i for i,_,_ in rows],data=[r for _,_,r in rows],
                   layout=[(len(r),par) for _,par,r in rows]))
    return out


@lru_cache(300000)
def key(word,mode):
    if mode=="whole":
        return word
    s=F.SIGNES.findall(word)
    if len(s)<2:
        return None
    return tuple(s[:2] if mode=="head" else s[-2:])


def rate(a,b):
    counts=Counter(a)
    return sum(counts[y] for y in b if y is not None)/(len(a)*len(b))


def score(series):
    assert len(series)==6
    def window(a,b,c):
        return (rate(a,b)+rate(b,c))/2
    return window(*series[:3]),window(*series[-3:])


def extract(meta,page,mode):
    return [[key(w,mode) for w in page[i][1:-1]] for i in meta["slots"]]


def groups(plan):
    members=defaultdict(list)
    for i,r in enumerate(plan):
        if r["slots"]:
            members[r["sheet"]].append(i)
    sheets=sorted(members)
    matrix=np.zeros((len(plan),len(sheets)))
    for j,s in enumerate(sheets):
        indices=members[s]
        matrix[indices,j]=1/len(indices)
    return sheets,matrix


def effects(plan,pages,mat,check=False):
    z=np.zeros((len(plan),2))
    for i,(r,page) in enumerate(zip(plan,pages,strict=True)):
        if r["slots"]:
            seq=extract(r,page,"head")
            z[i]=score(seq)
            if check:
                assert (z[i,1],z[i,0])==score(list(reversed(seq)))
    return (z[:,0]-z[:,1])@mat


def examine(plan,pages,mat,rng,res):
    # Positive and fixed-stock controls only need the interior groups under study.
    labels=[]
    weights=[]
    for w,n in res:
        labels.append(key(w,"head"))
        weights.append(n)
    sizes=[len(page[j])-2 for r,page in zip(plan,pages) for j in r["slots"]]
    total=sum(sizes)
    seed=rng.choice(len(labels),total,p=np.array(weights)/sum(weights))
    choose=rng.random(total)
    idx=rng.random(total)
    at=0
    out=np.zeros((len(plan),3))
    for i,(row,page) in enumerate(zip(plan,pages)):
        if not row["slots"]:
            continue
        stock=[]
        positive=[]
        local=[]
        for k,j in enumerate(row["slots"]):
            end=at+len(page[j])-2
            z=[labels[u] for u in seed[at:end]]
            use=choose[at:end]<.5
            to=idx[at:end]
            stock.append(z)
            def draw(seq):
                old=seq[-1]
                return [old[int(u*len(old))] if a else w for w,a,u in zip(z,use,to)]
            positive.append(draw(positive) if k in (1,2) else z)
            # The bottom window starts at stationarity, using the same marginal law.
            local.append(draw(local) if k in (1,2,4,5) else z)
            at=end
        for j,seq in enumerate((stock,positive,local)):
            a,b=score(seq)
            out[i,j]=a-b
    assert at==total
    return out.T@mat


def pvalue(d,seed,n):
    rng=np.random.default_rng(seed)
    signs=rng.choice([-1.,1.],(d.shape[-1],n))
    test=d@signs
    s=d.sum(axis=-1)
    return (1+(test>=s[...,None]-1.e-12).sum(axis=-1))/(1+n)


def calibrate(folder,group):
    folder.mkdir(parents=True,exist_ok=False)
    variant=SPECS[group]
    cfg=SCRIPTS/("REGLAGES"+variant+".json")
    spec=json.loads(cfg.read_text())
    layout,reserve,V,marks=F.section(group,spec["reserve"])
    F.F3.CHAINE.clear()
    F.F3.CHAINE.update(F.F3.apprendre(reserve))
    plan=design(group)
    assert [r["layout"] for r in plan]==layout
    codes,mat=groups(plan)
    used=sum(bool(r["slots"]) for r in plan)
    seed0=950000+(10000 if group=="B" else 0)
    tests=defaultdict(list)
    archived=[]
    for b in range(N):
        seed=seed0+b
        rng=np.random.default_rng(980000+seed)
        pages=F.fabriquer(layout,reserve,spec,marks,seed)
        assert all([list(map(len,p))==[k for k,_ in r["layout"]] for r,p in zip(plan,pages,strict=True)])
        d=effects(plan,pages,mat,b==0)
        tests["model"].append(d)
        tests["random_direction"].append(d*rng.choice([-1.,1.],d.shape))
        for k,t in zip(["stock","positive","local"],examine(plan,pages,mat,rng,reserve)):
            tests[k].append(t)
        if b in (0,N-1):
            archived.append(dict(seed=seed,sha256=sha256(json.dumps(pages).encode()).hexdigest()))
        if b%100==99:
            print(group,b+1,flush=True)
    out=[]
    report=[]
    for k,z in tests.items():
        v=np.array(z)
        p=pvalue(v,951191,2999)
        neg=pvalue(-v,951191,2999)
        totals=v.mean(-1)
        for j,val in enumerate(v):
            out.append(dict(kind=k,seed=seed0+j,mean=totals[j],p=p[j],p_reverse=neg[j],
                         **dict(zip(codes,val))))
        counts=np.quantile(totals,[.005,.5,.995])
        report.append(dict(kind=k,draws=N,matched=used,sheets=len(codes),
            min=totals.min(),p005=counts[0],median=counts[1],p995=counts[2],max=totals.max(),
            forward=int((p<=.01).sum()),reverse=int((neg<=.01).sum())))
    co={r["kind"]:r["forward"] for r in report}
    passed=dict(support=len(codes)>=12 and used>=50,
          controls=co["positive"]>=N*.8 and max(co["stock"],co["random_direction"])<=N*.03,
          detect=co["model"]>=N*.8)
    save(folder/"sims.csv",out)
    save(folder/"summary.csv",report)
    dump(folder/"checks.json",dict(group=group,variant=variant,controls=passed,samples=archived,
                             config_sha=sha256(cfg.read_bytes()).hexdigest()))
    print(passed,flush=True)


if __name__=="__main__":
    calibrate(Path(sys.argv[1]),sys.argv[2])
