"""Calibrate an axis choice with modified words on the disputed positions."""
from pathlib import Path
from statistics import mean
from collections import defaultdict,Counter
from functools import lru_cache
from random import Random
import numpy as np
import sys
from layout93 import HERE,load,save,dump,locate,data,candidates,words
from border92 import referent_latin,groups


@lru_cache(320000)
def similarity(a,b):
    if a==b:
        return 1.
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        prev=row
        row=[i]
        for j,y in enumerate(b,1):
            row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
    return 1.-row[-1]/max(len(a),len(b))


def signs(samples,draws,seed):
    """Last two axes are sheet and (X,R) in that order."""
    n=samples.shape[-2]
    rng=np.random.default_rng(seed)
    s=rng.choice([-1.,1.],size=(n,draws))
    delta=samples[...,0]-samples[...,1]
    values=delta.sum(-1)
    p=(1+(np.abs(delta@s)>=np.abs(values[...,None])-1.e-10).sum(-1))/(1+draws)
    return p


def centering(a,x,r,pool):
    base=np.array([(similarity(t,x),similarity(t,r)) for t in pool])
    obs=np.array((similarity(a,x),similarity(a,r)))
    return obs,base.mean(0)


def sample_language(items,lang,rng):
    out={}
    if lang=="latin":
        ref=defaultdict(list)
        for seq in referent_latin():
            for w in seq:
                ref[len(w)].append(w)
    for k,v in items.items():
        if v["word"]:
            out[k]=rng.choice(ref[v["length"]]) if lang=="latin" else words(v["word"])
    return out


def design(lang):
    rng=Random(93899)
    items,_=data()
    vals=sample_language(items,lang,rng)
    vocab=defaultdict(set)
    for key,t in vals.items():
        vocab[items[key]["page"]].update(t)
    controls=candidates()
    rows=list(locate())
    for row in rows:
        page=row["page"]
        excluded=(items[row["target"]]["loc"],items[row["X"]]["loc"])
        x,r=(vals[row[k]] for k in ("X","R"))
        pool=[vals[k] for k in row["pool"].split()]
        base=np.asarray([(similarity(t,x),similarity(t,r)) for t in pool])
        base-=base.mean(0)
        info={"base":base}
        for label,w in (("X",x),("R",r)):
            v=[vals[z["id"]] for z in controls[page,len(w)] if z["loc"] not in excluded]
            if len(v)<3:
                info[label]=None
                continue
            if len(w)==row["n"]:
                assert v==pool
            orig=np.mean([(similarity(u,x),similarity(u,r)) for u in v],0)
            variants=[]
            for j,c in enumerate(w):
                for b in sorted(vocab[page]-{c}):
                    t=w[:j]+(b,)+w[j+1:]
                    assert t!=w and len(t)==len(w)
                    variants.append((similarity(t,x),similarity(t,r)))
            assert len(variants)==len(w)*(len(vocab[page])-1)
            info[label]=np.array(variants)-orig
        yield row,info


def experiment(cases,seed=93561,batch=1000,draws=2999):
    rng=np.random.default_rng(seed)
    n=len(cases)
    by=groups([x[0]["sheet"] for x in cases])
    modes=("null","X10","R10","X25","R25","mixed")
    results=[]
    for label in modes:
        prob=0 if label=="null" else .1 if label.endswith("10") else .25
        a=np.empty((batch,n,2))
        potential=Counter()
        success=Counter()
        for j,(_,d) in enumerate(cases):
            base=d["base"]
            a[:,j,:]=base[rng.integers(len(base),size=batch)]
            draw=rng.random(batch)
            site=rng.integers(0,2,size=batch) if label=="mixed" else np.full(batch,int(label.startswith("R")))
            for k,v in enumerate("XR"):
                inject=(draw<prob)&(site==k)
                potential[v]+=int(inject.sum())
                source=d[v]
                if source is not None:
                    n1=int(inject.sum())
                    success[v]+=n1
                    a[inject,j,:]=source[rng.integers(len(source),size=n1)]
        block=np.stack([a[:,g].mean(axis=1) for g in by],axis=1)
        p=signs(block,draws,seed+3)
        x,r=block.mean(1).T
        choice_x=int(((x>r)&(x>0)&(p<=.01)).sum())
        choice_r=int(((r>x)&(r>0)&(p<=.01)).sum())
        results.append(dict(mode=label,n=n,sheets=len(by),trials=batch,draws=draws,
                      requested_X=potential["X"],inserted_X=success["X"],
                      requested_R=potential["R"],inserted_R=success["R"],
                      select_X=choice_x,select_R=choice_r,abstain=batch-choice_x-choice_r,
                      gain_X=float(x.mean()),gain_R=float(r.mean())))
    return results


def gate(q):
    d={r["mode"]:r for r in q}
    return dict(expected=all(d[x+"25"]["select_"+x]>=.8*d[x+"25"]["trials"] for x in "XR"),
                null=d["null"]["abstain"]>=.98*d["null"]["trials"],
                mixed=d["mixed"]["abstain"]>=.95*d["mixed"]["trials"])


def check():
    from itertools import product
    # Independent recurrence by brute force on short sequences.
    @lru_cache(None)
    def dist(x,y):
        if not x or not y:
            return len(x)+len(y)
        return min(dist(x[1:],y)+1,dist(x,y[1:])+1,dist(x[1:],y[1:])+(x[0]!=y[0]))
    alphabet=[a for i in range(1,5) for a in product("ab",repeat=i)]
    for a,b in product(alphabet,repeat=2):
        assert abs(1.-similarity(a,b)-dist(a,b)/max(len(a),len(b)))<1.e-12
    c=np.array([[[1.,.3]]*20,[[.3,1.]]*20,[[.3,.3]]*20])
    p=signs(c,9999,9302)
    assert p[0]==p[1]<.01 and p[2]==1
    return len(alphabet)**2


def run(folder):
    folder.mkdir(exist_ok=False,parents=True)
    table=[]
    info=dict(score_checks=check())
    for lang in ("eva_groups","latin"):
        allrows=list(design(lang))
        for f in ("all","obstacles"):
            cases=[q for q in allrows if f=="all" or q[0]["obstacle"]]
            sims=experiment(cases)
            key=lang+"_"+f
            info[key]=gate(sims)
            print(key,info[key],[(r["mode"],r["select_X"],r["select_R"]) for r in sims],flush=True)
            table.extend(dict(alphabet=lang,scope=f,**r) for r in sims)
    save(folder/"simulations.csv",table)
    dump(folder/"controls.json",info)


if __name__=="__main__":
    run(Path(sys.argv[1]))
