"""Generate anonymous read-only viewing strips in a temporary directory.
Strip centers use legacy baselines. No pixels are retouched in a real strip."""
import argparse
import io
import random
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from cases91 import population, save

W=211
H=136
CX=274
CY=176
PADDING=50
BG=(18,32,42)
LIGHT=(239,237,208)
AQUA=(70,228,221)


def ruler(strip, label):
    plate=Image.new("RGB",(CX,CY),BG)
    d=ImageDraw.Draw(plate)
    mono=ImageFont.load_default(size=12)
    plate.paste(strip,(PADDING,24))
    d.text((4,4), label, fill=LIGHT,font=ImageFont.load_default(size=14))
    for j in range(0,211,5):
        x=PADDING+j
        size=7 if j%20==0 else 5 if j%10==0 else 2
        c=LIGHT if j%20==0 else (165,192,186)
        d.line((x,23-size,x,23),fill=c)
        d.line((x,160,x,160+size),fill=c)
        if j%20==0:
            d.text((x,7),str(j),fill=LIGHT,anchor="mm",font=mono)
    y=24+H//2
    for z in (y-20,y+20):
        d.line((PADDING-17,z,PADDING-1,z),fill=AQUA,width=2)
        d.line((CX-1,z,PADDING+strip.width,z),fill=AQUA,width=2)
    d.text((17,y),"0",fill=LIGHT,font=mono,anchor="mm")
    d.line((26,y,PADDING-2,y),fill=LIGHT,width=1)
    return plate


def artificial(j):
    rng=np.random.default_rng(913200+j)
    w=int(rng.integers(101,212))
    color=np.array([216,193,165])+rng.integers(-16,15)
    val=color+rng.normal(0.,6.2,(H,w,1))+rng.normal(0,1.6,(H,w,3))
    val+=np.linspace(-5,7,w)[None,:,None]
    pic=Image.fromarray(np.uint8(np.clip(val,0,255)))
    if j>=32:
        return pic,"X"
    mask=Image.new("L",(w,H),0)
    d=ImageDraw.Draw(mask)
    x=int(rng.integers(3,w-28))
    z=int(rng.integers(-23,23))
    width=int(rng.integers(2,6))
    h=int(rng.integers(10,47))
    curve=[(round(x+z*np.sin((v-68)/56)),v)for v in range(H)]
    d.line(curve,fill=255,width=width)
    d.line([(a+h,b)for a,b in curve],fill=255,width=width)
    mat=np.array(mask)
    found=np.flatnonzero(np.any(mat[48:89],axis=0))
    d0=int(found[0])
    shade=np.array([122,91,57]) if j%3 else np.array([71,130,95])
    img=np.where(mat[:,:,None]>0,(val-color)*1.25+shade,val)
    return Image.fromarray(np.uint8(np.clip(img,0,255))),str(d0)


def generate(source,out):
    out.mkdir(exist_ok=False,parents=True)
    rows,files=population()
    wanted={r["oid"]:r for r in files}
    @lru_cache(2)
    def scan(oid):
        blob=(source/(oid+".jpg")).read_bytes()
        m=wanted[oid]
        assert sha256(blob).hexdigest()==m["sha256"]
        im=Image.open(io.BytesIO(blob)).convert("RGB")
        assert im.size==(m["width"],m["height"])
        return im
    cards=[]
    for r in rows:
        if r["status"]!="keep":
            continue
        im=scan(r["oid"])
        x0,x1=r["x0"],r["x1"]
        n=min(x1-x0-5,W)
        for side in (0,1):
            left=x1-n if side else x0
            y=r[f"y{side}"]
            strip=im.crop((left,y-H//2,left+n,y+H//2))
            if side:
                strip=strip.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            cards.append((r["key"],"R" if side else "L","",strip))
    for j in range(40):
        pic,value=artificial(j)
        cards.append(("", "",value,pic))
    random.Random(91530).shuffle(cards)
    ref=[]
    private=out/"hidden"
    private.mkdir()
    path=out/"plates"
    path.mkdir()
    for i,(key,side,value,pic) in enumerate(cards):
        label=f"C{i+1:03d}"
        ref.append(dict(card=label,key=key,side=side,truth=value,width=pic.width,
                        sha256=sha256(pic.tobytes()).hexdigest()))
        if i%20==0:
            stack=Image.new("RGB",(CX*4,CY*5),BG)
        stack.paste(ruler(pic,label),(CX*(i%4),CY*((i%20)//4)))
        if i%20==19 or i+1==len(cards):
            stack.save(path/f"plate-{1+i//20:02d}.png")
    save(private/"key.csv",ref)
    print(len(ref),"cards")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    generate(a.source,a.out)
