"""Controls and power. Does not read a score at any drawing in the target."""
from collections import Counter,defaultdict
from pathlib import Path
from math import log,sqrt
from hashlib import sha256
import sys
import numpy as np
from border92 import (PREV,load,save,dump,referent_voynich,Border,groups,getlines,marker,contrast)


def inventory():
    lines,_,_,herbal=getlines()
    lookup={r["locus"]:(r,w,cut) for r,w,cut in lines}
    rows=[]
    for entry in load(PREV/"images/jonctions/locations.csv"):
        meta,seq,cut=lookup[entry["locus"]]
        i=int(entry["slot"])
        assert (seq[i-1],seq[i])==(entry["left"],entry["right"])
        assert all(entry[k]==v for k,v in meta.items())
        assert (i in cut)==bool(int(entry["gap"]))
        assert entry["sheet"] in herbal
        assert int(entry["first"])==int(i==1) and int(entry["last"])==int(i+1==len(seq))
        category="alone" if i not in cut else "linked" if i-1 in cut or i+1 in cut else "isolated"
        if category=="alone":
            assert i-1 not in cut and i+1 not in cut
        else:
            assert cut[i]=="--"
        rec={k:entry[k] for k in ("key","sheet","page","locus","hand","lang","first","last",
                                    "left","right","image")}
        rec.update(nl=int(entry["left_n"]),nr=int(entry["right_n"]),n_breaks=len(cut),category=category)
        rows.append(rec)
    assert Counter(r["category"] for r in rows)=={"alone":3937,"isolated":255,"linked":56}
    assert len({r["key"] for r in rows})==len(rows)
    return rows,lines


def annotate(r,model,style):
    u,v=(marker(r[k],style) for k in ("left","right"))
    a,b=u[-1],v[0]
    return dict(r,a=a,b=b,I=model.inside[a,b],S=model.space[a,b],word_match=model.has_word(u,v),
                T=model.score(a,b),hit=int(model.score(a,b)>.5))


def internal(lines,model,style):
    for meta,seq,cut in lines:
        for i,w in enumerate(seq):
            if not w or i in cut or i+1 in cut:
                continue
            parts=marker(w,style)
            for j,(a,b) in enumerate(zip(parts,parts[1:]),1):
                score=model.score(a,b)
                yield dict(sheet=meta["sheet"],page=meta["page"],lang=meta["lang"],hand=meta["hand"],
                           locus=meta["locus"],slot=i+1,word=w,nl=j,nr=len(parts)-j,a=a,b=b,
                           word_match=int(parts in model.lexicon),T=score,hit=int(score>.5))


def assess(inside,outside):
    stats={}
    for name,crit in (("all",lambda r:True),("A",lambda r:r["lang"]=="A"),
        ("B",lambda r:r["lang"]=="B"),("unknown",lambda r:not r["word_match"]),
        ("long",lambda r:r["nl"]+r["nr"]>=6)):
        stats[name]=contrast(*([r["T"] for r in data if crit(r)] for data in (inside,outside)))
    stats["pass"]=all(stats[k]["auc"]>=floor for k,floor in
                      (("all",.85),("A",.75),("B",.75),("long",.75)))
    return stats


def cell(x):
    return (x["lang"],min(3,x["nl"]),min(3,x["nr"]))


def references(inside):
    scores=defaultdict(list)
    for r in inside:
        scores[cell(r)].append(r["T"])
    return {k:np.array(v) for k,v in scores.items()}


def strata(rows,scope="all"):
    keys="sheet hand lang nl nr first last".split()
    if scope=="face":
        keys+=["page"]
    by=defaultdict(lambda:[[],[]])
    for r in rows:
        if r["category"]=="linked" or (scope=="one" and r["hand"]!="1"):
            continue
        gap=r["category"]=="isolated"
        if gap and scope=="photo" and r["image"]!="1":
            continue
        by[tuple(r[k] for k in keys)][int(gap)].append(r)
    return [(k[0],regular,treatment) for k,(regular,treatment) in sorted(by.items()) if regular and treatment]


def permute(z,reps,seed):
    rng=np.random.default_rng(seed)
    n=z.shape[-1]
    obs=z.sum(-1)
    signs=rng.choice([-1.,1.],size=(reps,n))
    null=z@signs.T
    return (1+(null>=obs[...,None]-1.e-11).sum(axis=-1))/(1+reps)


def calibrate_power(strat,pool,batch=1000,seed=92133):
    rng=np.random.default_rng(seed)
    sheets=sorted({s for s,_,_ in strat})
    records={}
    for frac in (0.,.10,.25):
        vals=np.zeros((batch,len(sheets)))
        nums=Counter()
        injected=0
        asked=0
        for sheet,ordinary,obs in strat:
            n,m=len(ordinary),len(obs)
            v=np.array([r["T"] for r in ordinary])
            x=rng.choice(v,size=(batch,m))
            y=rng.choice(v,size=(batch,n))
            assert len({cell(r) for r in obs+ordinary})==1
            q=pool.get(cell(obs[0]))
            mask=rng.random((batch,m))<frac
            asked+=int(mask.sum())
            if q is not None:
                x[mask]=rng.choice(q,size=int(mask.sum()))
                injected+=int(mask.sum())
            vals[:,sheets.index(sheet)]+=x.sum(1)-m*y.mean(1)
            nums[sheet]+=m
        vals/=np.array([nums[s] for s in sheets])
        p=permute(vals,4999,seed+1)
        records[str(frac)]=dict(significant=int((p<=.01).sum()),trials=batch,mean=float(vals.mean()),
            attempted=asked,implanted=injected)
    ok=records["0.0"]["significant"]<=.02*batch and records["0.25"]["significant"]>=.8*batch
    return dict(pass_power=bool(ok),sites=sum(nums.values()),sheets=len(sheets),simulations=records,sign_draws=4999)


def eligible(target,pool):
    for r in target:
        q=pool.get(cell(r))
        if r["lang"] in ("A","B") and q is not None and len(q)>=30:
            yield dict(r,q=float((q>.5).mean()),support=len(q))


def bound(x,q,n):
    return np.minimum(1.,(x+sqrt(log(100.)/(2*n)))/q)


def simulate_bound(rows,seed=92129,B=10000):
    by=groups([r["sheet"] for r in rows])
    rates=np.array([r["q"] for r in rows])
    q0=float(np.mean([rates[ix].mean() for ix in by]))
    rng=np.random.default_rng(seed)
    output=[]
    for same in (False,True):
        for f in (0.,.25,.5,1.):
            z=np.zeros(B)
            for ix in by:
                # This is a minimal-positive adversary. Zero positives outside implanted splits.
                uniform=rng.random((B,1 if same else len(ix)))
                z+=(uniform<f*rates[ix]).mean(1)/len(by)
            limit=bound(z,q0,len(by))
            output.append(dict(common_uniform=same,fraction=f,trials=B,
                missed=int((limit<f-1e-12).sum()),mean=float(limit.mean()),
                exclude_half=int((limit<.5).sum()),exclude_all=int((limit<1.).sum())))
    return dict(rows=len(rows),sheets=len(by),q=q0,results=output,
                pass_bound=all(z["missed"]<=.01*B for z in output))


def run(folder):
    folder.mkdir(exist_ok=False,parents=True)
    rows,lines=inventory()
    report={}
    for style in ("group","eva"):
        train,use,avoid=referent_voynich(style)
        model=Border(train)
        out=[annotate(r,model,style) for r in rows if r["category"]=="alone"]
        inside=list(internal(lines,model,style))
        assert not set(use)&{r["sheet"] for r in rows+inside}
        save(folder/(style+"-reference.csv"),model.table())
        report[style]=dict(training=model.meta,used=use,excluded=avoid,control=assess(inside,out))
        if style=="group":
            gaps=[r for r in rows if r["category"]=="isolated"]
            ref=references(inside)
            d=report[style]
            d["bound"]=simulate_bound(list(eligible(gaps,ref)))
            d["power"]=calibrate_power(strata(out+gaps),ref)
            save(folder/"cells.csv",[dict(lang=k[0],nl=k[1],nr=k[2],n=len(v),hits=int((v>.5).sum()),
                  q=float((v>.5).mean()),T=float(v.mean())) for k,v in sorted(ref.items())])
    dump(folder/"report.json",report)
    print(report["group"]["control"],report["group"]["power"])


if __name__=="__main__":
    run(Path(sys.argv[1]))
