"""Offline numerical reproduction from pinned images and deposited manual readings."""
from pathlib import Path
from hashlib import sha256
import os
import sys
import argparse
import subprocess
import json
from acquire90 import sources, check

HERE = Path(__file__).resolve().parent


def run(script, *args, output=None):
    cmd=[sys.executable, "-B", str(HERE/script), *map(str,args)]
    if output is None:
        subprocess.run(cmd, check=True, cwd=HERE)
    else:
        with output.open("xb") as f:
            subprocess.run(cmd, check=True, stdout=f, cwd=HERE)


def verify(source):
    items=set()
    for book in ("external","yale","ross","supplement"):
        receipt=sources("hash-"+book+".csv")
        expected={r["item"] for r in sources(book+".csv") if r["url"]}
        assert len(receipt)==len(expected) and not expected.intersection(items)
        for row in receipt:
            item=row["item"]
            expected.remove(item)
            val=check(item,(source/(item+".jpg")).read_bytes())
            assert all(str(v)==row[k] for k,v in val.items()), item
            items.add(item)
    assert len(items)==2567
    print(len(items),"images verified",flush=True)


def compare(actual, reference):
    files=[]
    errors=[]
    key1={p.relative_to(reference) for p in reference.rglob("*") if p.suffix in (".json",".csv")}
    key2={p.relative_to(actual) for p in actual.rglob("*") if p.suffix in (".json",".csv")}
    if key1!=key2:
        raise ValueError(key1 ^ key2)
    for k in sorted(key1):
        a,b=(reference/k).read_bytes(),(actual/k).read_bytes()
        ok=a==b
        files.append(dict(file=k.as_posix(),sha256=sha256(b).hexdigest(),identical=ok))
        if not ok:
            errors.append(k)
    print(len(files), "compared. Differences",errors,flush=True)
    return dict(identical=not errors, files=files)


def reindex(root):
    data=HERE.parents[1]/"voynich_20261028/data"
    run("notices90.py",root/"florence-index","--control")
    path=root/"voynich-index"
    run("notices90.py",path)
    run("verify_index.py","--data",data,output=path/"strict.json")
    run("verify_index.py","--data",data,"--details","--extra-unknowns",output=path/"assignment.json")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path, help="fresh directory")
    p.add_argument("--weights",type=Path)
    p.add_argument("--index-only", action="store_true")
    args=p.parse_args()
    work=args.work.resolve()
    work.mkdir(exist_ok=False,parents=True)
    cache=work/"cache"
    root=work/"results"
    ref=HERE/"resultats-complets"
    reindex(root)
    if args.index_only:
        for name in ("florence-index","voynich-index"):
            assert compare(root/name,ref/name)["identical"]
        return
    if not args.weights:
        p.error("supply --weights for the full replay")
    source=Path(os.environ["VOYNICH_90"]).resolve()
    os.environ["VOYNICH_90"]=str(source)
    verify(source)
    run("availability90.py",output=work/"COUVERTURE.csv")
    assert (work/"COUVERTURE.csv").read_bytes()==(HERE/"COUVERTURE.csv").read_bytes()
    def extract(stage):
        run("extract90.py",args.weights.resolve(),cache,stage)
    extract("external")
    run("controls90.py",cache,root,"pilot")
    run("controls90.py",cache,root,"reserved","--method","cls")
    extract("florence")
    run("controls90.py",cache,root,"transfer","--method","cls")
    extract("search")
    assert len(list(cache.glob("yale-*.npy"))) == 52
    run("predict90.py","choose",cache,root/"recherche")
    extract("held")
    run("predict90.py","reveal",cache,root/"recherche")
    run("audit90.py",cache,root/"recherche",root/"audit")
    certificate=compare(root,ref)
    (work/"comparison.json").write_text(json.dumps(certificate,indent=2)+"\n")
    if not certificate["identical"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
