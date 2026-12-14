"""Viewability of pre-specified extremes. Links describe exact source rectangles."""
import os
from pathlib import Path
from hashlib import sha256
from PIL import Image,ImageDraw
from layout93 import HERE,load,save,register,data,idword
import io
import sys


def windows():
    pics,_=register()
    records,_=data()
    for i,r in enumerate(load(HERE/"resultats/06-pressure/examples.csv"),1):
        for role in ("target","reference"):
            x=records[r[role]]
            p=pics[x["image"]]
            a=records[idword(x["loc"],x["j"]-2)] if r["metric"]=="gap" else x
            l=max(0,a["x"]-75)
            t=max(0,x["y"]-55)
            u=min(p["width"],x["right"]+146)
            b=min(p["height"],x["bottom"]+57)
            region=f"{l},{t},{u-l},{b-t}"
            yield dict(no=i,which=role,id=x["id"],word=x["word"],oid=p["url"].split("/")[-5],n=r["n"],
                    region=region,url=p["url"].replace("/full/full/",f"/{region}/full/"),
                    sha256=p["sha256"])


def scan(info):
    name=info["oid"]+".jpg"
    path=Path(os.environ["YALE_91"])/name
    if not path.exists():
        lookup={x["catalogue"]:x["item"] for x in load(
            HERE.parent/"2026-12-14-manuscrits-apparentes/catalogues/yale.csv")}
        path=Path(os.environ["VOYNICH_90"])/(lookup[info["oid"]]+".jpg")
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==info["sha256"]
    return Image.open(io.BytesIO(raw)).convert("RGB")


def display(folder):
    folder.mkdir(parents=True,exist_ok=False)
    for i,x in enumerate(windows()):
        if i%8==0:
            plate=Image.new("RGB",(1480,880),"#152532")
        pic=scan(x)
        l,t,w,h=map(int,x["region"].split(","))
        bit=pic.crop((l,t,l+w,t+h))
        bit.thumbnail((732,198))
        a,b=i%2*740,(i%8)//2*220
        plate.paste(bit,(a,b+19))
        ImageDraw.Draw(plate).text((a+10,b+3),f'{x["no"]}. {x["id"]}  {x["word"]}',fill="white")
        if i%8==7:
            plate.save(folder/f"examples-{1+i//8}.jpg",quality=95)


if __name__=="__main__":
    path=Path(sys.argv[1])
    if path.suffix==".csv":
        save(path,list(windows()))
    else:
        display(path)
