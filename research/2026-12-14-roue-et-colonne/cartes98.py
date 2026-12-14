"""Make private inspection grids from Yale images. No OCR and no automatic correction."""
from pathlib import Path
import os
import csv
import hashlib
import sys
import json
import numpy as np
import cv2
import random

HASHES = {
    "1006187.jpg":"2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c",
    "1006192.jpg":"47d6a239bb7dbdc8d5e1a2238f2e10cf533d8abb409338017761bd3aed0a7554",
    "f57v_prstence.tsv":"088b918df8a0a8dd312e17e47ab0fc564da99734042d6eb13bf8487f9fce3220",
    "f66r_sloupce.tsv":"7f3ddea70b856be882484eaebda2922d218065988f04a7509efa3c7db32f6074"
}

def read(name):
    root=Path(os.environ["YALE_91" if name=="1006192.jpg" else "PLACE_91"])
    p=root/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==HASHES[name]
    if name.endswith("tsv"):
        return list(csv.DictReader(p.read_text().splitlines(),delimiter="\t"))
    return cv2.imread(str(p))

def strip(a,lo,hi):
    r=np.arange(985,858,-1)[:,None]
    ang=np.radians(np.arange(lo-.45,lo+(hi-lo)%360+.45,1/16.1))
    x=np.rint(1728+r*np.sin(ang)).astype(int)
    y=np.rint(1459-r*np.cos(ang)).astype(int)
    return a[y,x]

def sheet(rows,name,size,scale,cols):
    heights,widths=size
    pic=np.full((((len(rows)+cols-1)//cols)*heights,cols*widths,3),255,dtype=np.uint8)
    for j,(label,a) in enumerate(rows):
        y=heights*(j//cols)
        x=widths*(j%cols)
        cv2.putText(pic,label,(x+5,y+18),cv2.FONT_HERSHEY_SIMPLEX,.58,(50,50,50),1,cv2.LINE_AA)
        b=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_LINEAR)
        yy=y+(heights-b.shape[0]+21)//2
        xx=x+(widths-b.shape[1])//2
        assert xx>=x and yy>=y+19
        pic[yy:yy+b.shape[0],xx:xx+b.shape[1]]=b
    assert cv2.imwrite(str(name),pic)

def tiles():
    w=read("1006187.jpg")
    c=read("1006192.jpg")
    arcs=[x for x in read("f57v_prstence.tsv") if x["prstenec"]=="2"]
    signs=[x for x in read("f66r_sloupce.tsv") if x["druh"]=="znak"]
    assert len(arcs)==68 and len(signs)==34
    pieces={}
    for i,row in enumerate(arcs):
        a=strip(w,float(row["uhel_zacatku"]),float(row["uhel_konce"]))
        pieces["R%d.%02d"%(i//17+1,i%17+1)]=a
    for i,row in enumerate(signs):
        # Centre on the visible column. C11 includes the high stroke on its right.
        x=(275,280,284,285,286,289,301,300,306,310,332,300,310,302,307,304,307,
           310,325,323,333,334,346,346,350,351,361,362,357,357,353,357,351,346)[i]
        lo,hi=int(row["y_horni"]),int(row["y_dolni"])
        half=49 if i==10 else 41
        pieces["C%02d"%(i+1)]=c[lo-3:hi+3,x-half:x+half]
    return pieces

def blind(pieces,dest,key):
    rng=random.Random(981733+key)
    refs=list(range(1,18))
    rng.shuffle(refs)
    bank=[]
    test=[]
    mapping={}
    for label,j in zip("ABCDEFGHIJKLMNOPQ",refs):
        row=[(i,pieces["R%d.%02d"%(i,j)]) for i in [1,2,3,4]]
        rng.shuffle(row)
        if key==2 and j==10:
            row=[(i,a[:,:(53,52,51,57)[i-1]]) for i,a in row]
        mapping[label]=j
        for i,a in row[:-1]:
            bank.append((label,a))
        test.append(("R%d.%02d"%(row[-1][0],j),row[-1][1]))
    test.extend((k,v) for k,v in pieces.items() if k.startswith("C"))
    rng.shuffle(test)
    show=[]
    for j,(k,a) in enumerate(test,1):
        mapping["%02d"%j]=k
        show.append(("%02d"%j,a))
    (dest/("key%d.json"%key)).write_text(json.dumps(mapping,sort_keys=True,indent=2)+"\n")
    for name,items in (("bank",bank),("target",show)):
        for n in range(3):
            sheet(items[n*18:(n+1)*18],dest/("%s%d%d.png"%(name,key,n+1)),(290,268),2,6)

if __name__=="__main__":
    dest=Path(sys.argv[1])
    dest.mkdir()
    pieces=tiles()
    for i in (1,2):
        blind(pieces,dest,i)
    sheet(list(pieces.items())[:68],dest/'arcs.png',(151,130),1,17)
    sheet(list(pieces.items())[68:],dest/'col.png',(122,108),1,9)
