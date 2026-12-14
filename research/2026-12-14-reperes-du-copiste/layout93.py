"""Locate physically competing prior words. No lexical comparison of the three words."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import re
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path[:0]=[str(BASE/"2026-12-14-autour-des-tiges"),str(BASE/"2026-12-14-place-du-mot")]
from cases91 import register,save,load,dump,raw_data,tokens
from border92 import text_lines,words,marker


def idword(loc,j):
    return f"{loc}.w{j}"


@lru_cache(None)
def data():
    pics,w=register()
    data,pg=raw_data()
    rows={}
    structures={}
    for loc,page,sh,seq,cut,p in text_lines():
        if not re.fullmatch(r"f\d+[rv]\d*\.\d+",loc):
            continue
        txt=[data[k][loc]["raw"] for k in ("IT","ZL")]
        image=[]
        for j,a in enumerate(seq,1):
            v=w.get(idword(loc,j))
            if v is None:
                continue
            good=bool(a) and a==v["eva"]
            b=v["ink"]
            eligible=bool(good and len(words(a))>=2 and 1<j<len(seq) and j-1 not in cut and j not in cut)
            row=dict(id=idword(loc,j),loc=loc,page=page,sheet=sh,section=p.get("I","?"),
                     hand=p.get("H","?"),lang=p.get("L","?"),j=j,nwords=len(seq),gap=int(bool(cut)),
                     before=int(j in cut),after=int(j-1 in cut),word=a if good else "",
                     length=len(words(a)) if good else 0,eligible=int(eligible),trust=v["trust"],
                     image=v["image"],x=b[0],y=b[1],right=b[2],bottom=b[3],width=b[2]-b[0])
            rows[row["id"]]=row
            image.append(row)
        full=(len(image)==len(seq) and all(u["x"]<v["x"] and u["image"]==v["image"]
                                          for u,v in zip(image,image[1:])))
        structures[loc]=dict(items=image,full=full,start=any("<%>" in s for s in txt),
                             end=any("<$>" in s for s in txt))
    return rows,structures


def adjacent(loc,lag):
    rows,lines=data()
    p,l=loc.split(".")
    prev=[p+"."+str(int(l)-u) for u in range(lag+1)]
    if any(x not in lines for x in prev):
        return None
    if any(lines[v]["start"] or lines[u]["end"] for v,u in zip(prev,prev[1:])):
        return None
    return lines[prev[-1]]


def candidates():
    items,lines=data()
    base=defaultdict(list)
    for a in items.values():
        if a["eligible"]:
            base[a["page"],a["length"]].append(a)
    return base


def locate(lag=1):
    items,lines=data()
    base=candidates()
    counts=Counter()
    for a in items.values():
        if not a["eligible"] or a["sheet"]=="G4":
            continue
        prev=adjacent(a["loc"],lag)
        if not prev or not prev["full"] or len(prev["items"])<a["j"]:
            continue
        top=prev["items"]
        r=top[a["j"]-1]
        close=sorted(top,key=lambda u:abs(a["x"]-u["x"]))
        if len(close)<2:
            continue
        x=close[0]
        if not r["eligible"] or not x["eligible"] or r["id"]==x["id"]:
            continue
        if a["image"]!=x["image"] or x["image"]!=r["image"]:
            continue
        margin=abs(a["x"]-close[1]["x"])-abs(a["x"]-x["x"])
        dist=abs(a["x"]-x["x"])
        if margin<20 or dist>100:
            continue
        if not all(20*lag<a["y"]-v["y"]<210*lag for v in (x,r)):
            continue
        peers=[z["id"] for z in base[a["page"],a["length"]] if z["loc"] not in (a["loc"],x["loc"])]
        if len(peers)<3:
            continue
        yield dict(target=a["id"],X=x["id"],R=r["id"],sheet=a["sheet"],page=a["page"],
                   section=a["section"],hand=a["hand"],lang=a["lang"],obstacle=max(a["gap"],x["gap"]),
                   j=a["j"],dx=dist,margin=margin,X_minus_R=x["j"]-r["j"],n=a["length"],
                   nX=x["length"],nR=r["length"],controls=len(peers),pool=" ".join(peers))


def stats(rows):
    return dict(n=len(rows),pages=len({r["page"] for r in rows}),sheets=len({r["sheet"] for r in rows}),
          near=sum(max(abs(r["nX"]-r["n"]),abs(r["nR"]-r["n"]))<=1 for r in rows),
          same=sum(r["nX"]==r["nR"] for r in rows),
          hands=Counter(r["hand"] for r in rows),sections=Counter(r["section"] for r in rows))


def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    items,lines=data()
    metrics={}
    for lag in (1,3):
        rows=list(locate(lag))
        save(folder/f"prior-{lag}.csv",rows)
        metrics[lag]=dict(all=stats(rows),with_obstacle=stats([r for r in rows if r["obstacle"]]),
                          high=stats([r for r in rows if all(items[r[key]]["trust"]!="auto-placed"
                                                    for key in ("target","X","R"))]))
    dump(folder/"counts.json",metrics)
    print(metrics)


if __name__=="__main__":
    run(Path(sys.argv[1]))
