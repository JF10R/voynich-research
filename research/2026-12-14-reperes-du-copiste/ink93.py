"""Anonymous native-pixel strips through the spaces before final and ordinary groups."""
from random import Random
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import os
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from layout93 import data,HERE,raw_data,register,idword,save,load,dump
from pressure93 import compare
from extremes93 import scan

WIDTH,HEIGHT=131,85
CARD=(340,224)
SHADE="#192839"


def okay(t,threshold=77):
    return not any("<!" in raw_data()[0][k][t["loc"]]["raw"] for k in ("ZL","IT")) and all(
        1<=t[key]<=threshold for key in ("physical","earlier"))


def samples():
    rng=Random(930876)
    results=[]
    for mode in ("before","end","paragraph"):
        by=defaultdict(list)
        for a,options in compare("gap",mode):
            ref=[t for t in options if okay(t)]
            if okay(a) and ref:
                by[a["sheet"]].append((a,ref))
        for sheet,pairs in sorted(by.items()):
            chosen=pairs if mode=="before" else rng.sample(pairs,min(len(pairs),2))
            for a,ref in chosen:
                r=rng.choice(ref)
                results.append(dict(role=mode,sheet=sheet,target=a["id"],control=r["id"],
                                    target_px=a["physical"],control_px=r["physical"]))
    assert len(results)==280
    return results


def locate_cards():
    pairs=samples()
    records,_=data()
    pics,_=register()
    rng=Random(930877)
    real=[]
    for key in sorted({row[k] for row in pairs for k in ("target","control")}):
        c=records[key]
        b=records[idword(c["loc"],c["j"]-1)]
        pic=pics[c["image"]]
        cx=(b["right"]+c["x"])//2
        def body(r):
            # Bound the impact of tall near-vertical strokes on the body estimate.
            return max((r["y"]+r["bottom"])//2,r["bottom"]-38)
        cy=(body(b)+body(c))//2
        l=cx-WIDTH//2
        t=cy-HEIGHT//2
        assert l>=0 and t>=0 and l+WIDTH<=pic["width"] and t+HEIGHT<=pic["height"]
        real.append(dict(key=key,oid=pic["url"].split("/")[-5],left=l,top=t,mirror=rng.randrange(2),
              sha256=pic["sha256"],url=pic["url"].replace("/full/full/",f"/{l},{t},{WIDTH},{HEIGHT}/full/")))
    return pairs,real


def controls(index):
    rng=np.random.default_rng(930870+index)
    skin=np.array([216,193,168])+rng.integers(-17,18)
    background=skin+rng.normal(0.,7.,(HEIGHT,WIDTH,1))+rng.normal(0.,1.,(HEIGHT,WIDTH,3))
    im=Image.fromarray(np.uint8(np.clip(background,0,255)))
    if index>=32:
        return im,"X"
    mask=Image.new("L",im.size,0)
    d=ImageDraw.Draw(mask)
    gap=int(rng.integers(8,66))
    center=WIDTH//2
    for direction in (-1,1):
        start=center+direction*(gap//2+2)
        mid=HEIGHT//2+int(rng.integers(-8,8))
        pen=int(rng.integers(3,6))
        extent=int(rng.integers(10,23))
        l,r=sorted((start,start+direction*extent))
        d.ellipse((l,mid-15,r,mid+14),outline=255,width=pen)
        d.line((r if direction>0 else l,mid,r+28 if direction>0 else l-28,mid-6),fill=255,width=pen)
    flags=np.any(np.asarray(mask)[24:61]>0,axis=0)
    h=np.flatnonzero(flags)
    actual=int(h[h>center].min()-h[h<center].max()-1)
    assert not flags[center]
    im.paste((112,82,59),mask=mask)
    return im,actual


def render(tile,label):
    pic=Image.new("RGB",CARD,SHADE)
    draw=ImageDraw.Draw(pic)
    left=38
    top=26
    pic.paste(tile.resize((WIDTH*2,HEIGHT*2),Image.Resampling.NEAREST),(left,top))
    for j in range(0,131,5):
        x=left+2*j
        n=7 if j%10==0 else 4
        for side in (-1,1):
            y=top-1 if side==-1 else top+2*HEIGHT
            draw.line((x,y,x,y+side*n),fill="#dde2e4")
            if j%10==0:
                draw.text((x,y+side*15),str(j),font=ImageFont.load_default(size=11),
                          fill="white",anchor="mm")
    for y in (top+48,top+122):
        draw.line((left-26,y,left-1,y),fill="#4ee6cb",width=2)
        draw.line((left+2*WIDTH,y,left+2*WIDTH+25,y),fill="#4ee6cb",width=2)
    draw.text((18,top+85),label,font=ImageFont.load_default(size=13),fill="white",anchor="mm")
    draw.text((319,top+85),label,font=ImageFont.load_default(size=13),fill="white",anchor="mm")
    return pic


def run(folder,plates):
    folder.mkdir(parents=True,exist_ok=False)
    plates.mkdir(parents=True,exist_ok=False)
    pairs,real=locate_cards()
    save(folder/"pairs.csv",pairs)
    by=defaultdict(list)
    for r in real:
        by[r["oid"]].append(r)
    pieces=[]
    for oid,batch in sorted(by.items()):
        photo=scan(batch[0])
        for r in batch:
            l,t=r["left"],r["top"]
            tile=photo.crop((l,t,l+WIDTH,t+HEIGHT))
            if r["mirror"]:
                tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            pieces.append((r,tile,""))
    blank=dict.fromkeys(real[0],"")
    for i in range(40):
        tile,truth=controls(i)
        pieces.append((blank.copy(),tile,truth))
    Random(930878).shuffle(pieces)
    keys=[]
    for i,(r,tile,truth) in enumerate(pieces):
        num=str(i+1).zfill(3)
        keys.append(dict(card=num,**r,truth=truth,pixels=sha256(tile.tobytes()).hexdigest()))
        j=i%24
        if not j:
            plate=Image.new("RGB",(CARD[0]*4,CARD[1]*6),SHADE)
        plate.paste(render(tile,num),(j%4*CARD[0],j//4*CARD[1]))
        if j==23 or i+1==len(pieces):
            plate.save(plates/f"page-{i//24+1:02d}.png")
    save(folder/"cards.csv",keys)
    print(len(real),len(pieces),len(by))


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
