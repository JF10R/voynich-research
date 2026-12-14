"""Post-result audit at a constant height using no vertical gallows hint."""
import sys
import math
import numpy as np
from data89 import read, scan, dump, table, create
from frame import OUT, crop, OFF, C, metadata, ink
from evaluate89 import relative, inference, gates, fmt


def fixed(k, affine=None, **kw):
    sites,obs=metadata()
    a=obs[k]
    if not a["height"]:
        return None
    cx,base,slope,h=(float(a[m]) for m in ("cx","base","slope","height"))
    if not 12<=h<=37 or float(a["err"])>.29*h or float(a["extrap"])>10*h:
        return None
    pg=sites[k]["image"]
    # crop() computes a top from the final argument. Supply a constant and discard it.
    pic,_=crop(scan(pg if affine is None else pg+"-psc"),(cx,base,slope,h/24,0),affine,**kw)
    zone,contrast=ink(pic[OFF+32:OFF+45])
    if contrast<14:
        return None
    f=np.minimum(zone,1.).mean(axis=0)
    g=np.convolve(f,[.16,.68,.16],"same")
    peaks=np.flatnonzero((g>=np.roll(g,-1)) & (g>np.roll(g,1)) & (g>.38))
    peaks=peaks[abs(peaks-C)<=42]
    choices=[]
    for i,p in enumerate(peaks):
        for q in peaks[i+1:]:
            if not 8<=q-p<=39 or abs(p+q-2*C)>49:
                continue
            valley=g[p+2:q-1].min()
            if valley>.80*min(g[p],g[q]):
                continue
            z=g[p]+g[q]-.7*valley-.005*abs(p+q-2*C)
            choices.append((z,int(p),int(q)))
    if not choices:
        return None
    _,p,q=max(choices)
    def centroid(x):
        xx=np.arange(x-4,x+5)
        w=np.maximum(0,f[xx]-.20)
        return float(np.sum(xx*w)/w.sum())
    return centroid(q)-centroid(p)


def run(out):
    sites,_=metadata()
    early=[k for k,r in sites.items()if "pilot"in r["purpose"]]
    ref={}
    for path in ("04-pilote","05-photos"):
        for a in read(OUT/path/"registered.csv"):
            if a["matrix"]:
                ref[a["id"]]=np.array(a["matrix"].split(),dtype=float).reshape(2,3)
    variants={"plain":{},"zoom10":{"xscale":1.1},"zoom20":{"xscale":1.2},"shift":{"dx":6}}
    data=[]
    for k in sorted(set(early)|set(ref),key=lambda x:(sites[x]["image"],x)):
        r=dict(id=k,pilot=int(k in early))
        for tag,opts in variants.items():
            r[tag]=fmt(fixed(k,**opts)) if k in early or tag=="plain" else ""
        r["psc"]=fmt(fixed(k,ref[k])) if k in ref else ""
        data.append(r)
    table(out/"pilot.csv",data)
    checks={}
    for name,factor in (("zoom10",1.10),("zoom20",1.20),("shift",1.),("psc",1.)):
        r=[d[name]/d["plain"]/factor for d in data if d[name] and d["plain"] and
           (d["id"].startswith(("f93r.","f71r.")) if name=="psc" else d["pilot"])]
        checks[name]=relative(r)
    status=all(gates(checks[k]) for k in ("zoom10","zoom20","shift"))
    photo=checks["psc"]
    status=bool(status and photo["n"]>=12 and photo["within_10"]>=.75 and photo["median_factor_error"]<=1.05)
    dump(out/"controls.json",dict(checks=checks,passed=status))
    print("controls",status,[(n,r["n"],r["median_factor_error"],r["within_08"]) for n,r in checks.items()])
    if not status:
        return
    raw={k:fixed(k) for k in sorted((k for k,r in sites.items()if r["pair"]),key=lambda x:sites[x]["image"])}
    primary={r["pair"]:r for r in read(OUT/"07-contrastes/ratios.csv") if r["variant"]=="base"}
    rows=[]
    for p in read(OUT/"02-inventaire/pairs.csv"):
        a,b=raw[p["left"]],raw[p["right"]]
        rows.append(dict(pair=p["pair"],sheet=p["sheet"],both=int(p["both_it"]),hand=p["hand"],
                         left=fmt(a),right=fmt(b),ratio=fmt(a/b) if a and b else "",
                         prior=primary[p["pair"]]["span"]))
    table(out/"fixed.csv",rows)
    results={}
    for i,key in enumerate(("all","IT","both","prior_matched","hand1","hand3")):
        data=[]
        for r in rows:
            if not r["ratio"] or key=="IT" and not r["both"]:
                continue
            if key in ("both","prior_matched") and not r["prior"]:
                continue
            if key.startswith("hand") and r["hand"]!=key[-1]:
                continue
            value=r["prior"] if key=="prior_matched" else r["ratio"]
            data.append((r["sheet"],math.log(float(value))))
        results[key]=inference(data,89475+i)
        print(key,results[key].get("pairs"),results[key].get("ratio"),results[key].get("low"),results[key].get("high"))
    dump(out/"result.json",results)


if __name__=="__main__":
    run(create(sys.argv[1]))
