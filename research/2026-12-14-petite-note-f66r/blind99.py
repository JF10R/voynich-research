"""Reconstruct private, blinded image sheets and keys. No shape normalization."""
from corpus99 import *
from PIL import Image,ImageDraw,ImageFont
from collections import defaultdict
from random import Random

def validate():
    src=read(HERE/"sources.csv")
    for row in src:
        file=(YALE if row["folder"]=="YALE_91" else ROOT.parent/row["folder"])/row["file"]
        assert file.stat().st_size==int(row["bytes"])
        assert sha256(file.read_bytes()).hexdigest()==row["sha256"],str(file)
    assert len(src)==112

def pieces():
    a=Image.new("RGB",(768,768))
    for j in range(3):
        for i in range(3):
            with Image.open(OLDER/f"f66r_5_{18+j}_{i}.webp") as tile:
                a.paste(tile,(256*i,256*j))
    groups=defaultdict(list)
    for r in read(HERE/"cards.csv"):
        groups[r["file"]].append(r)
    out={}
    for k,items in groups.items():
        full=a if k=="tiles" else Image.open((YALE if k=="1006192.jpg" else ROOT)/k)
        for row in items:
            x,y,w,h=[int(row[k]) for k in ("x","y","w","h")]
            assert min(x,y,w,h)>=0 and x+w<=full.width and y+h<=full.height
            out[row["id"]]=full.crop((x,y,x+w,y+h)).convert("RGB")
        if full!=a:
            full.close()
    return out

def key(mark):
    order=[r["id"] for r in read(HERE/"cards.csv") if r["id"][0] in ("K",mark)]
    assert len(order)==42
    Random(990830+ord(mark)).shuffle(order)
    return order

def run(outdir):
    validate()
    outdir.mkdir()
    im=pieces()
    for mark in ("A","B"):
        keys=[]
        for i,k in enumerate(key(mark)):
            if i%12==0:
                b=Image.new("RGB",(1080,660),(249,249,248))
                draw=ImageDraw.Draw(b)
            x=(i%4)*270
            y=(i//4%3)*220
            t=im[k]
            scale=min(244/t.width,172/t.height)
            s=t.resize((round(scale*t.width),round(scale*t.height)),Image.Resampling.LANCZOS)
            n="%02d"%(i+1)
            draw.text((x+10,y+5),n,font=ImageFont.load_default(size=19),fill="#222")
            b.paste(s,(x+135-s.width//2,y+123-s.height//2))
            keys.append({"id":n,"card":k})
            if i%12==11 or i==41:
                b.crop((0,0,b.width,440 if i==41 else 660)).save(outdir/f"vue{mark}{1+i//12}.png")
        save(outdir/f"order{mark}.csv",keys)

if __name__=="__main__":
    run(Path(sys.argv[1]))
