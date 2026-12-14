"""A deterministic sample for checking source localization. Do not redistribute scans."""
from pathlib import Path
from random import Random
from hashlib import sha256
import sys
import io
from PIL import Image,ImageDraw,ImageFont
from layout93 import register,data,save,load,locate,HERE


def picks():
    rng=Random(9307)
    seen=set()
    rows=list(locate())
    for k,n in ((1,16),(0,24)):
        options=[r for r in rows if r["obstacle"]==k]
        rng.shuffle(options)
        for r in options:
            if r["page"] not in seen:
                seen.add(r["page"])
                yield r
                n-=1
                if n==0:
                    break
        assert n==0


def sources():
    pages,_=register()
    recs,_=data()
    for i,row in enumerate(picks(),1):
        a,x,r=[recs[row[k]] for k in ("target","X","R")]
        boxes=[a,x,r]
        src=pages[a["image"]]
        left=max(0,min(w["x"] for w in boxes)-48)
        right=min(src["width"],max(w["right"] for w in boxes)+48)
        top=max(0,min(w["y"] for w in boxes)-34)
        bottom=min(src["height"],max(w["bottom"] for w in boxes)+40)
        region=",".join(map(str,(left,top,right-left,bottom-top)))
        yield dict(no=i,target=a["id"],X=x["id"],R=r["id"],oid=src["url"].split("/")[-5],
                   region=region,sha256=src["sha256"],url=src["url"].replace("/full/full/",f"/{region}/full/"))


def run(folder):
    folder.mkdir(exist_ok=False,parents=True)
    save(folder/"photos.csv",list(sources()))


def plates(directory,source,second):
    directory.mkdir(exist_ok=False,parents=True)
    image_dir=HERE.parent/"2026-12-14-manuscrits-apparentes/catalogues"
    lookup={x["catalogue"]:x["item"] for x in load(image_dir/"yale.csv")}
    ww,hh=660,225
    items,_=data()
    for i,rec in enumerate(sources()):
        if i%10==0:
            plate=Image.new("RGB",(ww*2,hh*5),"#162332")
        path=source/(rec["oid"]+".jpg")
        if not path.exists():
            path=second/(lookup[rec["oid"]]+".jpg")
        raw=path.read_bytes()
        assert sha256(raw).hexdigest()==rec["sha256"]
        img=Image.open(io.BytesIO(raw)).convert("RGB")
        l,t,w,h=map(int,rec["region"].split(","))
        bit=img.crop((l,t,l+w,t+h))
        pic=ImageDraw.Draw(bit)
        for code,color in zip(("target","X","R"),("#025bd4","#008145","#bb093a")):
            r=items[rec[code]]
            y=r["bottom"]-t+3 if code=="target" else r["y"]-t-4
            u,v=r["x"]-l,r["right"]-l
            pic.line((u,y,v,y),fill=color,width=4)
            pic.line((u,y-6,u,y+6),fill=color,width=4)
            pic.line((v,y-6,v,y+6),fill=color,width=4)
        bit.thumbnail((ww-46,hh-6))
        x,y=(i%2)*ww,((i%10)//2)*hh
        plate.paste(bit,(x+43,y+(hh-bit.height)//2))
        ImageDraw.Draw(plate).text((x+4,y+92),str(i+1),fill="white",font=ImageFont.load_default(size=22))
        if (i+1)%10==0:
            plate.save(directory/f"detail-{1+i//10}.jpg",quality=93)


if __name__=="__main__":
    if len(sys.argv)==2:
        run(Path(sys.argv[1]))
    else:
        plates(*(Path(x) for x in sys.argv[1:]))
