"""Validate the 58 external inputs for studies 86–88. Network access is opt-in."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from urllib.parse import urlsplit
import io
import json
import os
import subprocess
import zipfile


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT=ROOT.parent
CACHE={
    "REFS":Path(os.getenv("VOYNICH_REFS",PARENT/"sources-voynich-2026-12-12")).resolve(),
    "MORE":Path(os.getenv("VOYNICH_MORE",PARENT/"sources-unites-2026-12-12")).resolve(),
    "NEW":Path(os.getenv("VOYNICH_NEW",PARENT/"sources-voynich-2026-12-13")).resolve(),
}
HOSTS={"raw.githubusercontent.com","ebible.org","www.gutenberg.org","corpus.atliteg.org","codeload.github.com"}
BOOKS={
    "71218":"1ddfc7c4a1eca519fefa3ce3c7dfb699121dfe425ee78006e47f32ae3883db7a",
    "61541":"4fb4fb31d6538fec1db33b1e9b3af3e2ef5d1cbc3a296d3a78402ebf26f7ff0a",
    "69898":"a5e31c4a5013263f405d023d4fd8a3fcdf0c733d379d2ef3b9fc38605f6c629d",
    "61542":"b37a7cab9d342cb0d8432f91fa3c510eaa6240d54954e4bd554f23dffa5269aa",
}


def digest(data):
    return sha256(data).hexdigest()


def entries():
    register=HERE.parent/"2026-12-12-unites-de-lecture"/"SOURCES.json"
    data=register.read_bytes()
    if digest(data)!="d7c9295de328915c3e533e794c3001c5ec0e4fc2f629e732699359c77b9d3f0d":
        raise ValueError("Source registry changed")
    m=json.loads(data)
    special={"celsus.xml","coquina-a.html","pg59047.txt","pg33954.txt","ita1885_vpl.zip","latVUC_vpl.zip"}
    for k,v in sorted(m["external"].items()):
        if k.startswith("panel/") or k in special:
            yield "REFS",k,v
    yield "MORE","latin-library.zip",m["additional"]["latin-library.zip"]
    for n,h in BOOKS.items():
        yield "NEW","pg"+n+".txt",dict(url=f"https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt",sha256=h)


def verify(b,v):
    if digest(b)==v["sha256"]:
        return "identical"
    if "member" in v:
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            d=z.getinfo(v["member"])
            if d.file_size<=7000000 and digest(z.read(d))==v["member_sha256"]:
                return "member_only"
    raise ValueError(f"Source changed, got {digest(b)}")


def read(group,name,spec,download):
    root=CACHE[group]
    p=(root/name).resolve()
    if not p.is_relative_to(root) or p==root or p.is_relative_to(ROOT):
        raise ValueError("Keep inputs outside the repository")
    url=urlsplit(spec["url"])
    if url.scheme!="https" or url.netloc not in HOSTS:
        raise ValueError("Unlisted host")
    if not p.exists() and download:
        b=subprocess.check_output(["curl","--proto","=https","--proto-redir","=https",
          "--location","--fail","--silent","--show-error","--max-time","120","--retry","1",
          "--max-filesize","50000000",spec["url"]])
        if spec.get("recode"):
            b=b.decode("latin1").encode("utf8")
        verify(b,spec)
        p.parent.mkdir(exist_ok=True,parents=True)
        with p.open("xb") as f:
            f.write(b)
    return verify(p.read_bytes(),spec)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--download",action="store_true",help="Fetch missing public files outside the repository")
    args=parser.parse_args()
    total=0
    failures=[]
    for group,k,spec in entries():
        try:
            status=read(group,k,spec,args.download)
            if status!="identical":
                print(k,status)
            total+=1
        except Exception as e:
            failures.append((k,str(e)))
    if failures or total!=58:
        raise RuntimeError((failures,total))
    print("Verified",total,"inputs.")
