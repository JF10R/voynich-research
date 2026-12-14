"""Fixed measurements, local perturbations, repetition on an independent capture, and paired inference."""
from collections import Counter, defaultdict
import math
import sys

import numpy as np
from data89 import scan, create, dump, read, table, digest
from frame import metadata, local, crop, one, measure, OUT, OFF
from register89 import second

M = ("span","height")
ALL = ("mid","left","right","ls","rs","span","height","quality","contrast","junction",
       "bridge","level","foot","length","bar")
MARGIN = math.log(1.10)
PAIRS = OUT/"02-inventaire/pairs.csv"


def val(x,m):
    if isinstance(x,str) or x[m] is None:
        return None
    return float(x[m])


def ratio(x,y,m):
    a,b = val(x,m),val(y,m)
    return a/b if a is not None and b else None


def fmt(x):
    return round(float(x),6) if x is not None else ""


def serialize(z):
    return {"state":z if isinstance(z,str) else "full" if z["height"] else "span",
            **{m:fmt(val(z,m)) for m in ALL}}


def relative(q):
    if not q:
        return dict(n=0)
    v = np.log(np.array(q))
    return dict(n=len(q),median_ratio=fmt(np.exp(np.median(v))),
                median_factor_error=fmt(np.exp(np.median(abs(v)))),
                within_10=fmt(np.mean(abs(v)<=MARGIN)),within_08=fmt(np.mean(abs(v)<=math.log(1.08))),
                above_05=fmt(np.mean(v>math.log(1.05))))


def gates(summary,n=80):
    return (summary["n"]>=n and summary["median_factor_error"]<=1.03 and
            summary["within_08"]>=.80)


def controls(out):
    sites,_ = metadata()
    keys = sorted((k for k,r in sites.items() if "pilot"in r["purpose"]),key=lambda k:sites[k]["image"])
    transforms = {"base":{}, "x10":dict(xscale=1.1), "y10":dict(yscale=1.1),
                  "x20":dict(xscale=1.2), "y20":dict(yscale=1.2), "recenter":dict(dx=6)}
    rows = []
    for k in keys:
        orig = one(k)
        for tag,kw in transforms.items():
            z = one(k,**kw)
            rows.append(dict(id=k,variant=tag,**serialize(z),**{
                m+"_ratio":fmt(ratio(z,orig,m)) for m in M}))
    table(out/"pilot.csv",rows)
    summary = {}
    for m in M:
        summary[m]={}
        for tag,kw in transforms.items():
            if tag=="base":
                continue
            q=[r[m+"_ratio"] for r in rows if r["variant"]==tag and r[m+"_ratio"]!=""]
            target = kw.get({"span":"xscale","height":"yscale"}[m],1.)
            fact=relative([v/target for v in q])
            summary[m][tag]=dict(**relative(q),target=target,normalized=fact,gate=gates(fact))
    summary["repeat"] = repeat(out, ("f8r",))
    summary["bars"] = barcheck({r["id"]:r for r in rows if r["variant"]=="base"})
    dump(out/"controls.json",summary)
    print("10% adjustments",[(m,summary[m][s]["median_ratio"])for m,s in zip(M,("x10","y10"))])
    print("pilot gates",{m:all(d["gate"] for d in summary[m].values())for m in M})


def repeat(out, pages):
    rows=[]
    for pg in pages:
        for k,reg,patches in second(pg):
            info = reg if patches else dict(points="",scale="",err="",matrix="")
            a,b = (measure(*p) for p in patches) if patches else (reg,reg)
            z=dict(id=k,page=pg,status="ok" if patches else reg, **info)
            for name,ans in zip(("yale","psc"),(a,b)):
                z.update({name+"_"+m:v for m,v in serialize(ans).items()})
            z.update({m+"_ratio":fmt(ratio(b,a,m))for m in M})
            rows.append(z)
    table(out/"registered.csv",rows)
    valid = [r for r in rows if r["status"]=="ok"]
    both = [r for r in valid if all(r[t+"_bar"]!=""for t in ("yale","psc"))]
    stats = dict(all=len(rows), aligned=len(valid), bars=len(both),
                 same_bar=sum((r["yale_bar"]>.32)==(r["psc_bar"]>.32) for r in both))
    for m in M:
        stats[m]=relative([r[m+"_ratio"] for r in valid if r[m+"_ratio"]!=""])
        s=stats[m]
        s["gate"] = s["n"]>=12 and s["within_10"]>=.75 and s["median_factor_error"]<=1.05
    return stats


def barcheck(measured):
    sites,_=metadata()
    counts={}
    for v in (0,1):
        rows=[r for k,r in measured.items() if int(sites[k]["inserted"])==v]
        got=[r for r in rows if r["bar"]!=""]
        counts[str(v)]=dict(total=len(rows),available=len(got),
             correct=sum((r["bar"]>.32)==bool(v)for r in got))
    counts["gate"] = all(t["correct"]>=.70*t["total"] for t in counts.values())
    return counts


def images(out):
    sites,obs=metadata()
    keys=sorted((k for k,r in sites.items() if r["pair"]),key=lambda k:sites[k]["image"])
    rows=[]
    sensitive={"base":{},"west":{"dx":-6},"east":{"dx":6},"higher_mask":{"start":36}}
    for k in keys:
        pos=local(k)
        site=sites[k]
        for tag,kw in sensitive.items():
            if tag=="higher_mask" and not isinstance(pos,str) and pos[1][-1]<54:
                z="shorter_mask"
            else:
                z=one(k,**kw)
            rows.append(dict(id=k,pair=site["pair"],variant=tag,**serialize(z)))
        if not isinstance(pos,str):
            pg,param=pos
            pic,top=crop(scan(pg),param)
            z=measure(pic,top)
            alt=pic.copy()
            alt[:OFF+32]=255-pic[:OFF+32]
            t=measure(alt,top)
            assert all(val(z,m)==val(t,m) for m in M)
    table(out/"points.csv",rows)
    base={r["id"]:r for r in rows if r["variant"]=="base"}
    summary=barcheck(base)
    summary["states"] = dict(Counter(r["state"]for r in base.values()))
    dump(out/"bars.json",summary)
    print(summary)


def inference(rows,seed):
    x=defaultdict(list)
    for sheet,z in rows:
        x[sheet].append(z)
    if not x:
        return dict(pairs=0)
    data=np.asarray([np.mean(a)for s,a in sorted(x.items())])
    d=len(data)
    point=float(data.mean())
    result = dict(pairs=len(rows),sheets=d,ratio=fmt(math.exp(point)),positive=int((data>0).sum()),
                  median=fmt(math.exp(float(np.median(data)))))
    if d<3:
        return result
    rng=np.random.default_rng(seed)
    boots=data[rng.integers(0,d,size=(60000,d))].mean(axis=1)
    ci=np.quantile(boots,[.0125,.9875])
    # Parametric claims are avoided. Sign exchangeability is an additional assumption.
    if d<=16:
        signs=2*((np.arange(2**d)[:,None]>>np.arange(d))&1)-1
        p=float((abs((signs*data).mean(axis=1))>=abs(point)-1e-12).mean())
    else:
        c=0
        for j in range(10):
            signs=rng.integers(0,2,(10000,d),dtype=np.int8)*2-1
            c+=int((abs((signs*data).mean(axis=1))>=abs(point)-1e-12).sum())
        p=(c+1)/100001
    leave=(point*d-data)/(d-1)
    return dict(**result,low=fmt(math.exp(ci[0])),high=fmt(math.exp(ci[1])),
                p=fmt(p),p2=fmt(min(1,2*p)),loo_min=fmt(math.exp(leave.min())),loo_max=fmt(math.exp(leave.max())))


def compare(out,points):
    sites,obs=metadata()
    pairs=read(PAIRS)
    by={(r["id"],r["variant"]):r for r in read(points/"points.csv")}
    raw=[]
    for p in pairs:
        a,b=p["left"],p["right"]
        for key in ("base","west","east","higher_mask"):
            x,y=by[a,key],by[b,key]
            t=dict(**p,variant=key,both_bar=int(x["bar"]!="" and y["bar"]!="" and
                           float(x["bar"])>.32 and float(y["bar"])<=.32),
                   same_paragraph_role=int(sites[a]["paragraph"]==sites[b]["paragraph"]),
                   same_suffix=int(sites[a]["suffix"]==sites[b]["suffix"]))
            for m in (*M,"length"):
                d=float(x[m])/float(y[m]) if x[m] and y[m] else None
                t[m]=fmt(d)
                t[m+"_px"]=fmt(d*float(obs[a]["height"])/float(obs[b]["height"])) if d else ""
            t["foot_delta"]=fmt(float(x["foot"])-float(y["foot"])) if x["foot"] and y["foot"] else ""
            raw.append(t)
    table(out/"ratios.csv",raw)
    stats=[]
    fields = [*M,"span_px","height_px","length"]
    subgroups = dict(all=lambda r:True, IT=lambda r:int(r["both_it"]), bar=lambda r:r["both_bar"],
                     paragraph=lambda r:r["same_paragraph_role"],suffix=lambda r:r["same_suffix"],
                     fit=lambda r:r["partition"]=="fit",test=lambda r:r["partition"]=="test",
                     k=lambda r:r["type"]=="k",t=lambda r:r["type"]=="t",
                     one=lambda r:r["hand"]=="1",two=lambda r:r["hand"]=="2",
                     three=lambda r:r["hand"]=="3",five=lambda r:r["hand"]=="5",
                     other_hands=lambda r:r["hand"]!="1")
    for j,metric in enumerate(fields):
        for key in ("base","west","east","higher_mask"):
            for name,keep in subgroups.items():
                if key!="base" and (metric not in M or name!="all"):
                    continue
                rset=[r for r in raw if r["variant"]==key and keep(r)]
                vals=[(r["sheet"],math.log(r[metric])) for r in rset if r[metric]!=""]
                row=inference(vals,89431+len(stats))
                stats.append(dict(measure=metric,window=key,subset=name,total=len(rset),**row))
    table(out/"estimates.csv",stats)
    headline={r["measure"]:r for r in stats if r["window"]=="base" and r["subset"]=="all"}
    dump(out/"summary.json",headline)
    print({k:v for k,v in headline.items() if k in M})


if __name__=="__main__":
    action = sys.argv[1]
    out = create(sys.argv[2])
    if action=="pilot":
        controls(out)
    elif action=="photographs":
        stats=repeat(out,("f93r","f71r"))
        dump(out/"summary.json",stats)
        print(stats)
    elif action=="measure":
        images(out)
    elif action=="compare":
        compare(out, __import__("pathlib").Path(sys.argv[3]))
    else:
        raise ValueError(action)
