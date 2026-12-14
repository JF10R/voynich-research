"""Spacing and ink widths at fixed spelling or matched flanking signs."""
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
from math import log,expm1
from functools import lru_cache
import sys
import numpy as np
from layout93 import data,idword,save,dump,words
from border92 import groups


def white(u,v):
    assert u["image"]==v["image"]
    return v["x"]-u["right"]


def spacing(a,b,c,mode):
    first,second=white(a,b),white(b,c)
    if mode=="single":
        return second
    if mode=="clip":
        first,second=[max(-10,min(80,z)) for z in (first,second)]
    return second-first


def place(x,lines):
    if x["j"]==x["nwords"] and not x["after"]:
        return "paragraph" if lines[x["loc"]]["end"] else "end"
    if x["j"]<x["nwords"] and x["before"]+x["after"]==1:
        return "before" if x["before"] else "after"
    if x["eligible"]:
        return "ordinary"
    return None


@lru_cache(None)
def candidates_metric(metric,mode="base"):
    boxes,lines=data()
    out=[]
    for x in boxes.values():
        if x["sheet"]=="G4" or x["j"]<=1 or x["length"]<2:
            continue
        role=place(x,lines)
        if role is None or (mode=="high" and x["trust"]=="auto-placed"):
            continue
        a=boxes.get(idword(x["loc"],x["j"]-2))
        b=boxes.get(idword(x["loc"],x["j"]-1))
        result={k:x[k] for k in ("id","loc","word","page","sheet","section","hand","lang","trust")}
        result.update(role=role)
        if metric=="width":
            if mode=="free" and (not b or not b["word"] or b["image"]!=x["image"] or white(b,x)<=0):
                continue
            key=x["page"],x["word"],x["trust"] if mode=="trust" else ""
            assert x["width"]>0
            result.update(value=log(x["width"]),physical=x["width"],key=key)
        else:
            assert metric=="gap"
            if not all(v and v["word"] and not v["before"] and v["image"]==x["image"] for v in (a,b)):
                continue
            if role=="ordinary" and a["after"]:
                continue
            if mode=="high" and "auto-placed" in (a["trust"],b["trust"]):
                continue
            key=x["sheet"],x["section"],x["hand"],x["lang"],words(b["word"])[-1],words(x["word"])[0]
            if mode=="face":
                key+=x["page"],
            result.update(value=spacing(a,b,x,mode),physical=white(b,x),earlier=white(a,b),key=key,
                          A=a["word"],B=b["word"])
        out.append(result)
    return out


def compare(metric,role,mode="base"):
    rows=candidates_metric(metric,mode)
    ctrl=defaultdict(list)
    for r in rows:
        if r["role"]=="ordinary":
            ctrl[r["key"]].append(r)
    for r in rows:
        if r["role"]!=role:
            continue
        options=[x for x in ctrl[r["key"]] if x["loc"]!=r["loc"]]
        if options:
            yield r,options


def sample(n):
    return np.ones(n)/n


def perm(z,seed,draws=49999):
    rng=np.random.default_rng(seed)
    n=z.shape[-1]
    flips=rng.choice([-1.,1.],size=(n,draws))
    true=np.abs(z.sum(-1))
    return (1+(np.abs(z@flips)>=true[...,None]-1.e-10).sum(-1))/(draws+1)


def arithmetic():
    a,b,c=[dict(image="q",x=u,right=v) for u,v in ((10,92),(104,161),(155,212))]
    assert spacing(a,b,c,"base")==-18 and spacing(a,b,c,"single")==-6
    assert spacing(a,b,dict(c,x=170,right=227),"base")==-3
    assert spacing(a,b,dict(c,x=140,right=197),"clip")==-22
    assert abs(expm1(log(85)-log(100))+.15)<1.e-10
    assert abs(expm1(log(110)-log(110)))<1.e-10
    assert perm(np.zeros(15),9391,2999)==1
    assert perm(np.ones(15),9391,2999)<=.005


def calibrate(metric,role,seed=933771,trials=1000,nflip=2999):
    cases=list(compare(metric,role))
    is_gap=metric=="gap"
    n=len(cases)
    blocks=groups([x["sheet"] for x,y in cases])
    sigma,h,steep,mild=(6.,16.,12.,4.) if is_gap else (.06,.12,-log(.85),-log(.95))
    rng=np.random.default_rng(seed)
    z=np.empty((trials,n))
    for i,(_,refs) in enumerate(cases):
        v=np.array([r["value"] for r in refs])
        z[:,i]=rng.choice(v,size=trials)-v.mean()+rng.normal(0,sigma/np.sqrt(2),trials)
    centered=np.stack([z[:,ix].mean(1) for ix in blocks],axis=1)
    centered+=rng.normal(0,sigma/np.sqrt(2),size=centered.shape)
    out=[]
    for robust in (0,1):
        step=centered+rng.choice([-h,h],size=centered.shape) if robust else centered.copy()
        for kind,amplitude in (("null",0),("narrow",-steep),("wide",steep),
                                ("small_narrow",-mild),("small_wide",mild)):
            if robust and kind.startswith("small"):
                continue
            val=step+amplitude
            p=perm(val,seed+5,nflip)
            neg=int(((p<=.005)&(val.mean(1)<0)).sum())
            pos=int(((p<=.005)&(val.mean(1)>0)).sum())
            out.append(dict(metric=metric,role=role,adverse=robust,mode=kind,
                    sites=n,sheets=len(blocks),singletons=sum(len(v)==1 for _,v in cases),
                    change=amplitude,trials=trials,negative=neg,positive=pos,abstain=trials-pos-neg,
                    flips=nflip))
    return out


def controls(folder):
    arithmetic()
    folder.mkdir(exist_ok=False,parents=True)
    sims=[]
    gates={}
    for measure in ("gap","width"):
        for role in ("before","end"):
            sim=calibrate(measure,role)
            sims.extend(sim)
            gates[measure+"_"+role]={}
            for level in (0,1):
                q={x["mode"]:x for x in sim if x["adverse"]==level}
                gates[measure+"_"+role][level]=bool(q["null"]["abstain"]>=980 and
                    min(q["narrow"]["negative"],q["wide"]["positive"])>=800)
    save(folder/"simulation.csv",sims)
    dump(folder/"gates.json",gates)
    print(gates)


def evaluate(metric,role,mode):
    observations=[]
    by=defaultdict(list)
    for row,refs in compare(metric,role,mode):
        value=row["value"]
        expected=mean(q["value"] for q in refs)
        delta=value-expected
        by[row["sheet"]].append(delta)
        obs=dict(row)
        obs["key"]=" ".join(obs["key"]).strip()
        obs.update(n=len(refs),expected=expected,delta=delta,reference=" ".join(r["id"] for r in refs))
        observations.append(obs)
    val=np.array([mean(d) for d in by.values()])
    avg=val.mean()
    n=len(val)
    rng=np.random.default_rng(930227)
    boot=val[rng.integers(n,size=(49999,n))].mean(1)
    lo,hi=np.quantile(boot,[.005,.995])
    convert=lambda z:z if metric=="gap" else 100*expm1(z)
    block=[dict(metric=metric,role=role,mode=mode,sheet=s,n=len(v),delta=mean(v)) for s,v in by.items()]
    return dict(metric=metric,role=role,mode=mode,sites=len(observations),sheets=n,
          negative=int((val< -1.e-12).sum()),positive=int((val>1.e-12).sum()),
          units="px" if metric=="gap" else "percent",delta=convert(avg),lo=convert(lo),hi=convert(hi),
          flip=perm(val,930228)),observations,block


def run(folder):
    folder.mkdir(exist_ok=False,parents=True)
    effects=[]
    blocks=[]
    examples=[]
    for m in ("gap","width"):
        saved=[]
        modes=("base","high","single","clip","face") if m=="gap" else ("base","high","free","trust")
        for r in (("before","end","paragraph") if m=="gap" else ("before","end","paragraph","after")):
            for mode in modes:
                q,rows,b=evaluate(m,r,mode)
                effects.append(q)
                blocks.extend(b)
                if mode=="base":
                    saved.extend(rows)
                    if r in ("before","end"):
                        print(q)
                        for z in sorted(rows,key=lambda u:abs(u["delta"]),reverse=True)[:2]:
                            examples.append(dict(metric=m,role=r,target=z["id"],word=z["word"],
                                   reference=z["reference"].split()[0],n=z["n"],delta_raw=z["delta"]))
        save(folder/(m+".csv"),saved)
    save(folder/"effects.csv",effects)
    save(folder/"sheets.csv",blocks)
    save(folder/"examples.csv",examples)


if __name__=="__main__":
    {"calibrate":controls,"observe":run}[sys.argv[1]](Path(sys.argv[2]))
