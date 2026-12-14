"""Fixed upper-only review sheets for a post-measurement audit. No decisions on exclusions."""
from collections import Counter
from pathlib import Path
import math
import random
import sys

import numpy as np
from PIL import Image,ImageDraw
from data89 import scan, read, table, create, dump
from frame import C, OFF, OUT, crop, local, metadata


def cases():
    rng=random.Random(89093)
    pairs=[r for r in read(OUT/"07-contrastes/ratios.csv") if r["variant"]=="base" and r["span"]]
    extremes=sorted(pairs,key=lambda r:-abs(math.log(float(r["span"]))))[:10]
    rest=[r for r in pairs if r not in extremes]
    rand=rng.sample(rest,24)
    pts={r["id"]:r for r in read(OUT/"06-mesures/points.csv") if r["variant"]=="base" and r["span"]}
    rows=[]
    for tag,subset in (("challenge",extremes),("random",rand)):
        for p in subset:
            for i in ("left","right"):
                rows.append(dict(id=p[i],kind=tag,xoff=0,yoff=0))
    used={r["id"]for r in rows}
    fresh=[k for k in pts if k not in used and pts[k]["height"]]
    for i,k in enumerate(rng.sample(fresh,32)):
        d=rng.choice([-1,1])
        if i>=16 and float(pts[k]["height"])<49:
            d=1
        rows.append(dict(id=k,kind="planted",xoff=d*9 if i<16 else 0,yoff=d*12 if i>=16 else 0))
    rng.shuffle(rows)
    assert len(set(x["id"]for x in rows))==100
    return [dict(code=f"{i:03}",**r)for i,r in enumerate(rows,1)],pts


def card(k,q,xoff,yoff):
    pg,param=local(k)
    pic,top=crop(scan(pg),param)
    high=pic[OFF+32:OFF+124][::-1]
    dark,white=np.percentile(high,[2,88])
    hi=np.clip((high.astype(float)-dark)/(white-dark)*207+30,0,255).astype(np.uint8)
    # Center on the location hint, independent of injected annotation errors.
    im=Image.fromarray(hi).resize((393,276),Image.Resampling.BICUBIC).convert("RGB")
    d=ImageDraw.Draw(im)
    a,b,h,ls,rs=(float(q[m])for m in ("left","right","mid","ls","rs"))
    def point(x,y,c):
        x=round((C+x)*3+1)
        y=round((123-y)*3+1)
        d.ellipse((x-5,y-5,x+5,y+5),outline=c,width=2)
        d.point((x,y),fill=c)
    for x in (a,b):
        point(x+xoff,h,(0,240,255))
    if q["height"]:
        y=float(q["height"])
        point((a+b+(y-h)*(ls+rs))/2,y+yoff,(255,50,40))
    return im


def make(folder,public):
    from PIL import ImageFont
    rows,pts=cases()
    canvases=[Image.new("RGB",(4*300,4*234),(245,245,245)) for _ in range(7)]
    for i,item in sorted(enumerate(rows),key=lambda q:metadata()[0][q[1]["id"]]["image"]):
        k=item["id"]
        im=card(k,pts[k],item["xoff"],item["yoff"])
        x=300*(i%4); y=234*(i%16//4)
        sheet=canvases[i//16]
        sheet.paste(im.resize((294,207)),(x+3,y+24))
        ImageDraw.Draw(sheet).text((x+12,y+2),item["code"],fill="black",font=ImageFont.load_default(size=17))
    for j,s in enumerate(canvases):
        if j==6:
            s=s.crop((0,0,s.width,234))
        s.save(folder/f"lot{j+1}.png")
    table(public/"key.csv",rows)


if __name__=="__main__":
    make(create(sys.argv[1]), create(sys.argv[2]))
