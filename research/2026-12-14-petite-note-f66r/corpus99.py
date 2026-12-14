"""Build per-image attribution and a reproducible index for the masked reading."""
from pathlib import Path
from hashlib import sha256,sha1
import csv
import json
import os
import sys
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
OLDER=Path(os.environ["PLACE_91"])/"davies"
ROOT=Path(os.environ["PLACE_91"])/"attestations"
YALE=Path(os.environ["YALE_91"])
BOOKS={
 "fr":"https://raw.githubusercontent.com/HTR-United/cremma-medieval/bc4a105f6e8316a9b30d9ce5d98dda2ba947d7d4/",
 "la":"https://raw.githubusercontent.com/HTR-United/cremma-medieval-lat/292525969ad98380b398e6606a9c2a36d51913ae/"}

def artifact(path,url,origin="attestations",hash_git=None):
    b=path.read_bytes()
    if hash_git:
        assert sha1(b'blob %d\0'%len(b)+b).hexdigest()==hash_git
    return dict(folder=origin,file=path.name,bytes=len(b),sha256=sha256(b).hexdigest(),url=url)

def save(p,rows):
    with p.open("x",newline="") as f:
        t=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        t.writeheader()
        t.writerows(rows)

def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))

def files():
    rows=[]
    for lang in ["fr","la"]:
        base=BOOKS[lang]
        tree=json.loads((ROOT/f"{lang}.json").read_bytes())
        assert tree["sha"]==base.split("/")[-2]
        for entries in json.loads((ROOT/f"files{lang}.json").read_bytes()).values():
            for path,digest in entries:
                from urllib.parse import quote
                rows.append(artifact(ROOT/("xml/"+digest+".xml"),base+quote(path),"attestations/xml",digest))
    for k,v in json.loads((ROOT/"items.json").read_bytes()).items():
        rows.append(artifact(ROOT/k,v["url"],hash_git=v["sha"]))
    rows.append(artifact(ROOT/"M324.jpg","https://ica.themorgan.org/icaimages/3/m324.015r.jpg"))
    for res in ("rose.json",):
        rows.append(artifact(ROOT/res,"https://iiif.bodleian.ox.ac.uk/iiif/manifest/fdc348b0-c5e4-4e97-843f-4395e4feb2cc.json"))
    for f in sorted(ROOT.glob("em65-*.jpg")):
        _,i,w=f.stem.split("-")
        a=json.loads((ROOT/"rose.json").read_bytes())["sequences"][0]["canvases"][int(i)]
        rows.append(artifact(f,a["images"][0]["resource"]["@id"]+f"/full/{w},/0/default.jpg"))
    rows.append(artifact(YALE/"1006192.jpg","https://collections.library.yale.edu/iiif/2/1006192/full/full/0/default.jpg","YALE_91"))
    for r in range(18,21):
        for c in range(3):
            rows.append(artifact(OLDER/f"f66r_5_{r}_{c}.webp",f"https://voynich.jasondavies.com/f66r/5/{r}/{c}.webp","davies"))
    return rows

def index():
    rows=[]
    items=json.loads((ROOT/"items.json").read_bytes())
    for i,(stem,j,label,x,y,w,h) in enumerate(json.loads((ROOT/"adjusted.json").read_bytes())):
        v=items[stem+".jpg"]
        n=v["xml"]+".xml"
        root=ET.parse(ROOT/"xml"/n)
        line=root.findall(".//{*}TextLine")[j]
        target=line.find(".//{*}String").get("CONTENT").lower().replace("ſ","s")
        assert label.lower() in target
        rows.append(dict(id="K%02d"%(i+1),file=stem+".jpg",label=label,x=x,y=y,w=w,h=h,
                         reference=n,line0=j))
    extra=[("K38","M324.jpg","clef",137,403,19,11,"Morgan M.324 f. 15r, rubric"),
           ("K39","em65-32-2048.jpg","clef",1142,2301,262,249,"Bodleian e Mus. 65 f. 16r, local reading"),
           ("A1","1006192.jpg","",59,3294,91,56,"Yale 2014"),
           ("A2","1006192.jpg","",173,3320,95,41,"Yale 2014"),
           ("A3","1006192.jpg","",97,3362,99,74,"Yale 2014"),
           ("B1","tiles","",73,377,133,82,"Davies 2004"),
           ("B2","tiles","",234,409,140,65,"Davies 2004"),
           ("B3","tiles","",118,472,158,119,"Davies 2004")]
    for k,f,label,x,y,w,h,ref in extra:
        rows.append(dict(id=k,file=f,label=label,x=x,y=y,w=w,h=h,reference=ref,line0=""))
    return rows

if __name__=="__main__":
    save(HERE/"sources.csv",files())
    save(HERE/"cards.csv",index())
