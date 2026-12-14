"""Freeze the study population using existing locators. No continuation widths here."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
from hashlib import sha256
import os
import sys
import json
import csv
import gzip
import re

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "2026-12-12-unites-de-lecture"
SOURCE = PREV / "references/allen-2026-11-22/register.json.gz"
sys.path.insert(0, str(PREV/"images"))
from successor import raw_data, tokens


def save(path,rows):
    with path.open("x",encoding="utf8",newline="") as f:
        w = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load(path):
    with path.open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def dump(path, obj):
    with path.open("x", encoding="utf8") as f:
        json.dump(obj,f,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)
        f.write("\n")


@lru_cache(None)
def register():
    b=SOURCE.read_bytes()
    assert sha256(b).hexdigest()=="9db9364fcbf166c7720b25fcb2d1f9fde1e8709529d7fe3dbb989f1a3d61e5ab"
    return json.loads(gzip.decompress(b))


def fields(t):
    loc=t["locus"]
    assert re.fullmatch(r"f[0-9]+[rv][0-9]*\.[0-9]+",loc)
    n=loc.split(".")[0]+"."+str(int(loc.split(".")[1])+1)
    i=int(t["cut"])
    return loc,n,i,(loc+".w"+str(i),loc+".w"+str(i+1),n+".w1")


def quality(t):
    data,m=raw_data()
    l,n,i,indices=fields(t)
    for ed in ("ZL","IT"):
        d=data[ed]
        if n not in d or d[n]["kind"]!="P0" or "<$>" in d[l]["raw"] or "<%>" in d[n]["raw"]:
            return "paragraph"
    if t["wave"]!="--":
        return "weak"
    p,w=register()
    if not all(k in w for k in indices):
        return "missing"
    a,b,d=[w[k] for k in indices]
    if a["image"]!=b["image"] or a["image"]!=d["image"]:
        return "different view"
    if abs(a["ink"][2]-int(t["left_x"]))>40 or abs(b["ink"][0]-int(t["right_x"]))>40:
        return "horizontal"
    if not (20<d["ink"][1]-a["ink"][1]<220 and d["ink"][0]<a["ink"][2]):
        return "vertical"
    if i!=min(tokens(data["ZL"][l]["raw"],"strict")[1]):
        return "later"
    return "keep"


def population():
    master = load(PREV/"images/coupures/all.csv")
    rows=[]
    files={}
    for t in sorted(master,key=lambda q:q["key"]):
        status=quality(t)
        r={k:t[k] for k in ("key","page","sheet","hand","currier","locus","cut","other_breaks","both")}
        r.update(status=status,image="",oid="",x0="",x1="",y0="",y1="")
        if status=="keep":
            p,w=register()
            l,n,i,(a,b,d)=fields(t)
            page=w[a]["image"]
            meta=p[page]
            oid=meta["url"].split("/")[-5]
            files[oid]=dict(oid=oid,sha256=meta["sha256"],width=meta["width"],height=meta["height"],url=meta["url"])
            x0,x1=w[a]["ink"][2],w[b]["ink"][0]
            # The two legacy centers are rounded down at their mean.
            y0=int(t["y"])-int(t["dy"])//2
            y1=y0+int(t["dy"])
            assert y0>66 and y1>66
            r.update(image=page,oid=oid,x0=x0,x1=x1,y0=y0,y1=y1)
        rows.append(r)
    assert len(rows)==349 and sum(r["status"]=="keep" for r in rows)==168
    return rows,[files[k] for k in sorted(files)]


def run(out):
    out.mkdir(exist_ok=False,parents=True)
    records,files=population()
    save(out/"sites.csv",records)
    save(out/"images.csv",files)
    chosen=[r for r in records if r["status"]=="keep"]
    assert len({r["locus"] for r in chosen})==len(chosen)
    stats=dict(exclusions=Counter(r["status"] for r in records),scans=len(files),
               sheets=len({r["sheet"] for r in chosen}),pages=len({r["page"] for r in chosen}),
               min_gap=min(r["x1"]-r["x0"] for r in chosen))
    dump(out/"counts.json",stats)
    print(stats)


if __name__=="__main__":
    run(Path(sys.argv[1]))
