"""Stress the top hint and scale the horizontal distance of the visual reviewers' landmarks."""
from collections import Counter
from pathlib import Path
import random
import math
import sys

from PIL import Image,ImageDraw,ImageFont

from data89 import HOME, scan, table, read, create, dump
from frame import OUT, local, crop, metadata, measure
from evaluate89 import inference, relative, ratio, val, fmt
from visual import card


def hints(out):
    sites,_=metadata()
    keys=sorted([k for k,v in sites.items() if v["pair"] or "pilot" in v["purpose"]],
                key=lambda k:sites[k]["image"])
    results={}
    traces=[]
    for k in keys:
        where=local(k)
        if type(where)==str:
            continue
        pg,param=where
        pic,top=crop(scan(pg),param)
        values={}
        for z in (-6,0,6):
            values[z]=measure(pic,top+z) if 49<=top+z<=116 else "outside"
        if "pilot" in sites[k]["purpose"]:
            other,_=crop(scan(pg),param,yscale=1.1)
            values["blind_y10"]=measure(other,top)
        for hint,ans in values.items():
            traces.append(dict(id=k,part="pair" if sites[k]["pair"] else "pilot",offset=hint,
                span=fmt(val(ans,"span")),height=fmt(val(ans,"height")),
                span_ratio=fmt(ratio(ans,values[0],"span")),height_ratio=fmt(ratio(ans,values[0],"height"))))
        results[k]=values
    table(out/"altered.csv",traces)
    summary={}
    for m in ("span","height"):
        pilot={}
        for z in (-6,6,"blind_y10"):
            q=[v[m+"_ratio"]for v in traces if v["part"]=="pilot"and v["offset"]==z and v[m+"_ratio"]!=""]
            pilot[z if isinstance(z,str)else str(z)]=relative(q)
        tests={}
        for a,b in ((-6,-6),(6,6),(-6,6),(6,-6)):
            ys=[]
            for r in read(OUT/"02-inventaire/pairs.csv"):
                i,j=r["left"],r["right"]
                if i not in results or j not in results:
                    continue
                z=ratio(results[i][a],results[j][b],m)
                if z:
                    ys.append((r["sheet"],math.log(z)))
            tests[f"{a}/{b}"]=inference(ys,89203+len(tests))
        summary[m]=dict(pilot=pilot,sensitivity=tests)
        print(m,"blind +10",pilot["blind_y10"],{k:(t["ratio"],t["pairs"])for k,t in tests.items()})
    dump(out/"summary.json",summary)


def width_cards(temp,out):
    excluded={r["id"]for r in read(OUT/"08-relecture/key.csv")}
    pool={r["id"]:r for r in read(OUT/"06-mesures/points.csv") if r["variant"]=="base" and
          r["span"] and r["id"] not in excluded}
    rng=random.Random(89142)
    chosen=rng.sample(sorted(pool),60)
    factors=[1.]*20 + [1.1,1/1.1]*10 + [1.4,1/1.4]*10
    rng.shuffle(factors)
    keys=[dict(code=f"{i+1:02}",id=k,factor=f) for i,(k,f) in enumerate(zip(chosen,factors))]
    canvases=[Image.new("RGB",(1200,936),(244,244,244))for _ in range(4)]
    for i,r in sorted(enumerate(keys),key=lambda p:metadata()[0][p[1]["id"]]["image"]):
        k=r["id"]
        p=pool[k].copy()
        a,b=float(p["left"]),float(p["right"])
        p["left"]=(a+b)/2-(b-a)*r["factor"]/2
        p["right"]=(a+b)/2+(b-a)*r["factor"]/2
        p["height"]=""
        im=card(k,p,0,0)
        x=300*(i%4)
        y=234*(i%16//4)
        s=canvases[i//16]
        s.paste(im.resize((294,207)),(x+3,y+24))
        ImageDraw.Draw(s).text((x+12,y+2),r["code"],fill="black",font=ImageFont.load_default(size=17))
    for i,s in enumerate(canvases):
        if i==3:
            s=s.crop((0,0,1200,702))
        s.save(temp/f"p{i+1}.png")
    table(out/"key.csv",keys)


def grade(out):
    grades={}
    for j in ("V","W"):
        marks="".join((HOME/f"votes/{j}.txt").read_text().split())
        assert len(marks)==60 and set(marks)<=set("10?")
        counts=Counter()
        for r,v in zip(read(OUT/"12-espacement/key.csv"),marks,strict=True):
            f=float(r["factor"])
            name=str(round(max(f,1/f),2))
            counts[name+":"+v]+=1
        grades[j]=dict(counts)
    print(grades)
    dump(out/"grades.json",grades)


if __name__=="__main__":
    action=sys.argv[1]
    dest=create(sys.argv[2])
    if action=="cards":
        width_cards(create(sys.argv[3]),dest)
    elif action=="hints":
        hints(dest)
    elif action=="grade":
        grade(dest)
    else:
        raise ValueError(action)
