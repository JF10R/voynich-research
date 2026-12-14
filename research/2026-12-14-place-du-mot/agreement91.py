"""Score scale checks and inter-reader agreement before using candidate widths."""
from collections import defaultdict
from pathlib import Path
from statistics import median
from cases91 import HERE,save,load,dump
import sys


def read():
    folder=HERE/"lectures"
    cards=load(folder/"cards.csv")
    groups=[load(folder/(name+".csv")) for name in "ab"]
    records=[]
    for j,(ref,a,b) in enumerate(zip(cards,*groups,strict=True),1):
        assert ref["card"]==a["card"]==b["card"]==f"C{j:03}"
        x,y=(int(r["x"]) if r["x"]!="X" else None for r in (a,b))
        assert all(t is None or 0<=t<int(ref["width"]) for t in (x,y))
        delta=abs(x-y) if x is not None and y is not None else None
        ok=delta is not None and delta<=10
        records.append(dict(card=ref["card"],key=ref["key"],side=ref["side"],truth=ref["truth"],
                            a=x,b=y,disagreement=delta,agree=int(ok),value=(x+y)/2 if ok else None))
    assert len(records)==376
    return records


def agreement(out):
    cards=read()
    out.mkdir(exist_ok=False,parents=True)
    save(out/"readings.csv",cards)
    anchors=[r for r in cards if r["truth"].isdigit()]
    empty=[r for r in cards if r["truth"]=="X"]
    actual=[r for r in cards if r["key"]]
    assert (len(anchors),len(empty),len(actual))==(32,8,336)
    control={}
    for k in "ab":
        err=[abs(r[k]-int(r["truth"])) for r in anchors if r[k] is not None]
        good=sum(e<=8 for e in err)
        neg=sum(r[k] is None for r in empty)
        control[k]=dict(median_error=median(err),worst=max(err),within8=good,empty=neg,
                        ok=(good>=29 and neg>=7),missed=sum(r[k] is None for r in actual))
    differences=[r["disagreement"] for r in actual if r["disagreement"] is not None]
    sides=defaultdict(dict)
    for r in actual:
        sides[r["key"]][r["side"]]=r["agree"]
    assert len(sides)==168
    agreed=sum(u<=10 for u in differences)
    total=sum(t["L"]*t["R"] for t in sides.values())
    passed=all(t["ok"] for t in control.values()) and agreed/len(differences)>=.70 and total>=75
    result=dict(controls=control,real=len(actual),both=len(differences),within10=agreed,
               fraction=agreed/len(differences),median_difference=median(differences),sites=total,
               left=sum(t["L"] for t in sides.values()),right=sum(t["R"] for t in sides.values()),
               passed=passed)
    dump(out/"quality.json",result)
    print(result)
    return result


if __name__=="__main__":
    agreement(Path(sys.argv[1]))
