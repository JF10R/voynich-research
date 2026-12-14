"""Post-observation robustness. The all-row results remain intact."""
from pathlib import Path
from collections import defaultdict,Counter
from statistics import mean,median
import sys
import numpy as np
from layout93 import raw_data,data,load,save,dump,HERE
from ink93 import okay
from pressure93 import compare,perm


def group_label(x,mode):
    if mode=="hand":
        return x["hand"]
    if mode=="section":
        return x["section"]
    return "all"


def modes(r,ref,mode,items,lines):
    limit=np.inf if mode=="uncapped" else 77
    if not (okay(r,limit) and okay(ref,limit)):
        return False
    p,q=items[r["id"]],items[ref["id"]]
    if mode=="starts":
        return lines[r["loc"]]["start"]==lines[ref["loc"]]["start"]
    if mode=="face":
        return p["page"]==q["page"]
    if mode=="width":
        return abs(p["width"]-q["width"])<=25
    if mode=="length":
        return p["length"]==q["length"]
    if mode=="exact_pair":
        return r["B"]==ref["B"] and r["word"]==ref["word"]
    return True


def robustness(folder):
    folder.mkdir(parents=True,exist_ok=False)
    items,lines=data()
    effects=[]
    omitted=[]
    examples=[]
    for role in ("before","end","paragraph"):
        cases=list(compare("gap",role))
        for mode in ("screen","uncapped","starts","face","width","length","hand","section","exact_pair"):
            by=defaultdict(list)
            for x,ref in cases:
                kept=[y for y in ref if modes(x,y,mode,items,lines)]
                if kept:
                    by[group_label(x,mode)].append((x,kept))
            for label,records in sorted(by.items()):
                bysheet=defaultdict(list)
                used=set()
                for x,ys in records:
                    v=np.array([x["physical"],x["earlier"]])
                    base=np.mean([[y["physical"],y["earlier"]] for y in ys],axis=0)
                    bysheet[x["sheet"]].append([*v,*base])
                    used.update(z["id"] for z in ys)
                    if mode=="screen":
                        examples.append(dict(role=role,id=x["id"],sheet=x["sheet"],BC=x["physical"],
                            AB=x["earlier"],avg_BC=base[0],avg_AB=base[1],
                            matched=" ".join(z["id"] for z in ys)))
                sheet=np.array([np.mean(v,0) for v in bysheet.values()])
                last,earlier,ctl_last,ctl_earlier=sheet.mean(0)
                dif=sheet[:,:2]-sheet[:,2:]
                main=dif[:,0]-dif[:,1]
                effects.append(dict(role=role,mode=mode,label=label,n=len(records),
                    refs=len(used),sheets=len(bysheet),BC=last,AB=earlier,control_BC=ctl_last,
                    control_AB=ctl_earlier,delta_BC=last-ctl_last,delta_AB=earlier-ctl_earlier,
                    delta=main.mean(),negative=int((main<-1.e-12).sum()),
                    flip=perm(main,93319) if mode=="screen" else ""))
                if mode=="screen":
                    for i,b in enumerate(bysheet):
                        sel=np.arange(len(bysheet))!=i
                        omitted.append(dict(role=role,dropped=b,delta=main[sel].mean(),delta_BC=dif[sel,0].mean()))
    save(folder/"checks.csv",effects)
    save(folder/"omit.csv",omitted)
    save(folder/"matched.csv",examples)
    for r in effects:
        if r["mode"]=="screen":
            print(r)


def votes():
    prefix=HERE/"resultats/07-encre"
    meta=load(prefix/"cards.csv")
    a,b=[load(HERE/"lectures"/f"blanc-{side}.csv") for side in "ab"]
    pairs=load(prefix/"pairs.csv")
    assert len(meta)==568 and len(pairs)==280
    result=[]
    for j,(r,x,y) in enumerate(zip(meta,a,b,strict=True),1):
        assert r["card"]==x["card"]==y["card"]==str(j).zfill(3)
        u,v=[None if z["gap"]=="X" else int(z["gap"]) for z in (x,y)]
        assert all(a is None or 0<a<=130 for a in (u,v))
        dx=abs(u-v) if u is not None and v is not None else None
        result.append(dict(card=r["card"],key=r["key"],truth=r["truth"],a=u,b=v,diff=dx,
                           joint=(u+v)/2 if dx is not None and dx<=8 else None))
    return result,pairs


def agreement(rows):
    stats={}
    mock=[x for x in rows if x["truth"].isdigit()]
    blank=[x for x in rows if x["truth"]=="X"]
    actual=[x for x in rows if x["key"]]
    assert len(mock)==32 and len(blank)==8 and len(actual)==528
    for key in "ab":
        errors=[abs(x[key]-int(x["truth"])) for x in mock if x[key] is not None]
        correct=sum(x<=5 for x in errors)
        no_ink=sum(x[key] is None for x in blank)
        stats[key]=dict(within5=correct,X=no_ink,median_error=median(errors),worst=max(errors),
                        missing=sum(x[key] is None for x in actual),passed=correct>=28 and no_ink>=7)
    paired=[x["diff"] for x in actual if x["diff"] is not None]
    ok=[x["joint"] for x in actual if x["joint"] is not None]
    stats.update(read_by_both=len(paired),median_difference=median(paired),joint=len(ok),
                 rate=len(ok)/len(actual),passed=len(ok)>=.75*len(actual) and all(stats[k]["passed"] for k in "ab"))
    return stats


def assess(folder):
    rows,pairs=votes()
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/"values.csv",rows)
    d=agreement(rows)
    match={r["key"]:r for r in rows if r["key"]}
    known={}
    for p in pairs:
        for k in ("target","control"):
            key=p[k]
            v=int(p[k+"_px"])
            known.setdefault(key,v)
            assert known[key]==v
    assert set(known)==set(match)
    changes=[match[k]["joint"]-v for k,v in known.items() if match[k]["joint"] is not None]
    d.update(delta_at_least_10=sum(abs(x)>=10 for x in changes),mean_change=mean(changes),
             median_change=median(changes))
    estimates=[]
    per=[]
    rng=np.random.default_rng(9380499)
    for who in ("joint","a","b"):
        for role in ("before","end","paragraph"):
            by=defaultdict(list)
            for p in pairs:
                if p["role"]!=role:
                    continue
                a,b=[match[p[k]] for k in ("target","control")]
                if a[who] is None or b[who] is None:
                    continue
                data=(a[who],b[who],known[p["target"]],known[p["control"]])
                by[p["sheet"]].append(data)
                if who=="joint":
                    per.append(dict(**p,card=a["card"],ref_card=b["card"],target_ink=a[who],
                                    control_ink=b[who],diff=a[who]-b[who]))
            means=np.array([np.mean(q,0) for q in by.values()])
            vals=means[:,0]-means[:,1]
            l,h=np.quantile(vals[rng.integers(len(vals),size=(49999,len(vals)))].mean(1),[.005,.995])
            estimates.append(dict(who=who,role=role,n=sum(map(len,by.values())),sheets=len(vals),
                      negative=int((vals<0).sum()),positive=int((vals>0).sum()),target=means[:,0].mean(),
                      control=means[:,1].mean(),delta=vals.mean(),lo99=l,hi99=h,
                      boxes=(means[:,2]-means[:,3]).mean()))
    d["before_and_end_counts"]=bool(estimates[0]["n"]>=60 and estimates[1]["n"]>=45)
    d["same_negative_direction"]=all(x["delta"]<0 for x in estimates if x["role"]!="paragraph")
    save(folder/"effects.csv",estimates)
    save(folder/"pairs.csv",per)
    dump(folder/"quality.json",d)
    print(d)


if __name__=="__main__":
    {"sensitivity":robustness,"ink":assess}[sys.argv[1]](Path(sys.argv[2]))
