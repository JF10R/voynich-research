"""Account for abstention on first readings, then give the stricter unopposed counts."""
from blind99 import *
import re

def basic(t):
    return t.lower().replace("ſ","s").replace("v","u").replace("j","i").replace(" ","").strip(" .")

def start(t):
    return "cl" if t.startswith("cl") else t[0:1]

def run(out):
    out.mkdir()
    m={r["id"]:r for r in read(HERE/"cards.csv")}
    cases=[]
    checks=[]
    for mark in "AB":
        rows=read(HERE/f"lectures/releve{mark}.csv")
        assert len(rows)==42
        for i,(k,r) in enumerate(zip(key(mark),rows)):
            assert r["id"]=="%02d"%(i+1) and None not in r
            assert r["confidence"] in ["0","1","2"] and r["reading"] and r["alternative"]
            expected=basic(m[k]["label"])
            found=basic(r["reading"])
            clear=int(r["confidence"]!="0" and "?" not in found and r["alternative"]=="-")
            cases.append(dict(reader=mark,id=r["id"],card=k,target=expected,
                              reading=found,alternative=r["alternative"],confidence=r["confidence"],
                              clear=clear,exact=int(found==expected) if expected else ""))
        for name,accept,extract in [
          ("word",lambda x:True,lambda x:x),
          ("start",lambda x:start(x) in ("d","cl"),start),
          ("starts_d",lambda x:x.startswith("d"),start),
          ("starts_cl",lambda x:x.startswith("cl"),start),
          ("end",lambda x:x[-1] in "fl",lambda x:x[-1:]),
          ("ends_f",lambda x:x[-1]=="f",lambda x:x[-1:]),
          ("ends_l",lambda x:x[-1]=="l",lambda x:x[-1:]),
          ("m_initial",lambda x:x.startswith("m"),start),
          ("m_final",lambda x:x.startswith("m"),lambda x:x[-1:]),
          ("clef",lambda x:x=="clef",lambda x:x)]:
            t=[r for r in cases if r["reader"]==mark and r["target"] and accept(r["target"])]
            u=[r for r in t if extract(r["target"])==extract(r["reading"])]
            checks.append(dict(reader=mark,control=name,n=len(t),first=len(u),clear=sum(z["clear"] for z in u),
                               unsure=sum(z["confidence"]=="0" for z in t),
                               no_read=sum("?" in extract(z["reading"]) or z["reading"]=="" for z in t),
                               missed=" ".join(z["card"] for z in t if z not in u)))
    save(out/"controls.csv",checks)
    save(out/"scores.csv",sorted(cases,key=lambda r:(r["card"],r["reader"])))

if __name__=="__main__":
    run(Path(sys.argv[1]))
