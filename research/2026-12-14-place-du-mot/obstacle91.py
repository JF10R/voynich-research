"""Relate each blank to two measured continuation widths, with family and page controls."""
from collections import defaultdict
from statistics import median
from pathlib import Path
import sys
from cases91 import register,raw_data,tokens,fields,population,save,dump
from agreement91 import read
from stats91 import Design,paired,packing


def local_spacing():
    p,w=register()
    d,_=raw_data()
    spacings=defaultdict(list)
    for loc,r in d["ZL"].items():
        if r["kind"]!="P0":
            continue
        seq,obs=tokens(r["raw"],"join")
        for i in range(1,len(seq)):
            if i in obs:
                continue
            a,b=w.get(f"{loc}.w{i}"),w.get(f"{loc}.w{i+1}")
            if a and b and a["image"]==b["image"]:
                spacings[r["page"]].append(b["ink"][0]-a["ink"][2])
    return spacings


def inventory():
    data,_=raw_data()
    p,w=register()
    cards=defaultdict(dict)
    for r in read():
        if r["key"]:
            cards[r["key"]][r["side"]]=r
    gaps=local_spacing()
    rows=[]
    for t in population()[0]:
        if t["status"]!="keep":
            continue
        l,n,i,locs=fields(t)
        a,h,v=[w[q] for q in locs]
        pair=cards[t["key"]]
        x,y=pair["L"],pair["R"]
        agrees=True
        for loc,j,z in zip((l,l,n),(i,i+1,1),(a,h,v)):
            u1,u2=[tokens(data[ed][loc]["raw"],"strict") for ed in ("IT","ZL")]
            if len(u1[0])!=len(u2[0]) or u1[1]!=u2[1] or not u1[0][j-1] or u1[0][j-1]!=u2[0][j-1] or u1[0][j-1]!=z["eva"]:
                agrees=False
        space=gaps[t["page"]]
        assert len(space)>0
        vals=dict(t,card_D=x["card"],card_E=y["card"],D=x["value"],E=y["value"],
                  upper=None if x["value"] is None else max(x["a"],x["b"]),
                  Da=x["a"],Db=x["b"],Ea=y["a"],Eb=y["b"],
                  spacing_n=len(space),space=median(space),align=int(agrees))
        for key,loc,word in zip(("last","H","V"),locs,(a,h,v)):
            vals[key]=word["ink"][2]-word["ink"][0]
            assert vals[key]>0
            vals[key+"_id"]=loc
            vals[key+"_eva"]=word["eva"]
            vals[key+"_box"]=" ".join(map(str,word["ink"]))
            vals[key+"_trust"]=word["trust"]
        rows.append(vals)
    return rows


def select(rows,kind):
    if kind in "ab":
        return [dict(r,D=r["D"+kind],E=r["E"+kind]) for r in rows]
    if kind=="single":
        return [r for r in rows if int(r["other_breaks"])==0]
    if kind=="text":
        return [r for r in rows if r["align"]]
    if kind=="stem":
        return [r for r in rows if r["both"]=="T"]
    if kind=="attributed1":
        return [r for r in rows if r["hand"]=="1"]
    if kind=="full":
        return rows
    raise ValueError(kind)


def calibrate(out):
    rows=inventory()
    left=[r for r in rows if r["D"] is not None]
    des=Design(left)
    sim=des.simulated()
    tests=sim["results"]
    n=sim["simulations"]
    criteria=tests["H"]["H"]>=.8*n and tests["V"]["V"]>=.8*n and tests["null"]["abstain"]>=.98*n
    sim.update(ok=criteria,n=len(left),informative=sum(len(g) for g in des.pages),pages=len(des.pages),
               sheets=len(des.sheets))
    out.mkdir(exist_ok=False,parents=True)
    dump(out/"simulations.json",sim)
    print(sim)


def run(out):
    rows=inventory()
    out.mkdir(exist_ok=False,parents=True)
    save(out/"observations.csv",rows)
    effects,assocs=[],[]
    for key in ("full","a","b","single","text","stem","attributed1"):
        selected=select(rows,key)
        valid=[r for r in selected if r["D"] is not None]
        both=[r for r in valid if r["E"] is not None]
        effect=paired(both)
        l,h=effect.pop("interval99")
        effects.append(dict(sample=key,**effect,low=l,high=h))
        assocs.append(dict(sample=key,**Design(valid).measured()))
    save(out/"margins.csv",effects)
    save(out/"associations.csv",assocs)
    answers={k:packing(rows,k) for k in ("H","V")}
    dump(out/"packing.json",answers)
    print(effects[0],assocs[0],answers,sep="\n")
    examples=[]
    for x,y,n in (("D","H",3),("D","V",3),("D","E",1),("E","D",1)):
        t=[r for r in rows if r[x] is not None and r[y] is not None]
        for r in sorted(t,key=lambda r:r[y]-r[x])[:n]:
            examples.append(dict(order=x+"-"+y,key=r["key"],excess=r[x]-r[y],oid=r["oid"],
                            before=r["last_eva"],horizontal=r["H_eva"],vertical=r["V_eva"],
                            first=r["D"],second=r["E"],H=r["H"],V=r["V"],space=r["space"]))
    save(out/"selected.csv",examples)


if __name__=="__main__":
    action={"calibrate":calibrate,"run":run}[sys.argv[1]]
    action(Path(sys.argv[2]))
