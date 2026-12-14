"""Paired X and R scores. The calculation returns diagnostics even after abstention."""
from pathlib import Path
from collections import Counter,defaultdict
import sys
import numpy as np
from layout93 import data,locate,marker,save,dump
from bench93 import signs,centering


def measured(lag=1,mode="all"):
    items,structures=data()
    for r in locate(lag):
        a,x,z=[items[r[k]] for k in ("target","X","R")]
        pool=[items[k] for k in r["pool"].split()]
        values={x["word"],z["word"]}
        if mode=="near" and max(abs(a["length"]-q["length"]) for q in (x,z))>1:
            continue
        if mode=="equal" and r["nX"]!=r["nR"]:
            continue
        if mode=="not_placed" and any(q["trust"]=="auto-placed" for q in (a,x,z)):
            continue
        if mode=="no_copy":
            if a["word"] in values:
                continue
            pool=[q for q in pool if q["word"] not in values]
        if mode=="width":
            pool=[q for q in pool if 85*a["width"]<=100*q["width"]<=115*a["width"]]
        if len(pool)<3:
            continue
        if mode=="eva":
            units=lambda t:tuple(t["word"])
        else:
            units=lambda t:marker(t["word"],"group")
        obs,center=centering(units(a),units(x),units(z),[units(w) for w in pool])
        u,v=obs-center
        yield dict(target=r["target"],X=r["X"],R=r["R"],sheet=r["sheet"],page=r["page"],
                 hand=r["hand"],section=r["section"],lang=r["lang"],obstacle=r["obstacle"],
                 t=a["word"],x=x["word"],r=z["word"],n_controls=len(pool),sim_X=obs[0],sim_R=obs[1],
                 base_X=center[0],base_R=center[1],gain_X=u,gain_R=v,delta=u-v)


def summarize(rows,name,mode,lag):
    avg=defaultdict(list)
    for r in rows:
        avg[r["sheet"]].append([r["gain_X"],r["gain_R"]])
    if not avg:
        return None,[]
    z=np.array([np.mean(q,axis=0) for q in avg.values()])
    n=len(z)
    x,y=z.mean(0)
    s=z[:,0]-z[:,1]
    rng=np.random.default_rng(93066)
    l,h=np.quantile(np.mean(s[rng.integers(n,size=(49999,n))],axis=1),[.005,.995])
    p=signs(z,49999,93065)
    stem=dict(lag=lag,mode=mode,scope=name)
    block=[dict(**stem,sheet=k,n=len(avg[k]),gain_X=a,gain_R=b,delta=a-b) for k,(a,b) in zip(avg,z)]
    return dict(**stem,targets=len(rows),sheets=n,pages=len({r["page"] for r in rows}),
                same_X=sum(r["t"]==r["x"] for r in rows),same_R=sum(r["t"]==r["r"] for r in rows),
                positive=int((s>1.e-12).sum()),negative=int((s< -1.e-12).sum()),
                gain_X=float(x),gain_R=float(y),delta=float(x-y),p=float(p),lo99=float(l),hi99=float(h)),block


def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    summaries=[]
    blocks=[]
    for lag in (1,3):
        modes=("all",) if lag>1 else ("all","no_copy","eva","near","width","equal","not_placed")
        for mode in modes:
            rows=list(measured(lag,mode))
            masks={"full":rows,"obstacle":[r for r in rows if r["obstacle"]]}
            if mode=="all":
                save(folder/f"examples-{lag}.csv",rows)
                masks["S"]=[r for r in rows if r["section"]=="S"]
                masks["other"]=[r for r in rows if r["section"]!="S"]
                for k in sorted({r["hand"] for r in rows}):
                    masks["hand_"+k]=[r for r in rows if r["hand"]==k]
            for label,panel in masks.items():
                q,b=summarize(panel,label,mode,lag)
                if q:
                    summaries.append(q)
                    blocks.extend(b)
    save(folder/"effects.csv",summaries)
    save(folder/"by-sheet.csv",blocks)
    r={(q["lag"],q["mode"],q["scope"]):q for q in summaries}
    ref=r[1,"all","full"]
    gain=ref["delta"]
    conditions=dict(significant=ref["p"]<=.01,own=ref["gain_X" if gain>0 else "gain_R"]>0,
          positive_lag_contrast=gain*(gain-r[3,"all","full"]["delta"])>0)
    for mode in ("no_copy","eva","near","width"):
        conditions[mode]=gain*r[1,mode,"full"]["delta"]>0
    for scope in ("S","other"):
        conditions[scope]=gain*r[1,"all",scope]["delta"]>0
    dump(folder/"conditions.json",conditions)
    print(ref,conditions)


if __name__=="__main__":
    run(Path(sys.argv[1]))
