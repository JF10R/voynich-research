"""Offline study 91 check. Requires a fresh output path. No network or original changes."""
from pathlib import Path
from hashlib import sha256
from argparse import ArgumentParser
import platform
import math
import numpy as np
import PIL
from cases91 import HERE, load, dump, run as sites
from cards91 import generate
from agreement91 import agreement
from ramuz91 import run as test_writer
from tests91 import run as positives
from obstacle91 import calibrate, run


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def crosscheck(folder):
    """Direct counts, independent of vectorized sheet statistics."""
    import json
    obs=load(folder/"observations.csv")
    rates=json.loads((folder/"packing.json").read_text())
    for key in "HV":
        raw=conservative=fits=margin=0
        by={}
        for x in obs:
            block=by.setdefault(x["sheet"],[])
            block.append(0)
            if x["D"]:
                val=float(x["D"])
                w=int(x[key])
                cap=max(int(x["Da"]),int(x["Db"]))
                block[-1]=int(4*(cap+10)<w-10)
                raw+=4*val<w
                conservative+=block[-1]
                fits+=val>=w
                margin+=val>=w+float(x["space"])
        r=rates[key]
        assert (raw,conservative,fits,margin)==(r["tiny"],r["conservative"],r["fits_no_gap"],r["fits"])
        f=sum(sum(a)/len(a) for a in by.values())/len(by)
        assert math.isclose(f,r["sheet_rate"],abs_tol=1.e-12)
        assert math.isclose(math.exp(-2*len(by)*max(0,f-.25)**2),r["bound"],abs_tol=1.e-12)
    z={}
    for x in obs:
        if x["D"] and x["E"]:
            z.setdefault(x["sheet"],[]).append(float(x["D"])-float(x["E"]))
    a=load(folder/"margins.csv")[0]
    assert sum(map(len,z.values()))==int(a["n"])
    assert math.isclose(sum(sum(v)/len(v) for v in z.values())/len(z),float(a["mean_sheet"]),abs_tol=1.e-12)


def main():
    p=ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--images",type=Path)
    p.add_argument("--fragment",type=Path)
    a=p.parse_args()
    out=a.out
    assert __debug__, "run without -O"
    out.mkdir(parents=True,exist_ok=False)
    base=out/"resultats"
    sites(base/"01-sites")
    if a.images:
        generate(a.images,out/"cards")
        assert digest(out/"cards/hidden/key.csv")==digest(HERE/"lectures/cards.csv")
    if a.fragment:
        test_writer(a.fragment,base/"02-ramuz")
    agreement(base/"03-accord")
    positives(base/"04-controles/verified")
    calibrate(base/"05-puissance")
    run(base/"06-mesures")
    crosscheck(base/"06-mesures")
    expected={q.relative_to(HERE/"resultats") for q in (HERE/"resultats").rglob("*") if q.is_file()
              and (a.fragment or q.parent.name!="02-ramuz")}
    found={q.relative_to(base) for q in base.rglob("*") if q.is_file()}
    assert expected==found,(expected-found,found-expected)
    for fn in sorted(expected):
        assert digest(base/fn)==digest(HERE/"resultats"/fn),fn
    dump(out/"REPLAY.json",dict(python=platform.python_version(),numpy=np.__version__,Pillow=PIL.__version__,
        source_images_checked=64 if a.images else 0,strip_hash_list_matched=bool(a.images),
        ramuz_fragment_checked=bool(a.fragment),direct_arithmetic=True,
        byte_identical={str(q):digest(base/q) for q in sorted(found)}))
    print(len(found),"identical artifacts, arithmetic checked")


if __name__=="__main__":
    main()
