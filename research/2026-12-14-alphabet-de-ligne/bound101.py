"""Apply the arithmetic bound only. Decoder access intentionally disabled."""
from trial101 import *

def run(dest,binary):
    gates=json.loads((HERE/"resultats/01-calibration/gates.json").read_text())
    assert not any(gates.values())
    out=results(dest)
    evidence=[]
    detail=[]
    summary=[]
    with Engine(binary) as e:
        for tr in ("IT","ZL"):
            for hand in ("1","2","3"):
                for marks in ("dy","ds","ys"):
                    for rep in ("units","literal"):
                        fit,held=pairs(tr,hand,marks,rep)
                        name="-".join([tr,hand,marks,rep])
                        primary=name=="IT-1-dy-units"
                        detail.extend(dict(plan=name,**v) for v in fit+held)
                        for block,data in [("fit",fit),("test",held),("all",fit+held)]:
                            a,b=([r[s]for r in data]for s in ("left","right"))
                            alphabet="".join(sorted(set("".join(a+b))))+"!?"
                            x,y=tally(a,alphabet),tally(b,alphabet)
                            z=e.compute(x,y,5 if primary else 1)
                            assert "free" not in z and "moved" not in z
                            q=dict(plan=name,block=block,pairs=len(data),sheets=len(set(v["sheet"] for v in data)),
                                  length=sum(map(len,a)),n=len(alphabet)-2,identity=z["identity"],upper=z["upper"],
                                  lead=z["identity"]-z["upper"],proved=int(z["identity"]>z["upper"]))
                            summary.append(q)
                            if primary:
                                print(q)
                                evidence.append(dict(block=block,alphabet=alphabet,a=x,b=y,**z))
    rows(out/"sites.csv",detail)
    rows(out/"bounds.csv",summary)
    with (out/"witness.json").open("x") as f:
        json.dump(evidence,f,separators=(",",":"))
        f.write("\n")
    print(Counter((q["block"],q["proved"]) for q in summary))

if __name__=="__main__":
    run(*sys.argv[1:])
